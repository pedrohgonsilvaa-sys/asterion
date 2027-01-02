from uuid import uuid4

from asterion.application.inventory import (
    InventoryView,
    consumable_inventory_entry,
)
from asterion.bot.inventory_ui import render_inventory
from asterion.domain.consumables import (
    COMBAT_CD_GROUP,
    CONSUMABLE_CATALOG,
    CONSUMABLE_FAMILIES,
    FAMILY_POLICIES,
    UPGRADE_FAMILIES,
    VIGOR_CYCLE_TIMEZONE,
    VIGOR_DAILY_RESET_HOUR,
    ConsumableFamily,
    ConsumableTarget,
    UseContext,
    definition,
    family_definitions,
    grade_label,
    percent,
    round_eligible,
    vigor_potion_restore,
    vigor_potion_usable,
)
from asterion.domain.professions import RECIPE_BY_ID

NEW_FAMILIES = {
    ConsumableFamily.BLOOD_STONE,
    ConsumableFamily.DEW,
    ConsumableFamily.WAR,
    ConsumableFamily.PURITY,
    ConsumableFamily.FURY,
    ConsumableFamily.LAST_BREATH,
    ConsumableFamily.OIL,
    ConsumableFamily.BOMB,
    ConsumableFamily.GUARD_BREAK,
    ConsumableFamily.BLINDING_ASH,
    ConsumableFamily.GRAND,
    ConsumableFamily.HUNT_OIL,
    ConsumableFamily.DUEL,
    ConsumableFamily.GAG,
    ConsumableFamily.ELIXIR,
    ConsumableFamily.WIND,
    ConsumableFamily.GAZE,
    ConsumableFamily.WALL,
    ConsumableFamily.COLOSSUS,
} | UPGRADE_FAMILIES


def test_catalog_has_all_seven_families_and_stable_item_ids():
    assert set(CONSUMABLE_FAMILIES) == set(FAMILY_POLICIES)
    assert set(CONSUMABLE_FAMILIES) == {
        ConsumableFamily.HEALING,
        ConsumableFamily.PURIFICATION,
        ConsumableFamily.ANTIDOTE,
        ConsumableFamily.VIGOR,
        ConsumableFamily.PROTECTION,
        ConsumableFamily.DISPELLER,
        ConsumableFamily.WARDING,
        ConsumableFamily.HUNT_OIL,
        ConsumableFamily.DUEL,
        ConsumableFamily.GAG,
    } | NEW_FAMILIES
    # 38 frascos antigos + 14 tipos novos em 6 Regiões + 7 Frascos Reforçados + 9 Odres
    # + 14 pares de Grande Mistura em 6 Regiões.
    assert len(CONSUMABLE_CATALOG) == 38 + 14 * 6 + 7 + 9 + 14 * 6 + 3 * 6 + 48 + 24
    assert len(CONSUMABLE_CATALOG) == len(set(CONSUMABLE_CATALOG))
    assert all(len(item_id) <= 64 for item_id in CONSUMABLE_CATALOG)
    assert all(family_definitions(family) for family in CONSUMABLE_FAMILIES)
    assert definition("consumable.heal").id == "consumable.heal"
    assert definition("consumable.purification").id == "consumable.purification"


