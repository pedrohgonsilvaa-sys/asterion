"""Mede o PvP 1x1 entre as seis Classes no motor real. Somente leitura, sem banco.

Personagem tipico de ``sim_jogador_real`` (Raro +3, joias, Talentos), Artes gerais, sem
Caminho: e quem ainda nao escolheu (ou nao pode: antes do Nv.10). Turnos
simultaneos: ``--motor arena`` (Arena, Duelo, PvPvE: quem cai antes da vez nao age) ou
``--motor guilda`` (Batalha de Guildas: todas as acoes contam). Sem Pocao: PvP nao permite.

Uso: python scripts/sim_pvp.py LUTAS [--niveis 10,30,60] [--motor guilda] [--semente b]
     [--calibrar RODADAS]
Com ``--calibrar``, procura, em cada nivel de --niveis (dentre os de PVP_LEVELS), o fator que
aproxima todas de 50%.
"""

from __future__ import annotations

import argparse
import os
import pickle
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from copy import copy
from dataclasses import replace
from decimal import Decimal
from itertools import combinations
from math import exp, log
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from sim_desbravar import CLASSES, RACE, act, allowed_actions, arts_for, road, value
from sim_jogador_real import loadout, stats_of

from asterion.domain import balance, simultaneous_round
from asterion.domain import combat as combat_engine
from asterion.domain.balance import PVP_CLASS_DAMAGE
from asterion.domain.combat import (
    CONSUMABLE_ACTION,
    choice_state,
    combat_consumable_options,
    resolve_simultaneous_round,
    use_combat_consumable,
)
from asterion.domain.consumables import CONSUMABLE_CATALOG, ConsumableFamily
from asterion.domain.paths import PATH_CLASS

BUILD = {"raridade": None, "grau": 0, "style": 0, "luta": "", "sorteios": 0}
POLICY_RNG_OFFSET = 1_000_003
MAX_ROUNDS = 100
ARTS: dict[tuple[str, int], tuple[str, ...]] = {}  # preenchido uma vez, para todos os processos


def pick_arts(key):
    return key, arts_for(*key)


def share_arts(arts, build) -> None:
    ARTS.update(arts)
    set_build(build)


# Partes que a luta nao altera (acoes, fichas) ou que so crescem (eventos, imutaveis).
SHARED = (
    "player_actions", "player_actions_by_fighter", "enemy_actions",
    "player_configuration_snapshots", "configuration_snapshot",
)
LOGS = ("events", "mechanic_events")


def quick_copy(item):
    if not isinstance(item, combat_engine.Combat):
        return pickle.loads(pickle.dumps(item, -1))
    kept = {name: getattr(item, name) for name in (*SHARED, *LOGS) if hasattr(item, name)}
    bare = copy(item)
    for name in kept:
        setattr(bare, name, None)
    clone = pickle.loads(pickle.dumps(bare, -1))
    for name, part in kept.items():
        setattr(clone, name, list(part) if name in LOGS else part)
    return clone


def fast_copies() -> None:
    """So na simulacao: copia o combate bem mais rapido que ``deepcopy``."""
    combat_engine.deepcopy = simultaneous_round.deepcopy = quick_copy


def gear_of(cls: str, level: int, path: str | None):
    """O personagem tipico (``sim_jogador_real``), ou o das opcoes --style/--raridade/--grau."""
    donor = path or next(key for key, value in PATH_CLASS.items() if value == cls)
    style = BUILD["style"]
    if style < 0:  # misto: cada lado, em cada luta, tem a sua preferencia de Talentos
        style = uuid5(NAMESPACE_URL, f"talentos:{BUILD['luta']}:{cls}:{path}").int % 3
    roll = 0
    if BUILD["sorteios"]:  # cada lado, em cada luta, tem pecas com outros atributos
        roll = 1 + uuid5(NAMESPACE_URL, f"pecas:{BUILD['luta']}:{cls}:{path}").int % (
            BUILD["sorteios"])
    equipment = loadout(donor, level, BUILD["raridade"], BUILD["grau"], style, roll)
    return replace(equipment, selected_path=path if level >= 10 else None)


