"""Mede a Provacao de Classe (6 Classes, 3 etapas) no motor real. Somente leitura, sem banco.

So conta como aprovado quem vence, mantem o aliado vivo e cumpre a condicao ensinada na etapa.
Nivel 10, kit Comum +0 do nivel, sem Caminho nem Talento, sem Pocao. O jogo permite ate 3 Pocoes
por luta, entao o jogador real tem mais folga do que esta medida mostra.

Jogadores simulados:
- bom: escolhe a melhor acao da vez e procura cumprir a condicao.
- normal: igual, mas em 25% das vezes erra e so ataca.

Uso: python scripts/sim_provacao.py LUTAS [--sem-kit] [--ataque 0.9] [--nivel 10]
``--ataque`` multiplica o ATQ dos Ecos, para testar um ajuste antes de gravar.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from decimal import Decimal
from random import Random
from uuid import UUID

from sim_desbravar import CLASSES, RACE, allowed_actions, kit

from asterion.domain import class_trials as ct
from asterion.domain.combat import Fighter, act, start_combat
from asterion.domain.combat_math import resolve_combat_stats

# Artes que ensinam a condicao de cada etapa e completam a build.
ARTS = {
    ("sentinela", 1): "golpe_de_guarda muralha_breve impacto_resoluto",
    ("sentinela", 2): "golpe_de_guarda quebra_postura impacto_resoluto",
    ("sentinela", 3): "golpe_de_guarda muralha_breve impacto_resoluto",
    ("errante", 1): "corte_veloz ferida_profunda golpe_oportuno",
    ("errante", 2): "corte_veloz ferida_profunda passo_velado",
    ("errante", 3): "corte_veloz ferida_profunda golpe_oportuno",
    ("vigia", 1): "disparo_preciso marca_da_presa saraivada",
    ("vigia", 2): "disparo_preciso marca_da_presa saraivada",
    ("vigia", 3): "disparo_preciso marca_da_presa olho_da_vigilia",
    ("tecelao", 1): "fio_cortante chama_tecida ruptura_da_trama",
    ("tecelao", 2): "fio_cortante chama_tecida ruptura_da_trama",
    ("tecelao", 3): "fio_cortante chama_tecida veu_entrelacado",
    ("oraculo", 1): "sinal_funesto ruina_predita veu_premonitorio",
    ("oraculo", 2): "sinal_funesto ruina_predita veu_premonitorio",
    ("oraculo", 3): "sinal_funesto ruina_predita veu_premonitorio",
    ("luminar", 1): "fulgor renovacao egide_solar",
    ("luminar", 2): "fulgor renovacao julgamento",
    ("luminar", 3): "fulgor renovacao egide_solar",
}
ART_IDS = {
    "sentinela": ct.SENTINEL_ART_IDS, "errante": ct.ERRANTE_ART_IDS, "vigia": ct.VIGIA_ART_IDS,
    "tecelao": ct.TECELAO_ART_IDS, "oraculo": ct.ORACULO_ART_IDS, "luminar": ct.LUMINAR_ART_IDS,
}
# Artes que o jogador prepara logo (abre a licao) ou guarda para o momento certo.
SETUP = {("sentinela", 2): "quebra_postura", ("vigia", 3): "olho_da_vigilia",
         ("luminar", 2): "julgamento"}
HOLD = {("sentinela", 3): "impacto_resoluto", ("errante", 3): "golpe_oportuno",
        ("tecelao", 3): "veu_entrelacado", ("oraculo", 2): "veu_premonitorio",
        ("oraculo", 3): "veu_premonitorio"}
NAMES = {"sentinela": "sentinel"}
EXCEPT_CONTEXT = ("sentinela",)


def progress(cls, stage, combat, seen, done, context):
    """Le os eventos novos com as mesmas funcoes que o jogo usa para validar a etapa."""
    check = getattr(ct, f"{NAMES.get(cls, cls)}_conditions_for_event")
    seen, done = set(seen), set(done)
    for raw in (*combat.events, *combat.mechanic_events):
        event = ct.trial_event_from_combat_event(combat, raw)
        if event.event_id in seen:
            continue
        seen.add(event.event_id)
        if cls in EXCEPT_CONTEXT:
            done.update(check(stage, event))
        else:
            found, context = check(stage, event, context)
            done.update(found)
    return seen, done, context


def life(combat, team_keys) -> float:
    total = 0.0
    for key in team_keys:
        fighter = combat.fighters[key]
        pending = sum(
            float(dot.snapshot_attack) * 0.1 * dot.stacks * max(0, dot.remaining)
            for dot in combat.dot_states.get(fighter.id, ())
        )
        shield = 0.8 * float(sum(layer.value for layer in fighter.barrier_layers))
        total += max(0.0, float(fighter.hp) - pending + shield) / float(fighter.stats.hp)
    return total / len(team_keys)


def fight(cls, stage, policy, index, attack, kit_level, level=10):
    rng = Random(f"{cls}:{stage}:{policy}:{index}")
    arts = tuple(ART_IDS[cls][name] for name in ARTS[cls, stage].split())
    equipment = kit(cls, kit_level).contribution() if kit_level else None
    stats = resolve_combat_stats(cls, level, RACE, equipment, None, ())
    prefix = NAMES.get(cls, cls)
    definition = getattr(ct, f"{prefix}_stage_definition")(stage, allowed_art_ids=arts)
    player = Fighter("player", "Sim", level, stats, stats.hp, race=RACE, character_class=cls)
    combat = getattr(ct, f"create_{prefix}_trial_combat")(player, definition)
    for fighter in combat.fighters.values():
        if fighter.id != "player" and fighter.stats.attack > 0:
            fighter.stats = replace(
                fighter.stats, attack=Decimal(round(fighter.stats.attack * Decimal(str(attack))))
            )
    combat = start_combat(ct.reset_trial_combat(combat, definition, stats.hp))
    combat.id = UUID(int=rng.getrandbits(128))
    team = {entity.entity_id: entity.team for entity in definition.entities}
    foes = [k for k, f in combat.fighters.items() if team.get(f.id) == "hostile"]
    allies = [k for k, f in combat.fighters.items() if team.get(f.id) == "ally"]
    needed = set(definition.required_conditions)
    state = progress(cls, stage, combat, (), (), {})
    setup_art = ART_IDS[cls].get(SETUP.get((cls, stage)))
    hold_art = ART_IDS[cls].get(HOLD.get((cls, stage)))
    actions = 0
    while not combat.result and actions < 200:
        actions += 1
        options = []
        for key in allowed_actions(combat):
            for target in (*foes, "player", *allies):
                after = act(combat, key, target_id=target)
                if after is not combat:
                    options.append((key, after))
        if not options:
            break
        attacks = [after for key, after in options if key == "attack"]
        if policy == "normal" and attacks and rng.random() < 0.25:
            combat = attacks[0]
            state = progress(cls, stage, combat, *state)
            continue

        def score(item, before=combat, known=state):
            key, after = item
            _, done, context = progress(cls, stage, after, *known)
            gain = life(before, foes) - life(after, foes)
            gain += life(after, ["player"]) - life(before, ["player"])
            if allies:
                gain += life(after, allies) - life(before, allies)
                if after.fighters[allies[0]].hp <= 0:
                    gain -= 9
            missing = needed - known[1]
            if missing:
                learned = bool(done & missing)
                gain += 0.6 * len(done & missing) + 0.25 * (context != known[2])
                if (cls, stage) == ("sentinela", 3) and key == "defend" and before.prepared_action:
                    gain += 0.6  # Defender o Martelo abre a Retaliação, que é a lição
                if key == setup_art:
                    gain += 0.6
                if key == hold_art and not learned and context == known[2]:
                    gain -= 0.6
                # Nao acaba a luta antes de aprender a licao da etapa.
                if after.result == "victory" and not needed <= done:
                    gain -= 5
            if after.result == "defeat":
                gain -= 9
            return gain

        combat = max(options, key=score)[1]
        state = progress(cls, stage, combat, *state)
    won = all(combat.fighters[k].hp <= 0 for k in foes) and combat.fighters["player"].hp > 0
    alive = all(combat.fighters[k].hp > 0 for k in allies)
    left = float(combat.fighters["player"].hp / stats.hp)
    return won and alive, needed <= state[1], combat.round, left


def job(args):
    cls, stage, policy, runs, attack, kit_level = args
    rows = [fight(cls, stage, policy, i, attack, kit_level) for i in range(runs)]
    passed = [r for r in rows if r[0] and r[1]]
    return {
        "key": args,
        "pass": 100 * len(passed) / runs,
        "no_lesson": 100 * sum(r[0] and not r[1] for r in rows) / runs,
        "rounds": sum(r[2] for r in rows) / runs,
        "left": 100 * sum(r[3] for r in passed) / len(passed) if passed else 0,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--kit", type=int, default=10, help="nivel do equipamento; 0 = sem")
    parser.add_argument("--ataque", default="1.0", help="um ou mais, separados por virgula")
    args = parser.parse_args()
    factors = [float(value) for value in args.ataque.split(",")]
    jobs = [
        (cls, stage, policy, args.lutas, factor, args.kit)
        for cls in CLASSES for stage in (1, 2, 3) for policy in ("normal", "bom")
        for factor in factors
    ]
    with ProcessPoolExecutor() as pool:
        results = list(pool.map(job, jobs))
    print("% aprovado (venceu sem cumprir a condicao | rodadas | HP que sobra)")
    for result in results:
        cls, stage, policy, _, factor, _ = result["key"]
        print(
            f"  {cls:10} {stage} {policy:6} ATQ x{factor:.2f} {result['pass']:4.0f}%"
            f" ({result['no_lesson']:3.0f}% | {result['rounds']:4.1f} | {result['left']:3.0f}%)"
        )


if __name__ == "__main__":
    main()