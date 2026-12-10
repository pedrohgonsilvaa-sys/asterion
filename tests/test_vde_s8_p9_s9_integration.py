from decimal import Decimal

from asterion.application.character_surfaces import (
    BestiaryRecordView,
    CodexEntryView,
    KnowledgeView,
)
from asterion.bot.character_surfaces_ui import render_bestiary_root, render_codex_category
from asterion.domain.road import (
    EXPLORATION_PROFILES,
    HUNT_PROFILES,
    MATERIAL_POOLS,
    VDE_BAIXIOS_LOCATION,
    VDE_BAIXIOS_PROFILE,
    VDE_BAIXIOS_ROUND_FAMILIARITY,
    VDE_CREATURES,
    VDE_TURF_LEECH,
    creature_for,
)


def test_baixios_hunt_and_exploration_profiles_match_v104():
    hunt = HUNT_PROFILES[VDE_BAIXIOS_LOCATION]
    assert hunt is VDE_BAIXIOS_PROFILE
    assert hunt.creature_weights == (
        ("lesma_turfa", 20),
        ("aranha_cipo", 18),
        ("cervo_no", 16),
        ("sanguessuga_turfa", 17),
        ("casca_errante", 14),
        ("mariposa_breu_verde", 12),
        ("viuva_cipos", 1),
        ("carrasco_casca", 2),
    )
    assert sum(weight for _, weight in hunt.creature_weights) == 100
    assert hunt.variant_chance == 15
    assert hunt.round_familiarity == VDE_BAIXIOS_ROUND_FAMILIARITY
    assert all(creature_id in MATERIAL_POOLS for creature_id, _ in hunt.creature_weights)

    exploration = EXPLORATION_PROFILES[VDE_BAIXIOS_LOCATION]

    def weights(category):
        return {
            item.key: item.weight for item in exploration.results if item.category == category
        }

    assert weights("great_discovery") == {"brazier_turfa": 50, "galeria_afogada": 50}
    assert weights("knowledge") == {"marcas_agua": 60, "rastros_turfa": 40}
    assert weights("narrative") == {"agua_sem_reflexo": 55, "raizes_lama": 45}
    assert weights("combat") == {
        "lesma_turfa": 20,
        "aranha_cipo": 18,
        "cervo_no": 16,
        "sanguessuga_turfa": 18,
        "casca_errante": 14,
        "mariposa_breu_verde": 14,
    }
    assert sum(weights("combat").values()) == 100
    assert weights("resource") == {"erva": 35, "resina": 30, "couro": 25, "ferro": 10}
    assert weights("atmospheric") == {"agua_negra": 34, "troncos_submersos": 33, "luz_turfa": 33}
    assert not any(
        creature_for(item.creature_id).category == "elite"
        for item in exploration.results
        if item.category == "combat" and item.creature_id is not None
    )
    assert {
        item.result_id: item.unique
        for item in exploration.results
        if item.category == "great_discovery"
    } == {
        "explore.vde.baixios.braseiro_turfa_fria": True,
        "explore.vde.baixios.galeria_afogada": True,
    }

    by_id = {creature.creature_id: creature for creature in VDE_CREATURES}
    assert set(by_id) >= {
        "sanguessuga_turfa",
        "casca_errante",
        "mariposa_breu_verde",
        "viuva_cipos",
        "carrasco_casca",
    }
    assert VDE_TURF_LEECH.actions[1][28] == Decimal("0.30")
    assert VDE_TURF_LEECH.actions[2][29] == Decimal("0.55")
    assert by_id["casca_errante"].category == "uncommon"
    assert by_id["carrasco_casca"].category == "elite"


def test_codex_and_bestiary_navigation_includes_only_acquired_vales_data():
    locked = KnowledgeView("sentinela", (), (), (), frozenset())
    assert "Vales dos Enforcados" not in render_codex_category(locked, "regions").text
    assert "Vales dos Enforcados" not in render_bestiary_root(locked).text

    codex = KnowledgeView(
        "sentinela",
        (
            CodexEntryView(
                "codex.location.baixios_enredados",
                "Baixios Enredados",
                "regions",
                110,
                "vde.location.baixios_enredados",
                (),
            ),
        ),
        (
            BestiaryRecordView(
                "casca_errante",
                "Casca Errante",
                "observed",
                "Observado",
                (),
                (),
                (),
                (),
            ),
        ),
        (),
        frozenset({"vde.location.baixios_enredados"}),
    )
    screen = render_codex_category(codex, "regions")
    callbacks = [
        button.callback_data
        for row in screen.keyboard.inline_keyboard
        for button in row
    ]
    assert "kb:r:vde" in callbacks
    assert "Baixios Enredados" not in render_codex_category(locked, "regions").text
    bestiary = render_bestiary_root(codex)
    assert "🪢 <b>Vales dos Enforcados</b> · <code>1 Criatura</code>" in bestiary.text
    assert "kb:br:vde" in [
        button.callback_data
        for row in bestiary.keyboard.inline_keyboard
        for button in row
    ]