def spec(cls: str, level: int, side: str, path: str | None = None, arts=None):
    equipment = gear_of(cls, level, path)
    return road.PlayerCombatantSpec(
        side, f"id-{side}", side, cls, RACE, level, stats_of(cls, level, equipment).hp,
        equipment, ARTS[cls, level] if arts is None else arts,
    )


def set_build(build) -> None:
    BUILD.update(build)
    fast_copies()


def standing_view(combat, key: str, engine: str):
    """O combate como ``key`` o ve ao escolher: so ele age, e o sorteio e outro.

    O cursor do sorteio e deslocado para a politica nao espiar o critico ou a esquiva reais.
    """
    if engine == "arena":
        view = choice_state(combat, key)
    else:
        view = copy(simultaneous_round.seat(combat, key))
    view.order, view.turn_index, view.turn_deadline = (key,), 0, None
    view.rng_cursor += POLICY_RNG_OFFSET
    return view


# Cinto (decisão do autor, 2026-12-28): SIM_FRASCOS=1 deixa os dois lados usarem a Poção de Cura
# e o Preparado de Proteção da Região deles; SIM_FRASCOS=2 abre todos os frascos de luta, com as
# misturas, os óleos e os arremessáveis. O motor aplica os limites de PvP (3 e 1 cura).
FLASKS = {
    grade: tuple(
        item.id for item in CONSUMABLE_CATALOG.values()
        if item.grade == grade
        and item.belt_item
        and (
            os.environ["SIM_FRASCOS"] == "2"
            or item.family in {ConsumableFamily.HEALING, ConsumableFamily.PROTECTION}
        )
    )
    for grade in range(1, 7)
} if os.environ.get("SIM_FRASCOS") in {"1", "2"} else {}


