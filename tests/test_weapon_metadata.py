from dataclasses import fields, replace
from uuid import uuid4

import pytest

from asterion.application.active_arts import (
    ActiveArtCharacterView,
    ActiveArtSlotSnapshot,
)
from asterion.bot.character_progression_ui import render_art_detail
from asterion.domain.arts import (
    ACTIVE_ART_DEFINITIONS,
    ART_WEAPON_REQUIREMENTS,
    ERRANTE_ART_IDS,
    SENTINEL_ART_IDS,
    VIGIA_ART_IDS,
    weapon_requirement_satisfied,
)
from asterion.domain.equipment_stats import item_snapshot_from_persisted
from asterion.domain.road import materialize_equipment
from asterion.domain.weapon_metadata import (
    _CANONICAL_WEAPON_ROWS,
    COMPATIBILITY_LABELS,
    HANDEDNESS_LABELS,
    SLOT_ELIGIBILITY_LABELS,
    WEAPON_DEFINITIONS,
    WEAPON_FORM_LABELS,
    WeaponDefinition,
    WeaponMetadataStatus,
    resolve_weapon_metadata,
    weapon_definition,
    weapon_type_id_for_recipe,
    weapon_type_id_for_reward_source,
)
from tests.ui_plain import plain

EXPECTED_CANONICAL_WEAPONS = (
    (
        "weapon.type.tdo.arma_caminhante",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.tdo.guarda_caminhante",
        "weapon.form.dagger",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.tdo.arma_pesada_caminhante",
        "weapon.form.bow",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.bow", "weapon.compat.ranged"),
    ),
    (
        "weapon.type.tdo.guarda_primeiro_selo",
        "weapon.form.hammer",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.vde.arma_vale",
        "weapon.form.axe",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.vde.guarda_enredada",
        "weapon.form.dagger",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.vde.arma_pesada_lacos",
        "weapon.form.crossbow",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.crossbow", "weapon.compat.ranged"),
    ),
    (
        "weapon.type.vde.guarda_no_antigo",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.nareth.arma_meridiano",
        "weapon.form.spear",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.nareth.guarda_marco",
        "weapon.form.dagger",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.nareth.arma_pesada_horizonte",
        "weapon.form.bow",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.bow", "weapon.compat.ranged"),
    ),
    (
        "weapon.type.nareth.guarda_camara_invertida",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.nareth.guarda_referencia",
        "weapon.form.hammer",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.varzeas.arma_dique",
        "weapon.form.hammer",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.varzeas.guarda_salmoura",
        "weapon.form.dagger",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.varzeas.arma_pesada_transferencia",
        "weapon.form.crossbow",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.crossbow", "weapon.compat.ranged"),
    ),
    (
        "weapon.type.varzeas.guarda_transferencia",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.altos.arma_contrapeso",
        "weapon.form.hammer",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.altos.guarda_escora",
        "weapon.form.axe",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.altos.arma_pesada_pedreira",
        "weapon.form.crossbow",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.crossbow", "weapon.compat.ranged"),
    ),
    (
        "equipment.altos.campaign.p30.guarda_contraforte_final",
        "weapon.form.hammer",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "equipment.altos.special.guarda_ordem_profunda",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
)

EXPECTED_CONFINS_P36_WEAPONS = (
    (
        "equipment.confins.campaign.p36.guarda_ultimo_protocolo",
        "weapon.form.hammer",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
)

EXPECTED_CONFINS_DUNGEON_WEAPONS = (
    (
        "equipment.confins.special.guarda_duas_versoes",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
)


EXPECTED_CONFINS_CRAFT_WEAPONS = (
    (
        "craft.confins.ferreiro.principal.lamina_baliza",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "craft.confins.ferreiro.secundaria.guarda_marcha",
        "weapon.form.dagger",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "craft.confins.ferreiro.2h.arco_retorno",
        "weapon.form.bow",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.bow", "weapon.compat.ranged"),
    ),
)


def test_canonical_registry_matches_all_22_contract_rows():
    assert len(EXPECTED_CANONICAL_WEAPONS) == 22
    expected_rows = (
        *EXPECTED_CANONICAL_WEAPONS,
        *EXPECTED_CONFINS_P36_WEAPONS,
        *EXPECTED_CONFINS_DUNGEON_WEAPONS,
        *EXPECTED_CONFINS_CRAFT_WEAPONS,
    )
    assert len(expected_rows) == 27
    expected_ids = tuple(row[0] for row in expected_rows)
    canonical_row_ids = tuple(row[0] for row in _CANONICAL_WEAPON_ROWS)
    assert len(canonical_row_ids) == len(set(canonical_row_ids))
    # The 24 contract rows come first; the v1.0.0 base catalog (20 rows) follows, then the
    # 120 weapons of O Despertar dos Flagelos (20 per set).
    assert len(WEAPON_DEFINITIONS) == len(canonical_row_ids) + 20 + 120
    assert canonical_row_ids == expected_ids
    assert tuple(WEAPON_DEFINITIONS)[: len(expected_ids)] == expected_ids
    assert {
        (
            definition.weapon_type_id,
            definition.weapon_form,
            definition.handedness,
            definition.slot_eligibility,
            tuple(sorted(definition.compatibility_tags)),
        )
        for definition in WEAPON_DEFINITIONS.values()
        if definition.weapon_type_id in expected_ids
    } == {
        (weapon_id, form, hands, slot, tuple(sorted(tags)))
        for weapon_id, form, hands, slot, tags in expected_rows
    }
    assert "weapon_family" not in {entry.name for entry in fields(WeaponDefinition)}


def test_weapon_form_vocabulary_is_closed_and_invalid_values_are_rejected():
    assert set(WEAPON_FORM_LABELS) == {
        "weapon.form.sword",
        "weapon.form.dagger",
        "weapon.form.throwing_dagger",
        "weapon.form.axe",
        "weapon.form.hammer",
        "weapon.form.spear",
        "weapon.form.bow",
        "weapon.form.crossbow",
        "weapon.form.staff",
        "weapon.form.chakram",
        "weapon.form.double_blade",
        "weapon.form.halberd",
        "weapon.form.javelin",
        "weapon.form.scepter",
        "weapon.form.orb",
        "weapon.form.shield",
    }
    assert "weapon.form.rod" not in WEAPON_FORM_LABELS
    assert set(HANDEDNESS_LABELS) == {"weapon.hands.one", "weapon.hands.two"}
    assert set(COMPATIBILITY_LABELS) == {
        "weapon.compat.melee",
        "weapon.compat.bow",
        "weapon.compat.crossbow",
        "weapon.compat.ranged",
        "weapon.compat.magic",
    }
    with pytest.raises(ValueError, match="known form"):
        replace(
            WEAPON_DEFINITIONS["weapon.type.tdo.arma_caminhante"],
            weapon_form="weapon.form.unknown",
        )


def test_form_handedness_slot_and_compatibility_remain_separate_values():
    assert SLOT_ELIGIBILITY_LABELS == {
        "weapon.slot.main_only": "Principal ou Secundária",
        "weapon.slot.secondary_only": "Principal ou Secundária",
        "weapon.slot.main_two_handed": "Duas Mãos",
    }
    main_only = WEAPON_DEFINITIONS["weapon.type.tdo.arma_caminhante"]
    secondary_only = WEAPON_DEFINITIONS["weapon.type.tdo.guarda_caminhante"]
    assert main_only.handedness == secondary_only.handedness == "weapon.hands.one"
    assert main_only.slot_eligibility == "weapon.slot.main_only"
    assert secondary_only.slot_eligibility == "weapon.slot.secondary_only"
    assert (
        replace(main_only, weapon_form="weapon.form.axe").weapon_form
        == "weapon.form.axe"
    )
    assert (
        replace(main_only, slot_eligibility="weapon.slot.secondary_only").slot_eligibility
        == "weapon.slot.secondary_only"
    )
    assert (
        replace(
            main_only,
            compatibility_tags=frozenset({"weapon.compat.bow", "weapon.compat.ranged"}),
        ).compatibility_tags
        == frozenset({"weapon.compat.bow", "weapon.compat.ranged"})
    )


def test_legacy_resolution_requires_an_exact_stable_identity():
    assert resolve_weapon_metadata(
        {"weapon_type_id": "weapon.type.tdo.arma_caminhante", "item_name": "Nome localizado"}
    ).definition == WEAPON_DEFINITIONS["weapon.type.tdo.arma_caminhante"]
    assert resolve_weapon_metadata(
        {"item_name": "Arma do Caminhante", "slot": "Principal"}
    ).status == WeaponMetadataStatus.UNMAPPED
    assert resolve_weapon_metadata(
        {"weapon_type_id": "weapon.type.unknown", "item_name": "Arco antigo"}
    ).status == WeaponMetadataStatus.UNMAPPED
    assert weapon_definition("weapon.type.unknown") is None


def test_materialization_tags_only_explicit_canonical_weapons():
    weapon = materialize_equipment(
        "canonical-weapon",
        "Comum",
        1,
        weapon_type_id="weapon.type.tdo.arma_pesada_caminhante",
    )
    assert weapon["weapon_type_id"] == "weapon.type.tdo.arma_pesada_caminhante"
    assert weapon["slot"] == "2H"
    snapshot = item_snapshot_from_persisted(
        item_instance_id="canonical-weapon",
        equipped_slot="Principal",
        item_slot="2H",
        item_level=1,
        rarity="Comum",
        payload=weapon,
    )
    assert snapshot.item_slot == "2H"

    legacy_looking_name = materialize_equipment(
        "legacy-looking-name",
        "Comum",
        1,
        forced_name="Arma do Caminhante",
        forced_slot="Principal",
    )
    assert "weapon_type_id" not in legacy_looking_name
    assert resolve_weapon_metadata(legacy_looking_name).status == WeaponMetadataStatus.UNMAPPED
    shield = materialize_equipment(
        "non-weapon",
        "Comum",
        1,
        forced_name="Escudo do Arco",
        forced_slot="Acessório",
    )
    assert "weapon_type_id" not in shield
    with pytest.raises(ValueError, match="slot does not match"):
        materialize_equipment(
            "canonical-slot-conflict",
            "Comum",
            1,
            weapon_type_id="weapon.type.tdo.arma_caminhante",
            forced_slot="Secundária",
        )


@pytest.mark.parametrize(
    ("recipe_id", "expected_id"),
    [
        ("recipe.tdo.blacksmith.walker_weapon.epico", "weapon.type.tdo.arma_caminhante"),
        ("recipe.tdo.blacksmith.walker_guard.raro", "weapon.type.tdo.guarda_caminhante"),
        (
            "recipe.tdo.blacksmith.walker_greatweapon.comum",
            "weapon.type.tdo.arma_pesada_caminhante",
        ),
        ("recipe.vde.blacksmith.vale_weapon.raro", "weapon.type.vde.arma_vale"),
        ("recipe.vde.blacksmith.entwined_guard.raro", "weapon.type.vde.guarda_enredada"),
        ("recipe.vde.blacksmith.bonds_greatweapon.raro", "weapon.type.vde.arma_pesada_lacos"),
        ("recipe.nareth.blacksmith.meridian_weapon.raro", "weapon.type.nareth.arma_meridiano"),
        ("recipe.nareth.blacksmith.marker_guard.raro", "weapon.type.nareth.guarda_marco"),
        (
            "recipe.nareth.blacksmith.horizon_greatweapon.raro",
            "weapon.type.nareth.arma_pesada_horizonte",
        ),
        ("recipe.varzeas.blacksmith.dike_weapon.raro", "weapon.type.varzeas.arma_dique"),
        ("recipe.varzeas.blacksmith.brine_guard.raro", "weapon.type.varzeas.guarda_salmoura"),
        (
            "recipe.varzeas.blacksmith.transfer_greatweapon.raro",
            "weapon.type.varzeas.arma_pesada_transferencia",
        ),
        ("recipe.tdo.galerias.guarda_primeiro_selo", "weapon.type.tdo.guarda_primeiro_selo"),
        ("recipe.vde.santuario.guarda_no_antigo", "weapon.type.vde.guarda_no_antigo"),
        ("recipe.nareth.observatorio.guarda_referencia", "weapon.type.nareth.guarda_referencia"),
        (
            "recipe.confins.contradicoes.guarda_duas_versoes",
            "equipment.confins.special.guarda_duas_versoes",
        ),
    ],
)
def test_exact_current_recipe_ids_resolve_to_canonical_weapon(recipe_id, expected_id):
    assert weapon_type_id_for_recipe(recipe_id) == expected_id


def test_reward_source_mapping_is_exact_and_unmapped_sources_stay_unmapped():
    assert weapon_type_id_for_reward_source(
        "p18.o_arconte_invertido:equipment:1"
    ) == "weapon.type.nareth.guarda_camara_invertida"
    assert weapon_type_id_for_reward_source(
        "p24.a_matriz_rubra:equipment:guard"
    ) == "weapon.type.varzeas.guarda_transferencia"
    assert weapon_type_id_for_reward_source(
        "p24.a_matriz_rubra:equipment:other"
    ) is None


def test_active_art_weapon_requirements_match_the_current_explicit_matrix():
    melee = frozenset({"weapon.compat.melee"})
    ranged = frozenset({"weapon.compat.bow", "weapon.compat.crossbow", "weapon.compat.ranged"})
    assert ART_WEAPON_REQUIREMENTS == {
        SENTINEL_ART_IDS["golpe_de_guarda"]: melee,
        SENTINEL_ART_IDS["quebra_postura"]: melee,
        SENTINEL_ART_IDS["impacto_resoluto"]: melee,
        SENTINEL_ART_IDS["golpe_de_rechaco"]: melee,
        ERRANTE_ART_IDS["corte_veloz"]: melee,
        ERRANTE_ART_IDS["ferida_profunda"]: melee,
        ERRANTE_ART_IDS["golpe_oportuno"]: melee,
        ERRANTE_ART_IDS["corte_duplo"]: melee,
        ERRANTE_ART_IDS["brecha_mortal"]: melee,
        VIGIA_ART_IDS["disparo_preciso"]: ranged,
        VIGIA_ART_IDS["marca_da_presa"]: ranged,
        VIGIA_ART_IDS["saraivada"]: ranged,
        VIGIA_ART_IDS["tiro_calculado"]: ranged,
        VIGIA_ART_IDS["voleio"]: ranged,
    }
    sentinel_art = ACTIVE_ART_DEFINITIONS[SENTINEL_ART_IDS["golpe_de_guarda"]]
    vigia_art = ACTIVE_ART_DEFINITIONS[VIGIA_ART_IDS["disparo_preciso"]]
    defensive_art = ACTIVE_ART_DEFINITIONS[SENTINEL_ART_IDS["muralha_breve"]]
    assert weapon_requirement_satisfied(sentinel_art, melee)
    assert not weapon_requirement_satisfied(sentinel_art, ranged)
    assert weapon_requirement_satisfied(vigia_art, frozenset({"weapon.compat.bow"}))
    assert weapon_requirement_satisfied(vigia_art, frozenset({"weapon.compat.crossbow"}))
    # Chakram, Adaga de Arremesso e Azagaia carregam só `ranged` e liberam as Artes de disparo.
    for name in ("chakram", "adaga_de_arremesso", "azagaia"):
        tags = WEAPON_DEFINITIONS[f"weapon.type.base.{name}"].compatibility_tags
        assert weapon_requirement_satisfied(vigia_art, tags), name
    assert not weapon_requirement_satisfied(vigia_art, melee)
    assert not weapon_requirement_satisfied(vigia_art, frozenset())
    assert weapon_requirement_satisfied(defensive_art, frozenset())


def test_weapon_incompatible_art_detail_keeps_compatibility_as_a_mechanical_rule():
    """Parte I §8: sem campo de Requisito de Arma; a regra é verificada ao equipar."""
    art_id = VIGIA_ART_IDS["disparo_preciso"]
    view = ActiveArtCharacterView(
        character_id=uuid4(),
        character_name="Teste",
        character_class="vigia",
        level=10,
        selected_path=None,
        combat_configuration_version=0,
        slots=(ActiveArtSlotSnapshot(1, art_id),),
        available_art_ids=(art_id,),
        foreground=False,
        weapon_incompatible_art_ids=(art_id,),
    )
    detail = render_art_detail(view, art_id)

    assert "arma à distância compatível" not in detail.text
    assert "Requisito" not in detail.text
    buttons = [
        button.text
        for row in detail.keyboard.inline_keyboard
        for button in row
    ]
    assert "❌ Desequipar da Arte I" in buttons
    assert "2️⃣ Equipar na Arte II" in buttons

    unconfigured = render_art_detail(replace(view, slots=()), art_id)
    unconfigured_buttons = [
        button.text
        for row in unconfigured.keyboard.inline_keyboard
        for button in row
    ]
    assert not any(text.startswith("❌ Desequipar") for text in unconfigured_buttons)


def test_errante_corte_duplo_detail_shows_two_hits_and_explicit_weapon_requirement():
    art_id = ERRANTE_ART_IDS["corte_duplo"]
    definition = ACTIVE_ART_DEFINITIONS[art_id]
    assert definition.character_class == "errante"
    assert definition.min_level == 18
    assert definition.path_id is None
    assert definition.weapon_requirement == frozenset({"weapon.compat.melee"})

    view = ActiveArtCharacterView(
        character_id=uuid4(),
        character_name="Teste",
        character_class="errante",
        level=18,
        selected_path="carrasco",
        combat_configuration_version=0,
        slots=(),
        available_art_ids=(art_id,),
        foreground=False,
    )
    detail = render_art_detail(view, art_id)
    assert "Corte Duplo" in detail.text
    assert "Dano · 70% ATQ por golpe" in plain(detail.text)
    assert "Acerta 2 vezes" in plain(detail.text)
    assert "Recarga · 3 Rodadas" in plain(detail.text)
    assert "Arma corpo a corpo compatível" not in detail.text


def test_every_weapon_has_exactly_one_group_tag_and_shield_has_none():
    from asterion.domain.weapon_metadata import WEAPON_GROUP_TAGS

    for definition in WEAPON_DEFINITIONS.values():
        groups = definition.compatibility_tags & set(WEAPON_GROUP_TAGS)
        if definition.weapon_form == "weapon.form.shield":
            assert definition.compatibility_tags == frozenset()
            assert definition.weapon_group is None
        else:
            assert len(groups) == 1
            assert definition.weapon_group in groups
        if definition.compatibility_tags & {"weapon.compat.bow", "weapon.compat.crossbow"}:
            assert definition.weapon_group == "weapon.compat.ranged"


def test_group_tags_follow_the_author_decisions_for_the_base_catalog():
    group = {
        wid.rsplit(".", 1)[1]: d.weapon_group
        for wid, d in WEAPON_DEFINITIONS.items()
        if wid.startswith("weapon.type.base.")
    }
    ranged = ("chakram", "adaga_de_arremesso", "azagaia", "arco", "besta_de_mao", "besta_pesada")
    for name in ranged:
        assert group[name] == "weapon.compat.ranged", name
    for name in ("cetro", "orbe", "cajado"):
        assert group[name] == "weapon.compat.magic", name
    assert group["escudo"] is None
    melee = ("espada", "adaga", "maca", "martelo_de_guerra", "lanca", "alabarda", "lamina_dupla")
    for name in melee:
        assert group[name] == "weapon.compat.melee", name
    # Arte labels keep showing only the Art-relevant tags.
    assert WEAPON_DEFINITIONS["weapon.type.base.arco"].compatibility_label == "Arco"
    assert WEAPON_DEFINITIONS["weapon.type.base.chakram"].compatibility_label == ""
