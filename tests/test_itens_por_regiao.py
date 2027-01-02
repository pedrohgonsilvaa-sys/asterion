"""Catálogo de itens por Região: nomes curtos, receitas, Runas, origem e chances de drop."""

from collections import Counter
from datetime import UTC, datetime
from uuid import uuid4

import pytest
from sqlalchemy import select

from asterion.application import road as road_application
from asterion.bot.professions_ui import RecipeFilter, filter_label, parse_recipe_filter
from asterion.domain import road as road_domain
from asterion.domain.consumables import CONSUMABLE_CATALOG, HEALING_POTION_BY_REGION
from asterion.domain.drop_table import HEALING_POTION_DROP_CHANCE
from asterion.domain.equipment_modifications import rune_family_attribute, rune_potency_for
from asterion.domain.flagelo_catalog import TEMPLATES
from asterion.domain.item_descriptions import (
    consumable_origin,
    enchantment_description,
    equipment_description,
)
from asterion.domain.item_names import rune_names_by_family
from asterion.domain.professions import (
    GRADE_REQUIREMENTS,
    RARITY_REQUIREMENTS,
    RECIPE_BY_ID,
    RECIPE_DEFINITIONS,
    equipment_profession,
    is_mastery,
    recipe_materials,
)
from asterion.domain.region_passage import REGION_NAMES
from asterion.domain.regional_equipment import (
    REGION_NAME_SUFFIX,
    REGIONAL_TEMPLATES,
    regional_template,
)
from asterion.domain.road import materialize_regional_equipment
from asterion.domain.weapon_metadata import weapon_type_id_for_recipe
from asterion.infrastructure.db.models import (
    Character,
    EquipmentItem,
    ExplorationAttempt,
    GameActivity,
    HuntContext,
    RewardComponent,
    RewardEvent,
    RuneStack,
)
from tests.test_charneca_content import CHARNECA, _seed_charneca

REGIONS = tuple(REGION_NAMES)
ACTIVE = [r for r in RECIPE_DEFINITIONS if r.creation_enabled]


def test_each_region_has_42_items_with_short_unique_names():
    assert Counter(t.region_key for t in REGIONAL_TEMPLATES) == dict.fromkeys(REGIONS, 42)
    names = [t.display_name for t in REGIONAL_TEMPLATES]
    assert len(set(names)) == 252
    for template in REGIONAL_TEMPLATES:
        suffix = f" {REGION_NAME_SUFFIX[template.region_key]}"
        noun = template.display_name.removesuffix(suffix)
        assert template.display_name == noun + suffix
        assert " " not in noun or noun == "Adaga de Arremesso"
    # Nenhum nome regional repete o de uma peça de Flagelo.
    assert not set(names) & {t.name for t in TEMPLATES}


def test_every_regional_item_has_one_recipe_per_rarity_in_the_right_profession():
    by_item = Counter()
    for recipe in ACTIVE:
        template = regional_template(recipe.output_id)
        if template is None:
            continue
        by_item[(recipe.output_id, recipe.rarity)] += 1
        assert recipe.output_name == recipe.name == template.display_name
        assert recipe.profession_id == equipment_profession(None, template.template_id)
        if recipe.rarity == "Lendário":  # Itens v0.2.0 §4: Ofício 22, só com a Receita da Região
            assert (recipe.required_level, recipe.unlock_id) == (22, recipe.recipe_id)
        else:
            assert recipe.required_level == max(
                GRADE_REQUIREMENTS[recipe.grade], RARITY_REQUIREMENTS[recipe.rarity]
            )
        assert recipe.grade == REGIONS.index(template.region_key) + 1
        assert all(row.quantity > 0 for row in recipe_materials(recipe, recipe.grade * 10))
        assert len(recipe.recipe_id) <= 100
    assert len(by_item) == 1008  # 252 itens × 4 raridades
    assert set(by_item.values()) == {1}


