from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from asterion.application.road import (
    NARETH_EXPLORATION_UNIQUE_XP,
)
from asterion.application.round import RoundService
from asterion.domain.combat import allowed_actions
from asterion.domain.road import (
    EXPLORATION_CATEGORY_WEIGHTS,
    EXPLORATION_PROFILES,
    HUNT_PROFILES,
    MATERIAL_POOLS,
    NARETH_CAMPOS_EXPLORATION_PROFILE,
    NARETH_CAMPOS_LOCATION,
    NARETH_CAMPOS_PROFILE,
    NARETH_CANAIS_LOCATION,
    NARETH_CANAIS_PROFILE,
    NARETH_OBSERVATORIO_EXPLORATION_PROFILE,
    NARETH_OBSERVATORIO_LOCATION,
    NARETH_OBSERVATORIO_PROFILE,
    VARIANT_POOL,
    creature_for,
)
from asterion.infrastructure.db.models import (
    HuntRound,
    HuntRoundEncounter,
)


async def _exercise_nareth_local_activities(
    road, actor, monkeypatch, creature_id: str, exploration_result_id: str
):
    from dataclasses import replace

    import asterion.application.road as road_module
    import asterion.application.round as round_module
    from tests.helpers.pvpve import start_manual_hunt_after_no_match

    local = await road.resume(actor)
    assert local is not None and local.hunt_enabled and local.explore_enabled
    rounds = RoundService(road.sessions, "ocaso")
    locked = await rounds.prepare_round(actor, 5)
    assert locked is not None and locked.familiar is False

    monkeypatch.setattr(
        road_module,
        "_explore_result",
        lambda *_args, **_kwargs: (
            "great_discovery",
            exploration_result_id,
            "A descoberta do Braseiro foi registrada.",
        ),
    )
    exploration = await road.explore(actor)
    assert exploration is not None and exploration.kind == "exploration"
    await road.acknowledge_result(actor, exploration.attempt_id)

    original_road_create = road_module.create_road_combat
    original_round_create = round_module.create_road_combat

    def safe_combat(create, *args, **kwargs):
        combat = create(*args, **kwargs)
        enemy = combat.fighters["enemy"]
        enemy.stats = replace(enemy.stats, attack=1)
        return combat

    monkeypatch.setattr(
        road_module,
        "create_road_combat",
        lambda *args, **kwargs: safe_combat(original_road_create, *args, **kwargs),
    )
    monkeypatch.setattr(
        round_module,
        "create_road_combat",
        lambda *args, **kwargs: safe_combat(original_round_create, *args, **kwargs),
    )
    monkeypatch.setattr(
        road_module, "select_creature", lambda *_args, **_kwargs: creature_for(creature_id)
    )
    monkeypatch.setattr(
        round_module, "select_creature", lambda *_args, **_kwargs: creature_for(creature_id)
    )
    hunt = await start_manual_hunt_after_no_match(road, actor, monkeypatch)
    assert hunt is not None and hunt.kind == "combat" and hunt.activity_id is not None
    for _ in range(100):
        if hunt.kind != "combat":
            break
        action = "art" if "art" in allowed_actions(hunt.combat) else "attack"
        hunt = await road.action(actor, hunt.activity_id, hunt.combat.version, action)
    assert hunt is not None and hunt.kind == "hunt_victory"
    await road.acknowledge_result(actor)
    ready = await rounds.prepare_round(actor, 5)
    assert ready is not None and ready.kind == "round_prepare"

    async def no_round_match(*_args, **_kwargs):
        return False

    rounds.pvpve.queue_round_hunt = no_round_match
    started = await rounds.start_round(actor, ready.round_id, ready.state_version)
    assert started is not None and started.kind == "round_active"
    async with road.sessions.begin() as session:
        state = await session.get(HuntRound, started.round_id)
        assert state is not None
        state.next_resolution_at = datetime.now(UTC) - timedelta(seconds=1)
    await rounds.advance_due_rounds()
    async with road.sessions() as session:
        state = await session.get(HuntRound, started.round_id)
        encounter = await session.scalar(
            select(HuntRoundEncounter).where(HuntRoundEncounter.round_id == started.round_id)
        )
        assert state is not None and state.completed_encounters == 1
        assert encounter is not None and encounter.status == "completed"
        assert encounter.creature_id == creature_id