def _grade(combat, key: str) -> int:
    return max(1, min(6, (combat.fighters[key].level + 9) // 10))


def options_of(combat, key: str, foe: str, engine: str):
    """``[((acao, alvo), nota)]`` olhando so a propria acao."""
    view = standing_view(combat, key, engine)
    found = []
    for action in allowed_actions(view, key):
        for target in (foe, key):
            after = act(view, action, target_id=target, actor_key=key)
            if after is not view:
                found.append(((action, target), value(view, after, key, foe)))
                break
    for option in combat_consumable_options(view, FLASKS.get(_grade(view, key), ()), actor_key=key):
        if option.effect_id:
            continue  # Purificação e afins: fora da conta
        target = option.target_id or key
        after = use_combat_consumable(view, option.item_id, target_id=target, actor_key=key)
        if after is not view:
            choice = (f"{CONSUMABLE_ACTION}{option.item_id}", target)
            found.append((choice, value(view, after, key, foe)))
    return found


def resolve(combat, choices, engine: str):
    if engine == "arena":
        return resolve_simultaneous_round(combat, choices)
    return simultaneous_round.resolve_round(combat, choices)


def outcome_value(before, after, me: str, foe: str) -> float:
    if after.result and all(after.fighters[key].hp <= 0 for key in (me, foe)):
        return 0.0
    return value(before, after, me, foe)


def choose(combat, engine: str) -> dict:
    """Os dois lados escolhem ao mesmo tempo, sem ver a escolha real do outro.

    Cada lado supoe que o outro fara a melhor acao "solta" (conta publica, feita so com o
    estado da mesa) e responde a essa suposicao; assim Defender, Cura e Barreira tem valor.
    """
    sides = (("player", "enemy"), ("enemy", "player"))
    loose = {me: options_of(combat, me, foe, engine) for me, foe in sides}
    guess = {me: max(found, key=lambda item: item[1])[0] for me, found in loose.items() if found}
    table = copy(combat)
    table.rng_cursor += POLICY_RNG_OFFSET
    picked = {}
    for me, foe in sides:
        if me not in guess:
            continue
        picked[me] = max(
            loose[me],
            key=lambda item: (
                outcome_value(
                    table,
                    resolve(table, {me: item[0], **({foe: guess[foe]} if foe in guess else {})},
                            engine),
                    me, foe,
                ),
                item[1],
            ),
        )[0]
    return picked


def fight(combat, engine: str = "arena"):
    """Luta ate o fim. Devolve ``(1, 0.5 ou 0 do lado "player", rodadas, acoes usadas)``."""
    if engine == "guilda":
        combat = simultaneous_round.open_first_round(combat)
    used = []
    for _ in range(MAX_ROUNDS):
        if combat.result:
            break
        choices = choose(combat, engine)
        used += [(key, action) for key, (action, _) in choices.items()]
        combat = resolve(combat, choices, engine)
    left, right = (combat.fighters[key].hp > 0 for key in ("player", "enemy"))
    return (0.5 if left == right else float(left)), combat.round, used


def duel(left: str, right: str, level: int, index: int, engine: str = "arena", seed: str = "a",
         make=spec):
    """Pontos de ``left``; a cada luta par/impar ele troca de lado."""
    first, second = (left, right) if index % 2 == 0 else (right, left)
    BUILD["luta"] = f"{seed}:{left}:{right}:{level}:{index}"
    combat = road.create_player_versus_player_combat(
        uuid5(NAMESPACE_URL, f"pvp:{seed}:{first}:{second}:{level}:{index}"),
        (make(first, level, "player"),), (make(second, level, "enemy"),), full_hp=True,
    )
    agility = [combat.fighters[key].stat("agility") for key in ("player", "enemy")]
    score, rounds, used = fight(combat, engine)
    fast = None
    if agility[0] != agility[1]:
        fast = score if agility[0] > agility[1] else 1 - score
    if index % 2:
        score = 1 - score
    return score, rounds, fast, used


def job(args):
    left, right, level, runs, factors, engine, seed = args
    PVP_CLASS_DAMAGE.update(factors)
    return [
        (left, right, level, *duel(left, right, level, index, engine, seed))
        for index in range(runs)
    ]


def table_row(name: str, row) -> str:
    """Uma linha da tabela de balance.py, quebrada para caber em 100 colunas."""
    cells = [f'D("{value}")' for value in row]
    chunks = (cells[at : at + 6] for at in range(0, len(cells), 6))
    body = "\n".join("        " + ", ".join(chunk) + "," for chunk in chunks)
    return f'    "{name}": (\n{body}\n    ),'


def calibrate(pool, job_fn, table: str, levels, args, limits) -> None:
    """Ajusta o fator de cada linha de ``balance.<table>`` para se aproximar de 50%.

    Cada rodada usa sorteios novos; o resultado e a media geometrica dos fatores da metade
    final, o que filtra o ruido. Com ``--gravar``, escreve as colunas medidas em balance.py a cada
    rodada: pode ser interrompido por ``timeout`` sem perder o que ja fez.
    """
    values = getattr(balance, table)
    anchors = balance.PVP_LEVELS if table == "PVP_CLASS_DAMAGE" else balance.PVP_PATH_LEVELS
    levels = [level for level in anchors if level in levels]
    names = tuple(values)
    factors = {name: [float(item) for item in values[name]] for name in names}
    history = []
    for step in range(args.calibrar):
        fixed = {n: tuple(Decimal(f"{v:.2f}") for v in row) for n, row in factors.items()}
        jobs = [
            (a, b, n, args.lutas, fixed, args.motor, f"{args.semente}{step}")
            for a, b in combinations(names, 2) for n in levels
        ]
        wins = defaultdict(list)
        for rows in pool.map(job_fn, jobs):
            for left, right, level, score, *_ in rows:
                wins[left, level].append(score)
                wins[right, level].append(1 - score)
        shown = []
        for level in levels:
            at = anchors.index(level)
            rates = {name: sum(wins[name, level]) / len(wins[name, level]) for name in names}
            low, high = min(rates.values()), max(rates.values())
            shown.append(f"Nv.{level} {100 * low:.0f}-{100 * high:.0f}")
            for name, rate in rates.items():
                pull = exp((0.5 - rate) * 0.4 / (1 + step / 4))
                factors[name][at] = min(limits[1], max(limits[0], factors[name][at] * pull))
        history.append({name: list(row) for name, row in factors.items()})
        print(f"rodada {step}: " + " | ".join(shown), flush=True)
        tail = history[len(history) // 2 :]
        rows = {}
        for name in names:
            row = list(values[name])
            for level in levels:
                at = anchors.index(level)
                mean = exp(sum(log(item[name][at]) for item in tail) / len(tail))
                row[at] = Decimal(f"{mean:.2f}")
            rows[name] = row
        lines = [table_row(name, rows[name]) for name in names]
        if step == args.calibrar - 1:
            print("\n".join(lines))
        if args.gravar:
            path = Path(balance.__file__)
            text = path.read_text(encoding="utf-8")
            start = text.index(f"{table}: dict")
            end = text.index("\n}", start)
            head = text[start:].split("\n", 1)[0]
            text = text[:start] + head + "\n" + "\n".join(lines) + text[end:]
            path.write_text(text, encoding="utf-8", newline="\n")
            print(f"rodada {step} gravada", flush=True)


def add_build_options(parser) -> None:
    parser.add_argument("--calibrar", type=int, default=0, help="rodadas de ajuste")
    parser.add_argument("--gravar", action="store_true", help="grava o ajuste em balance.py")
    parser.add_argument("--motor", choices=("arena", "guilda"), default="arena")
    parser.add_argument("--semente", default="a", help="outros sorteios, para validar")
    parser.add_argument("--processos", type=int, default=5)
    parser.add_argument(
        "--style", type=int, default=0, help="preferencia de Talentos 0/1/2; -1 mistura as tres"
    )
    parser.add_argument("--raridade", default=None, help="vazio: personagem tipico")
    parser.add_argument("--grau", type=int, default=0)
    parser.add_argument("--sorteios", type=int, default=0,
                        help="cada luta sorteia as pecas entre estes tantos conjuntos")


def report(rows, levels, names) -> None:
    for level in levels:
        score, rounds, fast, acts = defaultdict(lambda: defaultdict(list)), [], [], []
        draws = 0
        for left, right, at, points, length, faster, used in rows:
            if at == level:
                score[left][right].append(points)
                score[right][left].append(1 - points)
                rounds.append(length)
                draws += points == 0.5
                acts += [action for _, action in used]
                if faster is not None:
                    fast.append(faster)
        ordered = sorted(rounds)
        print(f"\nNv.{level}: lutas {len(rounds)}; rodadas media {sum(rounds) / len(rounds):.1f}, "
              f"p90 {ordered[int(0.9 * len(ordered))]}, max {ordered[-1]}; "
              f"empate {100 * draws / len(rounds):.1f}%; "
              f"mais rapido vence {100 * sum(fast) / max(1, len(fast)):.0f}% (n={len(fast)}); "
              f"Defender {100 * acts.count('defend') / len(acts):.0f}%, "
              f"Atacar {100 * acts.count('attack') / len(acts):.0f}%")
        extremes = []
        for a in names:
            values = {b: 100 * sum(v) / len(v) for b, v in score[a].items()}
            mean = sum(values.values()) / len(values)
            print(f"  {a:12} media {mean:3.0f} | " + " ".join(
                f"{b[:5]} {values[b]:3.0f}" for b in names if b in values))
            extremes += [f"{a}>{b} {values[b]:.0f}" for b in values if values[b] > 75]
        print("  extremos >75: " + (", ".join(extremes) or "nenhum"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--niveis", default="1,10,20,30,45,60")
    add_build_options(parser)
    args = parser.parse_args()
    levels = [int(value) for value in args.niveis.split(",")]
    build = {"raridade": args.raridade, "grau": args.grau, "style": args.style,
             "sorteios": args.sorteios}
    with ProcessPoolExecutor(args.processos) as pool:
        arts = dict(pool.map(pick_arts, [(cls, n) for cls in CLASSES for n in levels]))
    ARTS.update(arts)
    with ProcessPoolExecutor(
        args.processos, initializer=share_arts, initargs=(arts, build)
    ) as pool:
        if args.calibrar:
            calibrate(pool, job, "PVP_CLASS_DAMAGE", levels, args, (0.5, 2.0))
            return
        jobs = [
            (a, b, n, args.lutas, {}, args.motor, args.semente)
            for a, b in combinations(CLASSES, 2) for n in levels
        ]
        rows = [row for chunk in pool.map(job, jobs) for row in chunk]
    report(rows, levels, CLASSES)


if __name__ == "__main__":
    main()
