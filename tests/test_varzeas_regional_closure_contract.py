from decimal import Decimal
from uuid import uuid4

from asterion.application.cosmetic_catalog import COSMETICS_BY_ID
from asterion.application.knowledge_catalog import (
    ACHIEVEMENTS,
    CODEX_BY_ID,
    CODEX_FRAGMENTS,
)
from asterion.application.varzeas_feats import (
    VARZEAS_BASE_CREATURES,
    VARZEAS_UNIQUE_EXPLORATION,
)
from asterion.domain.campaign_combat import campaign_boss_multipliers
from asterion.domain.combat import _resolve_phase_triggers
from asterion.domain.equipment_modifications import (
    ENCHANTMENT_FAMILIES,
    RUNE_FAMILIES,
    enchantment_potency_for,
    rune_potency_for,
)
from asterion.domain.professions import (
    RECIPE_BY_ID,
    RECIPE_DEFINITIONS,
    recipe_crown_cost,
)
from asterion.domain.regional_equipment import regional_template
from asterion.domain.road import (
    RULESET,
    VARZEAS_CAMPAIGN_BOSSES,
    CreatureCombatantSpec,
    create_creature_party_combat,
    road_enemy_stats,
)
from asterion.domain.varzeas_bosses import (
    MATRIX_PHASE_II,
    MATRIX_PHASE_III,
    configure_varzeas_campaign_boss,
    varzeas_boss_phase_evidence,
)

D = Decimal


def _boss_combat(creature, group_size: int = 1):
    combat = create_creature_party_combat(
        uuid4(),
        "Ilyan",
        "sentinela",
        "remanescente",
        D("5000"),
        (
            CreatureCombatantSpec(
                creature,
                40,
                "enemy",
                campaign_boss_group_size=group_size,
            ),
        ),
        player_level=40,
        ruleset_version=RULESET,
    )
    return configure_varzeas_campaign_boss(
        combat,
        creature.creature_id,
        shared=group_size > 1,
    )


def test_varzeas_campaign_bosses_use_only_global_campaign_scaling():
    for creature in VARZEAS_CAMPAIGN_BOSSES:
        solo = road_enemy_stats(creature, 40)
        for size in range(1, 5):
            combat = _boss_combat(creature, size)
            assert combat.fighters["enemy"].level == 40
            assert combat.fighters["enemy"].stats == road_enemy_stats(
                creature, 40, None, campaign_boss_multipliers(size)
            )
        two = _boss_combat(creature, 2).fighters["enemy"].stats
        assert two.defense == solo.defense
        assert two.agility == solo.agility


def test_matrix_actions_phases_healing_limits_and_telegraphs_are_explicit():
    combat = _boss_combat(VARZEAS_CAMPAIGN_BOSSES[0])
    actions = combat.enemy_actions
    assert set(actions) == {
        "pulso_regulador",
        "coleta_dirigida",
        "membrana_contencao",
        "transferencia_externa",
        "regulacao_emergencia",
        "sobrecarga_matriz",
        "triagem_terminal",
    }
    assert actions["pulso_regulador"].coefficient == D("0.80")
    assert actions["pulso_regulador"].target_mode == "all_opponents"
    assert actions["pulso_regulador"].cooldown == 3
    assert actions["coleta_dirigida"].coefficient == D("1.00")
    assert actions["coleta_dirigida"].attack_debuff == D("0.10")
    assert actions["coleta_dirigida"].duration == 2
    assert actions["coleta_dirigida"].cooldown == 3
    assert actions["coleta_dirigida"].skip_if_target_effect_active == "coleta_dirigida"

    membrane = actions["membrana_contencao"]
    assert membrane.self_barrier_hp_fraction == D("0.08")
    assert membrane.self_barrier_duration == 2
    assert membrane.cooldown == 4
    assert membrane.skip_if_barrier_active is True
    assert membrane.skip_if_actor_last_action == ("sobrecarga_matriz",)

    transfer = actions["transferencia_externa"]
    assert transfer.coefficient == D("1.65")
    assert transfer.prepared is True
    assert transfer.cooldown == 4

    heal = actions["regulacao_emergencia"]
    assert heal.phase_ids == ("II",)
    assert heal.cooldown == 4
    assert heal.max_uses_per_combat == 3
    assert heal.heal_coefficient * combat.fighters["enemy"].stats.attack == (
        combat.fighters["enemy"].stats.hp * D("0.04")
    )
    assert heal.skip_if_barrier_active is True

    overload = actions["sobrecarga_matriz"]
    assert overload.coefficient == D("1.10")
    assert overload.target_mode == "all_opponents"
    assert overload.prepared is True
    assert overload.phase_ids == ("III",)
    assert overload.cooldown == 5
    assert overload.skip_if_actor_last_action == ("membrana_contencao",)

    terminal = actions["triagem_terminal"]
    assert terminal.coefficient == D("1.35")
    assert terminal.phase_ids == ("III",)
    assert terminal.actor_per_bonus_if_target_hp_fraction_at_most == D("0.10")
    assert terminal.actor_per_bonus_hp_fraction_threshold == D("0.40")
    assert terminal.cooldown == 3

    enemy = combat.fighters["enemy"]
    enemy.hp = enemy.stats.hp * D("0.70")
    _resolve_phase_triggers(combat)
    assert combat.phase_id == "II"
    assert MATRIX_PHASE_II in combat.phase_triggered_ids
    assert "phase:persistencia" in varzeas_boss_phase_evidence(combat)
    enemy.hp = enemy.stats.hp * D("0.35")
    _resolve_phase_triggers(combat)
    assert combat.phase_id == "III"
    assert MATRIX_PHASE_III in combat.phase_triggered_ids
    assert "phase:emergencia" in varzeas_boss_phase_evidence(combat)