def test_nareth_canais_hunt_and_exploration_profiles_match_authority():
    profile = HUNT_PROFILES[NARETH_CANAIS_LOCATION]
    assert profile.creature_weights == (
        ("galgo_meridiano", 20),
        ("abutre_marco", 17),
        ("errante_valas", 15),
        ("escaravelho_canal", 21),
        ("cervo_horizonte", 23),
        ("alfa_horizonte", 2),
        ("serpe_eixo", 2),
    )
    assert profile.variant_chance == 12
    assert profile.hunt_unlock == "hunt.manual.nareth.canais_secos"
    assert profile.round_familiarity == "hunt_round.nareth.canais_secos"
    assert NARETH_CANAIS_PROFILE == profile
    assert all(creature_id in MATERIAL_POOLS for creature_id, _ in profile.creature_weights)
    assert VARIANT_POOL["escaravelho_canal"] == ("resistant", "agile")
    assert VARIANT_POOL["cervo_horizonte"] == ("furious", "resistant")
    assert VARIANT_POOL["alfa_horizonte"] == ()
    assert VARIANT_POOL["serpe_eixo"] == ()
    assert {
        creature_id: (creature_for(creature_id).unlock_level, creature_for(creature_id).max_level)
        for creature_id, _ in profile.creature_weights
    } == {
        "galgo_meridiano": (21, 24),
        "abutre_marco": (21, 24),
        "errante_valas": (21, 25),
        "escaravelho_canal": (23, 26),
        "cervo_horizonte": (23, 27),
        "alfa_horizonte": (23, 24),
        "serpe_eixo": (25, 27),
    }

    explore = EXPLORATION_PROFILES[NARETH_CANAIS_LOCATION]
    assert explore.category_weights == tuple(EXPLORATION_CATEGORY_WEIGHTS.items())
    weights = {
        category: {
            result.key: result.weight
            for result in explore.results
            if result.category == category
        }
        for category in (
            "great_discovery",
            "knowledge",
            "narrative",
            "combat",
            "resource",
            "atmospheric",
        )
    }
    assert weights["great_discovery"] == {
        "braseiro_canal_alto": 50,
        "entrada_galerias": 50,
    }
    assert weights["knowledge"] == {
        "comporta_sem_agua": 55,
        "marcas_vazao": 45,
    }
    assert weights["narrative"] == {
        "pedra_raspada": 55,
        "ponte_seco": 45,
    }
    assert weights["combat"] == {
        "galgo": 20,
        "abutre": 15,
        "errante": 15,
        "escaravelho": 25,
        "cervo": 25,
    }
    assert weights["resource"] == {
        "bronze": 35,
        "erva": 30,
        "po": 25,
        "couro": 10,
    }
    assert weights["atmospheric"] == {
        "canal_some": 34,
        "eco_ponte": 33,
        "vento_comporta": 33,
    }
    canais_unique = (
        "explore.nareth.canais.braseiro_canal_alto",
        "explore.nareth.canais.entrada_galerias_meridiano",
        "explore.nareth.canais.comporta_sem_agua",
        "explore.nareth.canais.pedra_raspada",
    )
    assert {key: NARETH_EXPLORATION_UNIQUE_XP[key] for key in canais_unique} == {
        "explore.nareth.canais.braseiro_canal_alto": 3744,
        "explore.nareth.canais.entrada_galerias_meridiano": 3744,
        "explore.nareth.canais.comporta_sem_agua": 1170,
        "explore.nareth.canais.pedra_raspada": 0,
    }