def test_catalog_names_real_grades_regions_and_targets():
    expected = {
        "consumable.heal": ("Poção de Cura", 1, "Terras do Ocaso", ConsumableTarget.SELF),
        "consumable.purification": (
            "Preparado de Purificação",
            1,
            "Terras do Ocaso",
            ConsumableTarget.SELF_NEGATIVE_EFFECT,
        ),
        "consumable.antidote.tdo.i": (
            "Antídoto Cinzento",
            1,
            "Terras do Ocaso",
            ConsumableTarget.SELF_DOT,
        ),
        "consumable.vigor.tdo.i": (
            "Poção de Vigor",
            1,
            "Terras do Ocaso",
            ConsumableTarget.SELF,
        ),
        "consumable.heal.vde.ii": (
            "Poção de Cura do Vale",
            2,
            "Vales dos Enforcados",
            ConsumableTarget.SELF,
        ),
        "consumable.purification.vde.ii": (
            "Preparado de Purificação Enredada",
            2,
            "Vales dos Enforcados",
            ConsumableTarget.SELF_NEGATIVE_EFFECT,
        ),
        "consumable.antidote.vde.ii": (
            "Antídoto de Turfa",
            2,
            "Vales dos Enforcados",
            ConsumableTarget.SELF_DOT,
        ),
        "consumable.vigor.vde.ii": (
            "Poção de Vigor dos Laços",
            2,
            "Vales dos Enforcados",
            ConsumableTarget.SELF,
        ),
        "consumable.protection.vde.ii": (
            "Preparado de Proteção Enredada",
            2,
            "Vales dos Enforcados",
            ConsumableTarget.SELF,
        ),
        "consumable.heal.nareth.iii": (
            "Poção de Cura de Nareth",
            3,
            "Planícies de Nareth",
            ConsumableTarget.SELF,
        ),
        "consumable.purification.nareth.iii": (
            "Preparado de Purificação do Eixo",
            3,
            "Planícies de Nareth",
            ConsumableTarget.SELF_NEGATIVE_EFFECT,
        ),
        "consumable.antidote.nareth.iii": (
            "Antídoto das Campinas",
            3,
            "Planícies de Nareth",
            ConsumableTarget.SELF_DOT,
        ),
        "consumable.vigor.nareth.iii": (
            "Poção de Vigor do Meridiano",
            3,
            "Planícies de Nareth",
            ConsumableTarget.SELF,
        ),
        "consumable.protection.nareth.iii": (
            "Preparado de Proteção do Prumo",
            3,
            "Planícies de Nareth",
            ConsumableTarget.SELF,
        ),
        "consumable.dispeller.nareth.iii": (
            "Dissipador de Referência",
            3,
            "Planícies de Nareth",
            ConsumableTarget.ENEMY_POSITIVE_EFFECT,
        ),
        "consumable.dispeller.vde.ii": (
            "Dissipador", 2, "Vales dos Enforcados", ConsumableTarget.ENEMY_POSITIVE_EFFECT
        ),
        "consumable.warding.nareth.iii": (
            "Preparado de Resguardo", 3, "Planícies de Nareth", ConsumableTarget.SELF
        ),
        "consumable.heal.varzeas.iv": (
            "Poção de Cura da Salmoura", 4, "Várzeas Carmesins", ConsumableTarget.SELF
        ),
        "consumable.purification.varzeas.iv": (
            "Preparado de Purificação dos Juncos",
            4,
            "Várzeas Carmesins",
            ConsumableTarget.SELF_NEGATIVE_EFFECT,
        ),
        "consumable.antidote.varzeas.iv": (
            "Antídoto Ferruginoso", 4, "Várzeas Carmesins", ConsumableTarget.SELF_DOT
        ),
        "consumable.vigor.varzeas.iv": (
            "Poção de Vigor do Porto", 4, "Várzeas Carmesins", ConsumableTarget.SELF
        ),
        "consumable.protection.varzeas.iv": (
            "Preparado de Proteção do Dique",
            4,
            "Várzeas Carmesins",
            ConsumableTarget.SELF,
        ),
        "consumable.dispeller.varzeas.iv": (
            "Dissipador Hemaris",
            4,
            "Várzeas Carmesins",
            ConsumableTarget.ENEMY_POSITIVE_EFFECT,
        ),
        "consumable.warding.varzeas.iv": (
            "Preparado de Resguardo Clínico",
            4,
            "Várzeas Carmesins",
            ConsumableTarget.SELF,
        ),
        "consumable.heal.altos.v": (
            "Poção de Cura da Cinza", 5, "Altos Cinéreos", ConsumableTarget.SELF
        ),
        "consumable.heal.confins.vi": (
            "Poção de Cura do Limiar", 6, "Confins do Véu", ConsumableTarget.SELF
        ),
        "consumable.purification.altos.v": (
            "Purificação do Contraforte", 5, "Altos Cinéreos", ConsumableTarget.SELF_NEGATIVE_EFFECT
        ),
        "consumable.antidote.altos.v": (
            "Antídoto da Pedreira", 5, "Altos Cinéreos", ConsumableTarget.SELF_DOT
        ),
        "consumable.vigor.altos.v": (
            "Vigor do Abrigo", 5, "Altos Cinéreos", ConsumableTarget.SELF
        ),
        "consumable.protection.altos.v": (
            "Proteção da Ponte", 5, "Altos Cinéreos", ConsumableTarget.SELF
        ),
        "consumable.dispeller.altos.v": (
            "Dissipador de Carga", 5, "Altos Cinéreos", ConsumableTarget.ENEMY_POSITIVE_EFFECT
        ),
        "consumable.warding.altos.v": (
            "Resguardo da Bastilha", 5, "Altos Cinéreos", ConsumableTarget.SELF
        ),
        "consumable.purification.confins.vi": (
            "Purificação da Referência", 6, "Confins do Véu", ConsumableTarget.SELF_NEGATIVE_EFFECT
        ),
        "consumable.antidote.confins.vi": (
            "Antídoto do Limiar", 6, "Confins do Véu", ConsumableTarget.SELF_DOT
        ),
        "consumable.vigor.confins.vi": (
            "Vigor do Refúgio", 6, "Confins do Véu", ConsumableTarget.SELF
        ),
        "consumable.protection.confins.vi": (
            "Proteção da Baliza", 6, "Confins do Véu", ConsumableTarget.SELF
        ),
        "consumable.dispeller.confins.vi": (
            "Dissipador de Ordem", 6, "Confins do Véu", ConsumableTarget.ENEMY_POSITIVE_EFFECT
        ),
        "consumable.warding.confins.vi": (
            "Resguardo do Véu", 6, "Confins do Véu", ConsumableTarget.SELF
        ),
    }
    old = [i.id for i in CONSUMABLE_CATALOG.values() if i.family not in NEW_FAMILIES]
    assert set(expected) == set(old)
    # Os novos entram no fim: os botões do cinto usam a posição no catálogo.
    assert list(CONSUMABLE_CATALOG)[: len(old)] == old
    for item_id, (name, grade, region, target) in expected.items():
        item = definition(item_id)
        assert item is not None
        assert (item.name, item.grade, item.region, item.target) == (name, grade, region, target)
        assert item.recipe is not None