def test_quarantine_custodian_has_no_unpublished_phases_or_economy_actions():
    combat = _boss_combat(VARZEAS_CAMPAIGN_BOSSES[1])
    actions = combat.enemy_actions
    assert set(actions) == {
        "golpe_isolamento",
        "rota_selada",
        "correcao_perimetro",
        "fecho_quarentena",
    }
    assert actions["golpe_isolamento"].coefficient == D("1.00")
    route = actions["rota_selada"]
    assert (route.coefficient, route.duration, route.cooldown) == (
        D("0.90"),
        2,
        3,
    )
    assert route.effect_stat == "agility"
    assert route.skip_if_target_effect_active == "rota_selada"
    assert actions["correcao_perimetro"].coefficient == D("1.25")
    assert actions["correcao_perimetro"].cooldown == 3
    finisher = actions["fecho_quarentena"]
    assert finisher.coefficient == D("1.75")
    assert finisher.prepared is True
    assert finisher.cooldown == 4
    assert combat.phase_triggers == ()


def test_varzeas_campaign_boss_masteries_require_published_evidence():
    matrix = _boss_combat(VARZEAS_CAMPAIGN_BOSSES[0])
    assert "phase:persistencia" not in varzeas_boss_phase_evidence(matrix)
    assert "phase:emergencia" not in varzeas_boss_phase_evidence(matrix)
    assert "action:transferencia_externa" not in varzeas_boss_phase_evidence(matrix)

    custodian = _boss_combat(VARZEAS_CAMPAIGN_BOSSES[1])
    assert "action:rota_selada" not in varzeas_boss_phase_evidence(custodian)
    assert "action:fecho_quarentena" not in varzeas_boss_phase_evidence(custodian)