def test_nareth_campos_hunt_and_exploration_profiles_match_authority():
    profile = HUNT_PROFILES[NARETH_CAMPOS_LOCATION]
    assert profile == NARETH_CAMPOS_PROFILE
    assert profile.creature_weights == (
        ("lebre_marco_torto", 20),
        ("escaravelho_canal", 18),
        ("cervo_horizonte", 16),
        ("serpe_campinas", 17),
        ("casco_invertido", 14),
        ("mariposa_eixo", 12),
        ("serpe_eixo", 1),
        ("custodio_invertido", 2),
    )
    assert sum(weight for _, weight in profile.creature_weights) == 100
    assert profile.variant_chance == 15
    assert {
        creature_id: (creature_for(creature_id).unlock_level, creature_for(creature_id).max_level)
        for creature_id, _ in profile.creature_weights
    } == {
        "lebre_marco_torto": (21, 24),
        "escaravelho_canal": (23, 26),
        "cervo_horizonte": (23, 27),
        "serpe_campinas": (25, 28),
        "casco_invertido": (25, 29),
        "mariposa_eixo": (26, 29),
        "serpe_eixo": (25, 27),
        "custodio_invertido": (28, 30),
    }
    assert VARIANT_POOL["escaravelho_canal"] == ("resistant", "agile")
    assert VARIANT_POOL["cervo_horizonte"] == ("furious", "resistant")
    assert VARIANT_POOL["serpe_campinas"] == ("venomous", "agile")
    assert VARIANT_POOL["casco_invertido"] == ("resistant", "furious")
    assert VARIANT_POOL["mariposa_eixo"] == ("agile", "furious")
    assert VARIANT_POOL["serpe_eixo"] == ()
    assert VARIANT_POOL["custodio_invertido"] == ()

    explore = NARETH_CAMPOS_EXPLORATION_PROFILE
    assert EXPLORATION_PROFILES[NARETH_CAMPOS_LOCATION] == explore
    weights = {
        category: {
            result.key: result.weight
            for result in explore.results
            if result.category == category
        }
        for category in (
            "great_discovery",
            "knowledge",
            "narrative",
            "combat",
            "resource",
            "atmospheric",
        )
    }
    assert weights == {
        "great_discovery": {"braseiro_linha_quebrada": 50, "linha_nao_fecha": 50},
        "knowledge": {"sombras_discordam": 60, "rastros_capim": 40},
        "narrative": {"marco_costas": 55, "distancia_silencio": 45},
        "combat": {
            "lebre": 20,
            "escaravelho": 18,
            "cervo": 16,
            "serpe": 18,
            "casco": 14,
            "mariposa": 14,
        },
        "resource": {"couro": 30, "erva": 25, "po": 30, "bronze": 15},
        "atmospheric": {"declive": 34, "ceu_grande": 33, "duas_linhas": 33},
    }
    assert NARETH_EXPLORATION_UNIQUE_XP["explore.nareth.campos.braseiro_linha_quebrada"] == 4448
    assert NARETH_EXPLORATION_UNIQUE_XP["explore.nareth.campos.linha_que_nao_fecha"] == 4448
    assert NARETH_EXPLORATION_UNIQUE_XP["explore.nareth.campos.sombras_que_discordam"] == 1390




def test_nareth_observatorio_hunt_and_exploration_profiles_match_authority():
    profile = HUNT_PROFILES[NARETH_OBSERVATORIO_LOCATION]
    assert profile == NARETH_OBSERVATORIO_PROFILE
    assert profile.creature_weights == (
        ("aferidor_solto", 35),
        ("casco_invertido", 22),
        ("mariposa_eixo", 19),
        ("vigia_meridiano", 21),
        ("custodio_invertido", 3),
    )
    assert sum(weight for _, weight in profile.creature_weights) == 100
    assert profile.variant_chance == 18
    assert {
        creature_id: (creature_for(creature_id).unlock_level, creature_for(creature_id).max_level)
        for creature_id, _ in profile.creature_weights
    } == {
        "aferidor_solto": (21, 25),
        "casco_invertido": (25, 29),
        "mariposa_eixo": (26, 29),
        "vigia_meridiano": (28, 30),
        "custodio_invertido": (28, 30),
    }
    assert VARIANT_POOL["vigia_meridiano"] == ("resistant", "furious")
    assert VARIANT_POOL["custodio_invertido"] == ()

    explore = NARETH_OBSERVATORIO_EXPLORATION_PROFILE
    assert EXPLORATION_PROFILES[NARETH_OBSERVATORIO_LOCATION] == explore
    weights = {
        category: {
            result.key: result.weight
            for result in explore.results
            if result.category == category
        }
        for category in (
            "great_discovery",
            "knowledge",
            "narrative",
            "combat",
            "resource",
            "atmospheric",
        )
    }
    assert weights == {
        "great_discovery": {"braseiro_eixo": 50, "observatorio_afundado": 50},
        "knowledge": {"prumo_fora": 60, "placas_calibracao": 40},
        "narrative": {"bracos_imoveis": 55, "linha_gravada": 45},
        "combat": {"aferidor": 35, "casco": 23, "mariposa": 19, "vigia": 23},
        "resource": {"bronze": 35, "po": 35, "erva": 20, "couro": 10},
        "atmospheric": {"piso_marcado": 34, "torre_baixa": 33, "horizonte_medido": 33},
    }
    assert NARETH_EXPLORATION_UNIQUE_XP["explore.nareth.observatorio.braseiro_do_eixo"] == 4952
    assert (
        NARETH_EXPLORATION_UNIQUE_XP[
            "explore.nareth.observatorio.entrada_observatorio_afundado"
        ]
        == 4952
    )
    assert NARETH_EXPLORATION_UNIQUE_XP["explore.nareth.observatorio.prumo_fora_do_centro"] == 1548