def test_only_healing_and_purification_are_round_eligible_and_combat_items_share_cd2():
    eligible_families = {
        item.family for item in CONSUMABLE_CATALOG.values() if item.round_eligible
    }
    assert eligible_families == {
        ConsumableFamily.HEALING,
        ConsumableFamily.PURIFICATION,
    }
    assert round_eligible("consumable.heal") is True
    assert round_eligible("consumable.purification") is True
    assert round_eligible("consumable.heal.nareth.iii") is True
    assert round_eligible("consumable.purification.nareth.iii") is True
    assert round_eligible("consumable.antidote.tdo.i") is False
    assert round_eligible("consumable.vigor.tdo.i") is False
    assert round_eligible("consumable.protection.vde.ii") is False
    assert round_eligible("consumable.dispeller.vde.ii") is False
    assert round_eligible("consumable.warding.nareth.iii") is False
    for item in CONSUMABLE_CATALOG.values():
        if item.family in {ConsumableFamily.VIGOR, ConsumableFamily.ELIXIR, *UPGRADE_FAMILIES}:
            assert item.use_context is UseContext.OUT_OF_COMBAT
            assert item.cooldown_group is None
        else:
            assert item.use_context is UseContext.COMBAT_PVE
            assert item.cooldown_group == COMBAT_CD_GROUP


def test_every_consumable_has_a_region_and_the_first_dispeller_and_warding_are_craftable():
    assert all(item.region for item in CONSUMABLE_CATALOG.values())
    dispeller = definition("consumable.dispeller.vde.ii")
    warding = definition("consumable.warding.nareth.iii")
    assert dispeller is not None and dispeller.recipe.crown_cost == 10
    assert warding is not None and warding.recipe.crown_cost == 17
    crafted = {r.output_id for r in RECIPE_BY_ID.values() if r.output_kind == "consumable"}
    assert crafted == set(CONSUMABLE_CATALOG)