def test_grade_iv_normal_equipment_family_catalog_matches_published_names_and_baselines():
    expected = {
        "Arma do Dique": (
            "blacksmith", "Principal", "material.varzeas.ferro_de_salmoura",
            "material.varzeas.soro_antigo", D("0.70"),
        ),
        "Guarda de Salmoura": (
            "blacksmith", "Secundária", "material.varzeas.ferro_de_salmoura",
            "material.varzeas.soro_antigo", D("0.70"),
        ),
        "Arma Pesada de Transferência": (
            "blacksmith", "2H", "material.varzeas.ferro_de_salmoura",
            "material.varzeas.soro_antigo", D("0.70"),
        ),
        "Elmo das Válvulas": (
            "blacksmith", "Cabeça", "material.varzeas.ferro_de_salmoura",
            "material.varzeas.soro_antigo", D("0.70"),
        ),
        "Couraça das Várzeas": (
            "blacksmith", "Torso", "material.varzeas.ferro_de_salmoura",
            "material.varzeas.soro_antigo", D("0.70"),
        ),
        "Manoplas Ferruginosas": (
            "blacksmith", "Mãos", "material.varzeas.ferro_de_salmoura",
            "material.varzeas.soro_antigo", D("0.70"),
        ),
        "Grevas do Porto": (
            "blacksmith", "Pés", "material.varzeas.ferro_de_salmoura",
            "material.varzeas.soro_antigo", D("0.70"),
        ),
        "Capuz de Junco": (
            "leatherworker", "Cabeça", "material.varzeas.couro_de_varzea",
            "material.varzeas.junco_ferruginoso", D("0.70"),
        ),
        "Veste Encerada": (
            "leatherworker", "Torso", "material.varzeas.couro_de_varzea",
            "material.varzeas.junco_ferruginoso", D("0.70"),
        ),
        "Luvas de Várzea": (
            "leatherworker", "Mãos", "material.varzeas.couro_de_varzea",
            "material.varzeas.junco_ferruginoso", D("0.70"),
        ),
        "Botas da Salmoura": (
            "leatherworker", "Pés", "material.varzeas.couro_de_varzea",
            "material.varzeas.junco_ferruginoso", D("0.70"),
        ),
        "Selo de Transferência": (
            "jeweler", "Acessório", "material.varzeas.ferro_de_salmoura",
            "material.varzeas.soro_antigo", D("0.60"),
        ),
        "Relicário de Restituição": (
            "jeweler", "Artefato", "material.varzeas.ferro_de_salmoura",
            "material.varzeas.soro_antigo", D("0.60"),
        ),
    }
    recipes = [
        recipe
        for recipe in RECIPE_DEFINITIONS
        if recipe.grade == 4
        and recipe.output_kind == "equipment"
        and recipe.unlock_id is None
    ]
    assert sum(recipe.creation_enabled for recipe in recipes) == 126
    by_name = {}
    for recipe in recipes:
        template = regional_template(recipe.output_id)
        source_name = template.source_name if template else recipe.name
        by_name.setdefault(source_name, []).append(recipe)
    assert set(expected) <= set(by_name)
    for name, (profession, slot, primary, secondary, ratio) in expected.items():
        family = by_name[name]
        assert {recipe.rarity for recipe in family} == {"Comum", "Raro", "Épico"}
        for recipe in family:
            assert recipe.profession_id == profession
            template = regional_template(recipe.output_id)
            assert recipe.output_name == (template.display_name if template else name)
            assert recipe.output_slot == slot
            assert recipe.primary_material_id in {
                "material.varzeas.ferro_de_salmoura",
                "material.varzeas.couro_de_varzea",
            }
            assert recipe.secondary_material_id in {
                "material.varzeas.soro_antigo",
                "material.varzeas.junco_ferruginoso",
            }
            assert recipe.primary_ratio == ratio
            assert recipe.grade == 4
            assert recipe.creation_enabled is (template is not None)
            assert recipe.unlock_id is None
        assert family[0].primary_material_id == primary
        assert family[0].secondary_material_id == secondary