def test_recipe_makes_the_same_item_that_drops():
    for recipe in ACTIVE:
        template = regional_template(recipe.output_id)
        if template is None or recipe.rarity != "Comum":
            continue
        item = materialize_regional_equipment("seed", "Comum", 10, template.template_id)
        assert item["item_name"] == template.display_name
        assert item["template_id"] == template.template_id
        assert item["region_id"] == template.region_id
        assert item["slot"] == recipe.output_slot
        weapon_type_id = getattr(template, "weapon_type_id", None)
        if weapon_type_id and ".weapon_" in recipe.recipe_id:
            assert weapon_type_id_for_recipe(recipe.recipe_id) == weapon_type_id


def test_old_recipe_ids_still_exist_and_keep_their_button_position():
    assert RECIPE_DEFINITIONS[0].recipe_id == "recipe.tdo.blacksmith.walker_weapon.comum"
    disabled = [r for r in RECIPE_DEFINITIONS if not r.creation_enabled]
    # 93 antigas + as 12 peças de receita especial das masmorras (autor, 2026-12-25).
    assert len(disabled) == 105
    assert all(r.output_kind == "equipment" for r in disabled)
    assert not any(regional_template(r.output_id) for r in disabled)
    assert len(RECIPE_BY_ID) == len(RECIPE_DEFINITIONS)


@pytest.mark.parametrize("grade", range(1, 7))
def test_every_region_has_eight_runes_enchantments_and_healing_potion(grade):
    families = rune_names_by_family(grade)
    runes = [
        r
        for r in ACTIVE
        if r.output_kind == "rune" and r.grade == grade and not is_mastery(r)
    ]
    assert {r.output_family for r in runes} == set(families)
    assert len(runes) == 8 * 5  # do Comum ao Mítico
    for family, (attribute, _name) in families.items():
        assert rune_family_attribute(family, grade) == attribute
        assert rune_potency_for(family, "Épica", grade)
    enchantments = [
        r for r in ACTIVE
        if r.output_kind == "enchantment" and r.grade == grade and not r.unlock_id
    ]
    assert len({r.name for r in enchantments}) == 8
    region = REGION_NAMES[REGIONS[grade - 1]]
    assert CONSUMABLE_CATALOG[HEALING_POTION_BY_REGION[region]].grade == grade


def test_repeated_rune_family_follows_the_grade():
    assert rune_family_attribute("Marco", 3) == "PER"
    assert rune_family_attribute("Marco", 6) == "ATQ"


def test_origin_is_inside_the_description():
    from asterion.domain.item_descriptions import _ORIGIN_PHRASES

    for template in REGIONAL_TEMPLATES:
        text = equipment_description(template.display_name, template.template_id)
        assert any(text.endswith(p) for p in _ORIGIN_PHRASES.values())
    for item in TEMPLATES:
        assert "Flagelo" in equipment_description(item.name, item.template_id)
    for item in CONSUMABLE_CATALOG.values():
        assert (consumable_origin(item.id) is not None) is (item.region is not None)
    assert "Confins do Véu" in enchantment_description("Pedra Lida")


def test_healing_potion_chances_follow_the_approved_scale():
    assert dict(HEALING_POTION_DROP_CHANCE) == {
        "common": 10, "uncommon": 16, "elite": 50, "boss": 100,
    }


def test_recipe_filter_keeps_old_buttons_and_adds_region_and_rarity():
    assert parse_recipe_filter("all") == RecipeFilter()
    assert parse_recipe_filter("0") == RecipeFilter("0")
    assert str(parse_recipe_filter("0g3r1")) == "0g3r1"
    assert filter_label("0g3r1") == "Ferreiro · Planícies de Nareth · Raro"
    for broken in ("", "9", "0g7", "0r5", "abc", "0g3r1x"):
        assert parse_recipe_filter(broken) is None
    chosen = parse_recipe_filter("0g3r1")
    assert sum(chosen.accepts(r) for r in ACTIVE if regional_template(r.output_id)) == 28