def test_official_recipe_and_cycle_metadata():
    protection = definition("consumable.protection.vde.ii")
    assert protection is not None
    assert protection.recipe.profession_level == 5
    assert protection.recipe.crown_cost == 8
    assert [(part.name, part.quantity) for part in protection.recipe.ingredients] == [
        ("Ervas de Turfa", 3),
        ("Resinas Enredadas", 2),
    ]
    assert vigor_potion_restore(35) == 9  # 8,75 sobe para 9
    assert vigor_potion_restore(140) == 35
    assert vigor_potion_restore(121) == 31  # 30,25 sobe para 31
    assert vigor_potion_usable(34, 35) and not vigor_potion_usable(35, 35)  # só cheio recusa
    assert vigor_potion_usable(70, 140) and not vigor_potion_usable(140, 140)
    assert VIGOR_DAILY_RESET_HOUR == 6
    assert VIGOR_CYCLE_TIMEZONE == "America/Sao_Paulo"
    assert grade_label(1) == "I"
    assert grade_label(2) == "II"


def test_strength_and_level_grow_with_the_region():
    """Tabela aprovada em 2026-12-28 (spec ITENS_CINTO_E_OFICIOS v0.2.0 §1.4)."""
    def row(family, value):
        items = sorted(
            (i for i in CONSUMABLE_CATALOG.values() if i.family is family), key=lambda i: i.grade
        )
        return [(i.grade, value(i)) for i in items]

    heals = row(ConsumableFamily.HEALING, lambda i: percent(i.heal_fraction))
    assert heals == list(enumerate(("22%", "24%", "26%", "28%", "30%", "32%"), 1))
    for family in (ConsumableFamily.PURIFICATION, ConsumableFamily.ANTIDOTE):
        cleanse = row(family, lambda i: percent(i.heal_fraction))
        assert cleanse == list(enumerate(("10%", "11%", "12%", "13%", "14%", "15%"), 1))
    barriers = row(ConsumableFamily.PROTECTION, lambda i: percent(i.barrier_fraction))
    assert barriers == list(enumerate(("22%", "24%", "26%", "28%", "30%"), 2))
    dispels = row(ConsumableFamily.DISPELLER, lambda i: i.dispel_count)
    assert dispels == [(2, 1), (3, 1), (4, 2), (5, 2), (6, 2)]
    wards = row(ConsumableFamily.WARDING, lambda i: i.ward_charges)
    assert wards == [(3, 1), (4, 1), (5, 2), (6, 2)]
    levels = {i.grade: i.required_level for i in CONSUMABLE_CATALOG.values() if not i.step}
    assert levels == {1: 1, 2: 11, 3: 21, 4: 31, 5: 41, 6: 51}


def test_inventory_resolves_stable_id_and_renders_actual_grade():
    entry = consumable_inventory_entry("consumable.heal", 4)
    assert entry.key == "consumable.heal"
    assert entry.title == "Poção de Cura"
    assert entry.quantity == 4
    assert entry.grade == 1
    assert entry.payload["family"] == "healing"
    screen = render_inventory(
        InventoryView(
            "inventory_category",
            uuid4(),
            used_slots=1,
            category="consumables",
            entries=(entry,),
        )
    )
    assert "❤️‍🩹 <b>Poção de Cura</b>\n" in screen.text
    assert "📦 <b>Quantidade</b> · <code>4</code>" in screen.text

    protection = consumable_inventory_entry("consumable.protection.vde.ii", 3)
    assert protection.title == "Preparado de Proteção Enredada"
    assert protection.grade == 2
    screen = render_inventory(
        InventoryView(
            "inventory_category",
            uuid4(),
            used_slots=1,
            category="consumables",
            entries=(protection,),
        )
    )
    assert "<b>Preparado de Proteção Enredada</b>\n" in screen.text
    assert "📦 <b>Quantidade</b> · <code>3</code>" in screen.text


def test_inventory_keeps_unknown_legacy_stock_visible():
    entry = consumable_inventory_entry("consumable.legacy.unknown", 2)
    assert entry.title == "consumable.legacy.unknown"
    assert entry.grade is None