def test_grade_iv_rune_and_enchantment_catalogs_match_source_values_and_costs():
    rune_attributes = {
        "Dique": "ATQ",
        "Contenção": "DEF",
        "Junco": "AGI",
        "Triagem": "PER",
        "Emergência": "CRIT",
        "Restituição": "HP",
        "Margem": "Esquiva",
        "Válvula": "Bloqueio",
    }
    rune_power = {
        "HP": ("0.45%", "0.65%", "0.80%"),
        "ATQ": ("0.45%", "0.65%", "0.80%"),
        "DEF": ("0.80%", "1.10%", "1.40%"),
        "AGI": ("0.80%", "1.10%", "1.40%"),
        "PER": ("0.50 p.p.", "0.50 p.p.", "0.75 p.p."),
        "CRIT": ("0.50 p.p.", "0.50 p.p.", "0.75 p.p."),
        "Esquiva": ("0.25 p.p.", "0.50 p.p.", "0.50 p.p."),
        "Bloqueio": ("0.50 p.p.", "0.50 p.p.", "0.75 p.p."),
    }
    assert {family: RUNE_FAMILIES[family][0] for family in rune_attributes} == rune_attributes
    assert len(
        [
            recipe
            for recipe in RECIPE_DEFINITIONS
            if recipe.grade == 4 and recipe.output_kind == "rune"
        ]
    ) == 16
    rune_slugs = {
        "Dique": "dike",
        "Contenção": "containment",
        "Junco": "reed",
        "Triagem": "triage",
        "Emergência": "emergency",
        "Restituição": "restitution",
        "Margem": "margin",
        "Válvula": "valve",
    }
    for family, stat in rune_attributes.items():
        assert tuple(
            rune_potency_for(family, rarity, 4)
            for rarity in ("Rara", "Épica", "Lendária")
        ) == rune_power[stat]
        for rarity, level, essences, metal, catalysts, fragments, crowns in (
            ("Rara", 5, 4, 2, 0, 2, 21),
            ("Épica", 10, 7, 3, 1, 4, 42),
        ):
            rarity_id = "rara" if rarity == "Rara" else "epica"
            recipe = RECIPE_BY_ID[
                f"recipe.varzeas.artificer.rune.{rune_slugs[family]}.{rarity_id}"
            ]
            assert (recipe.grade, recipe.required_level, recipe.rarity) == (4, level, rarity)
            assert recipe.output_family == family
            assert recipe.output_id.startswith("rune.varzeas.")
            materials = {
                material.material_id: material.quantity
                for material in recipe.fixed_materials
            }
            expected_materials = {
                "material.varzeas.soro_antigo": essences,
                "material.varzeas.ferro_de_salmoura": metal,
                "material.varzeas.fragmento_aprimoramento_iv": fragments,
            }
            if catalysts:
                expected_materials["material.varzeas.catalisador_elite_iv"] = catalysts
            assert materials == expected_materials
            assert recipe_crown_cost(recipe, 40) == crowns

    enchantment_attributes = {
        "Fio do Dique": "ATQ",
        "Pele de Contenção": "DEF",
        "Passo de Junco": "AGI",
        "Marca de Triagem": "PER",
        "Eco de Emergência": "CRIT",
        "Sopro de Restituição": "HP",
        "Véu da Margem": "Esquiva",
        "Selo da Válvula": "Bloqueio",
    }
    enchantment_power = {
        "HP": ("0.15%", "0.30%", "0.40%"),
        "ATQ": ("0.15%", "0.30%", "0.40%"),
        "DEF": ("0.30%", "0.55%", "0.80%"),
        "AGI": ("0.30%", "0.55%", "0.80%"),
        "PER": ("0.25 p.p.", "0.50 p.p.", "0.50 p.p."),
        "CRIT": ("0.25 p.p.", "0.50 p.p.", "0.50 p.p."),
        "Esquiva": ("0.25 p.p.", "0.25 p.p.", "0.50 p.p."),
        "Bloqueio": ("0.25 p.p.", "0.50 p.p.", "0.50 p.p."),
    }
    enchantment_slugs = {
        "Fio do Dique": "dike_wire",
        "Pele de Contenção": "containment_skin",
        "Passo de Junco": "reed_step",
        "Marca de Triagem": "triage_mark",
        "Eco de Emergência": "emergency_echo",
        "Sopro de Restituição": "restitution_breath",
        "Véu da Margem": "margin_veil",
        "Selo da Válvula": "valve_seal",
    }
    assert {
        family: ENCHANTMENT_FAMILIES[family] for family in enchantment_attributes
    } == enchantment_attributes
    assert len(
        [
            recipe
            for recipe in RECIPE_DEFINITIONS
            if recipe.grade == 4 and recipe.output_kind == "enchantment"
        ]
    ) == 17  # 16 normal recipes plus the direct P24 recipe.
    for family, stat in enchantment_attributes.items():
        assert tuple(
            enchantment_potency_for(family, rarity, 4)
            for rarity in ("Raro", "Épico", "Lendário")
        ) == enchantment_power[stat]
        for rarity, rarity_id, level, essences, metal, catalysts, crowns in (
            ("Raro", "raro", 5, 3, 1, 0, 14),
            ("Épico", "epico", 10, 5, 2, 1, 28),
        ):
            recipe = RECIPE_BY_ID[
                f"recipe.varzeas.artificer.enchantment.{enchantment_slugs[family]}.{rarity_id}"
            ]
            assert (recipe.grade, recipe.required_level, recipe.rarity) == (4, level, rarity)
            assert recipe.output_family == family
            assert recipe.output_id == stat
            materials = {
                material.material_id: material.quantity
                for material in recipe.fixed_materials
            }
            expected_materials = {
                "material.varzeas.soro_antigo": essences,
                "material.varzeas.ferro_de_salmoura": metal,
            }
            if catalysts:
                expected_materials["material.varzeas.catalisador_elite_iv"] = catalysts
            assert materials == expected_materials
            assert recipe_crown_cost(recipe, 40) == crowns

    assert not any(
        recipe.grade == 4
        and recipe.output_kind in {"rune", "enchantment"}
        and recipe.rarity == "Lendário"
        for recipe in RECIPE_DEFINITIONS
    )