# --------------------------------------------------------- Desbravar com banco real
@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("settle", "local_id", "creature", "level", "region_key", "category", "basics"),
    [
        ("_settle_charneca_exploration", "CHARNECA_LOCATION", "aranha_cinza", 4, "tdo",
         "uncommon", 1),
        ("_settle_vde_exploration", "VDE_MATA_LOCATION", None, 14, "vde", "elite", 1),
        ("_settle_nareth_exploration", "NARETH_CANAIS_LOCATION", None, 24, "nareth", "elite", 1),
        ("_settle_varzeas_exploration", "VARZEAS_BREJOS_LOCATION", None, 34, "varzeas",
         "elite", 1),
        ("_settle_altos_exploration", "ALTOS_PONTES_LOCATION", None, 44, "altos", "elite", 1),
        ("_settle_confins_exploration", "CONFINS_MARCHA_LOCATION", None, 54, "confins",
         "elite", 1),
    ],
)
async def test_desbravar_combat_drops_the_items_of_its_own_region(
    database, monkeypatch, settle, local_id, creature, level, region_key, category, basics
):
    actor = 990100 + REGIONS.index(region_key)
    service = await _seed_charneca(database, actor=actor, level=level, location=CHARNECA)
    location = getattr(road_domain, local_id)
    if creature is None:
        creature = next(
            key
            for key, pool in road_domain.MATERIAL_POOLS.items()
            if any(f"material.{region_key}." in str(item) for item in pool)
        )
    # Tudo sorteado no menor valor: cada item possível cai exatamente uma vez.
    monkeypatch.setattr(road_application, "_draw_int", lambda seed, purpose, modulo: 0)
    async with database[1]() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        activity = GameActivity(
            id=uuid4(),
            character_id=character.id,
            content_id="hunt",
            status="completed",
            state_version=0,
            ruleset_version="gdd-1.4.7-baseline-1.0",
            last_valid_action_at=datetime.now(UTC),
        )
        session.add(activity)
        await session.flush()
        session.add(
            HuntContext(
                game_activity_id=activity.id,
                character_id=character.id,
                local_id=location,
                creature_id=creature,
                category=category,
                enemy_level=level,
                variant=None,
                seed=f"desbravar-{region_key}",
                loot_profile="exploration",
            )
        )
        attempt = ExplorationAttempt(
            character_id=character.id,
            activity_id=activity.id,
            local_id=location,
            ruleset_version="gdd-1.4.7-baseline-1.0",
            seed=f"desbravar-{region_key}",
            category="combat",
            result_id="explore.test.combat",
            status="completed",
            state_version=1,
            progress={"result_text": "Combate."},
        )
        session.add(attempt)
        await session.flush()
        for _ in range(2):  # repetir a liquidação não entrega de novo
            await getattr(service, settle)(session, character, attempt, "Combate.")
        rows = (
            await session.scalars(
                select(RewardComponent)
                .join(RewardEvent)
                .where(RewardEvent.source_id == f"explore:{attempt.id}")
            )
        ).all()
        # Poção e Odre de Vigor são um sorteio à parte, testado em test_vigor_drops.
        kinds = Counter(
            row.kind
            for row in rows
            if not any(word in str(row.payload) for word in ("vigor", "odre"))
        )
        assert kinds["equipment"] == kinds["rune"] == 1
        # Elite dá também óleo ou arremessável e, mais raro, mistura.
        assert kinds["consumable"] == 1 + 2 * int(category == "elite")
        # Receita por raridade e, no Elite, a Lendária de uma peça da Região.
        assert kinds["unlock"] == 1 + int(category == "elite")
        assert kinds["fragment"] == 1
        # Catalisador: certo no Elite, sorteado no Incomum.
        assert int(category == "elite") <= kinds["catalyst"] <= int(category != "common")
        assert kinds["material"] >= basics

        item = (
            await session.scalars(
                select(EquipmentItem).where(EquipmentItem.character_id == character.id)
            )
        ).one()
        assert regional_template(item.payload["template_id"]).region_key == region_key
        # As Receitas ficam na mesma pilha das Runas, com ``family`` própria.
        rune = (
            await session.scalars(
                select(RuneStack).where(
                    RuneStack.character_id == character.id, ~RuneStack.family.startswith("rcp:")
                )
            )
        ).one()
        grade = REGIONS.index(region_key) + 1
        assert rune.grade == grade and rune.family in rune_names_by_family(grade)
        flasks = {row.item_id for row in rows if row.kind == "consumable"}
        assert HEALING_POTION_BY_REGION[REGION_NAMES[region_key]] in flasks