def test_varzeas_consumables_and_three_special_recipes_use_exact_published_costs():
    expected_consumables = {
        "consumable.heal.varzeas.iv": (
            9, 7,
            {"material.varzeas.junco_ferruginoso": 3, "material.varzeas.soro_antigo": 1},
        ),
        "consumable.purification.varzeas.iv": (
            9, 11,
            {"material.varzeas.junco_ferruginoso": 2, "material.varzeas.soro_antigo": 2},
        ),
        "consumable.antidote.varzeas.iv": (
            9, 11,
            {"material.varzeas.junco_ferruginoso": 4, "material.varzeas.soro_antigo": 1},
        ),
        "consumable.vigor.varzeas.iv": (
            10, 35,
            {
                "material.varzeas.junco_ferruginoso": 6,
                "material.varzeas.soro_antigo": 4,
                "material.varzeas.catalisador_elite_iv": 1,
            },
        ),
        "consumable.protection.varzeas.iv": (
            9, 14,
            {"material.varzeas.junco_ferruginoso": 3, "material.varzeas.soro_antigo": 2},
        ),
        "consumable.dispeller.varzeas.iv": (
            10, 18,
            {"material.varzeas.junco_ferruginoso": 2, "material.varzeas.soro_antigo": 3},
        ),
        "consumable.warding.varzeas.iv": (
            12, 21,
            {"material.varzeas.junco_ferruginoso": 4, "material.varzeas.soro_antigo": 2},
        ),
    }
    for consumable_id, (level, crowns, expected_materials) in expected_consumables.items():
        recipe = next(
            recipe
            for recipe in RECIPE_DEFINITIONS
            if recipe.output_id == consumable_id and recipe.output_kind == "consumable"
        )
        assert recipe.grade == 4
        assert recipe.required_level == level
        assert recipe_crown_cost(recipe, 40) == crowns
        assert {
            material.material_id: material.quantity
            for material in recipe.fixed_materials
        } == expected_materials

    expected_specials = {
        "recipe.varzeas.enfermaria.mascara_triagem_silenciosa": (
            ("leatherworker", 9), "Máscara da Triagem Silenciosa", "Cabeça",
            "equipment", "Raro", 1, 9, True, 25,
            {
                "material.varzeas.couro_de_varzea": 6,
                "material.varzeas.junco_ferruginoso": 2,
                "material.varzeas.fragmento_aprimoramento_iv": 4,
                "material.varzeas.nucleo_enfermaria_afundada": 1,
            },
        ),
        "recipe.varzeas.cisterna.peitoral_fluxo_contido": (
            ("blacksmith", 10), "Peitoral do Fluxo Contido", "Torso",
            "equipment", "Épico", 2, 10, True, 70,
            {
                "material.varzeas.ferro_de_salmoura": 14,
                "material.varzeas.soro_antigo": 6,
                "material.varzeas.catalisador_elite_iv": 4,
                "material.varzeas.fragmento_aprimoramento_iv": 12,
                "material.varzeas.nucleo_cisterna_transferencia": 1,
            },
        ),
        "recipe.varzeas.matriz.regulacao": (
            ("artificer", 10), "Regulação da Matriz", "HP",
            "enchantment", "Épico", None, 10, False, 28,
            {
                "material.varzeas.soro_antigo": 5,
                "material.varzeas.ferro_de_salmoura": 2,
                "material.varzeas.catalisador_elite_iv": 1,
                "material.varzeas.nucleo_matriz_rubra": 1,
            },
        ),
    }
    for recipe_id, (
        profession, name, slot_or_stat, output_kind, rarity, sw, level,
        _creation_enabled, expected_crowns, expected_materials,
    ) in expected_specials.items():
        recipe = RECIPE_BY_ID[recipe_id]
        assert (recipe.profession_id, recipe.required_level) == profession
        assert recipe.name == name
        assert recipe.output_kind == output_kind
        assert recipe.grade == 4
        assert recipe.rarity == rarity
        if sw is not None:
            assert recipe.sw == sw
        assert recipe.required_level == level
        # Recipe discovery is gated separately from equipment/enchantment output.
        assert recipe.unlock_id == recipe_id
        # As peças de receita especial saíram do jogo em 2026-12-25; o Encantamento fica.
        assert recipe.creation_enabled is (output_kind == "enchantment")
        assert recipe_crown_cost(recipe, 40) == expected_crowns
        assert {
            material.material_id: material.quantity
            for material in recipe.fixed_materials
        } == expected_materials
        if recipe_id == "recipe.varzeas.matriz.regulacao":
            assert recipe.fixed_crown_cost == expected_crowns
            assert recipe.output_id == slot_or_stat
            assert enchantment_potency_for("Regulação da Matriz", "Épico", 4) == "0.30%"
        else:
            assert recipe.fixed_crown_cost is None
            assert recipe.output_slot == slot_or_stat


def test_varzeas_closure_catalog_has_all_feats_codex_and_unassigned_cosmetics():
    expected_feats = {
        "feat.varzeas.agua_de_ferro",
        "feat.varzeas.entre_os_diques",
        "feat.varzeas.o_pulso_sob_a_lama",
        "feat.varzeas.hortos_vazios",
        "feat.varzeas.nome_recuperado",
        "feat.varzeas.transferencia",
        "feat.varzeas.sem_paciente",
        "feat.varzeas.fluxo_contido",
        "feat.varzeas.quarentena_encerrada",
        "feat.varzeas.persistencia_tem_preco",
        "feat.varzeas.matriz_silenciada",
        "feat.varzeas.naturalista_das_varzeas",
        "feat.varzeas.cartografo_carmesim",
    }
    assert {
        item.achievement_id
        for item in ACHIEVEMENTS
        if item.achievement_id.startswith("feat.varzeas.")
    } == expected_feats
    assert len(VARZEAS_BASE_CREATURES) == 9
    assert len(VARZEAS_UNIQUE_EXPLORATION) == len(set(VARZEAS_UNIQUE_EXPLORATION)) == 11

    expected_cosmetics = {
        "Andarilho da Salmoura": "title",
        "Guardião dos Diques": "title",
        "Testemunha de Hemaris": "title",
        "Persistente sem Protocolo": "title",
        "Moldura Ferruginosa": "frame",
        "Moldura de Vidro Escurecido": "frame",
        "Sobrevivente das Várzeas": "appearance",
    }
    cosmetics = [
        item for item in COSMETICS_BY_ID.values()
        if item.cosmetic_id.startswith("cosmetic.") and ".varzeas." in item.cosmetic_id
    ]
    assert len(cosmetics) == 7
    assert {item.name: item.cosmetic_type for item in cosmetics} == expected_cosmetics
    # 2026-12-28: cada um tem um Feito que o concede (antes não havia como ganhar).
    assert {item.achievement_id for item in cosmetics} <= expected_feats
    assert len({item.achievement_id for item in cosmetics}) == 7
    # v1.85: Pedro pediu Origem nestes sete; a região aparece como Origem em vez do texto padrão.
    assert all(item.origin == "Várzeas Carmesins" for item in cosmetics)

    for entry_id, category in (
        ("codex.history.queda_operacional_matriz_rubra", "history"),
        ("codex.mystery.quarentena_sem_supervisao", "mysteries"),
    ):
        assert CODEX_BY_ID[entry_id].category == category
    p24 = CODEX_FRAGMENTS["codex.fragment.varzeas.p24.queda_operacional_matriz_rubra"]
    assert "responsáveis políticos" in p24.text
    assert "cadeia completa da Ruptura" in p24.text
    s24 = CODEX_FRAGMENTS["codex.fragment.varzeas.s24.quarentena_sem_supervisao"]
    assert "não punição moral" in s24.text
    assert "não atribui culpa" in s24.text






