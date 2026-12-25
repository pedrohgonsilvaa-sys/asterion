"""Mede lutas de jogadores em time (e o PvPvE) no motor real. Somente leitura, sem banco.

Cada luta sorteia dois times com os 12 Caminhos. A tabela mostra, por Caminho, a % de vitoria dos
times em que ele estava e o quanto ele puxa a margem de vida do time (0 = neutro), separando o
efeito dos companheiros. ``--motor guilda`` e a Batalha de Guildas (2x2, 3x3 e o Campeao 1x1);
``--motor arena`` e a Arena e o PvPvE. ``--vida 40`` sorteia a vida inicial de cada um entre 40%
e 100%, como no PvPvE, que usa a vida atual.

Uso: python scripts/sim_times.py LUTAS --tamanho 3 --nivel 30 [--motor guilda] [--vida 40]
     [--semente b] [--saida arquivo.json] ; python scripts/sim_times.py 0 --juntar arq1 arq2 ...
"""

from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from dataclasses import replace
from pathlib import Path
from statistics import mean, pstdev
from uuid import NAMESPACE_URL, uuid5

from sim_desbravar import act, allowed_actions, road
from sim_jogador_real import loadout, pick_arts
from sim_pvp import MAX_ROUNDS, POLICY_RNG_OFFSET, resolve, set_build, spec, standing_view

from asterion.domain import simultaneous_round
from asterion.domain.paths import PATH_CLASS

TESTED = 4  # quantas das melhores acoes cada um confere contra o palpite da mesa


def health(state, key: str) -> float:
    fighter = state.fighters[key]
    if fighter.hp <= 0:
        return -0.3  # derrubar alguem vale mais que a vida tirada
    pending = sum(
        float(dot.snapshot_attack) * 0.1 * dot.stacks * max(0, dot.remaining)
        for dot in state.dot_states.get(fighter.id, ())
    )
    shield = 0.8 * float(sum(layer.value for layer in fighter.barrier_layers))
    return max(0.0, (float(fighter.hp) + shield - pending) / float(fighter.stats.hp))


def worth(state, mine, foes) -> float:
    return sum(health(state, key) for key in mine) - sum(health(state, key) for key in foes)


def sides(state, key: str):
    side = state.fighters[key].side
    mine = [k for k, f in state.fighters.items() if f.side == side]
    return mine, [k for k in state.fighters if k not in mine]


def options(state, key: str, engine: str):
    """Acoes possiveis de ``key``, da melhor para a pior, olhando so a propria acao."""
    view = standing_view(state, key, engine)
    mine, foes = sides(state, key)

    def hurt(group):
        alive = [k for k in group if state.fighters[k].hp > 0]
        return sorted(alive, key=lambda k: state.fighters[k].hp / state.fighters[k].stats.hp)

    targets = dict.fromkeys((*hurt(foes)[:2], key, *hurt(k for k in mine if k != key)[:1]))
    found = []
    for action in allowed_actions(view, key):
        for target in targets:
            after = act(view, action, target_id=target, actor_key=key)
            if after is not view:
                found.append(((action, target), worth(after, mine, foes)))
    return sorted(found, key=lambda item: -item[1])


def choose(state, engine: str) -> dict:
    alive = [key for key, fighter in state.fighters.items() if fighter.hp > 0]
    ranked = {key: found for key in alive if (found := options(state, key, engine))}
    guess = {key: found[0][0] for key, found in ranked.items()}
    table = replace(state)
    table.rng_cursor += POLICY_RNG_OFFSET
    picked = {}
    for key, found in ranked.items():
        mine, foes = sides(state, key)
        tested = found[:TESTED] + [item for item in found[TESTED:] if item[0][0] == "defend"][:1]
        picked[key] = max(
            tested,
            key=lambda item, k=key, a=mine, b=foes: (
                worth(resolve(table, {**guess, k: item[0]}, engine), a, b), item[1]
            ),
        )[0]
    return picked


def fight(left, right, level: int, builds, engine: str, life: int, seed: str):
    """(pontos do time da esquerda, margem media de vida, rodadas)."""
    dice = random.Random(seed)
    teams = []
    for tag, team in (("a", left), ("b", right)):
        members = []
        for seat, path in enumerate(team):
            item = spec(PATH_CLASS[path], level, f"{tag}{seat}", path, builds[path])
            share = dice.uniform(life / 100, 1) if life < 100 else 1
            members.append(replace(item, hp=max(1, round(float(item.hp) * share))))
        teams.append(tuple(members))
    combat = road.create_player_versus_player_combat(
        uuid5(NAMESPACE_URL, f"times:{seed}"), *teams, full_hp=life >= 100
    )
    if engine == "guilda":
        combat = simultaneous_round.open_first_round(combat)
    rounds = 0
    while not combat.result and rounds < MAX_ROUNDS:
        rounds += 1
        combat = resolve(combat, choose(combat, engine), engine)
    left_hp, right_hp = (
        [max(0.0, float(f.hp / f.stats.hp)) for f in combat.fighters.values() if f.side == side]
        for side in ("player", "enemy")
    )
    up = (any(left_hp), any(right_hp))
    points = 0.5 if up[0] == up[1] else float(up[0])
    return points, mean(left_hp) - mean(right_hp), rounds


def pulls(rows) -> dict[str, float]:
    """Efeito de cada Caminho na margem do time: minimos quadrados por passos simples."""
    effect = dict.fromkeys(PATH_CLASS, 0.0)
    for _ in range(400):
        push = defaultdict(list)
        for left, right, _, margin, _ in rows:
            guess = mean(effect[p] for p in left) - mean(effect[p] for p in right)
            for path in left:
                push[path].append(margin - guess)
            for path in right:
                push[path].append(guess - margin)
        for path, values in push.items():
            effect[path] += 0.5 * mean(values)
        center = mean(effect.values())
        effect = {path: value - center for path, value in effect.items()}
    return effect


def report(rows, title: str) -> None:
    wins = defaultdict(list)
    for left, right, points, _, _ in rows:
        for path in left:
            wins[path].append(points)
        for path in right:
            wins[path].append(1 - points)
    effect = pulls(rows)
    rates = {path: 100 * mean(values) for path, values in wins.items()}
    print(f"{title}: lutas {len(rows)}; rodadas {mean(r[4] for r in rows):.1f}; empate "
          f"{100 * mean(r[2] == 0.5 for r in rows):.0f}%; medias {min(rates.values()):.0f} a "
          f"{max(rates.values()):.0f}; desvio da margem {pstdev(r[3] for r in rows):.2f}")
    for path in sorted(rates, key=rates.get, reverse=True):
        print(f"  {path:12} {rates[path]:3.0f}%  puxa {effect[path]:+.2f}  n={len(wins[path])}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--tamanho", type=int, default=3)
    parser.add_argument("--nivel", type=int, default=30)
    parser.add_argument("--motor", choices=("arena", "guilda"), default="guilda")
    parser.add_argument("--vida", type=int, default=100)
    parser.add_argument("--semente", default="a")
    parser.add_argument("--saida", type=Path)
    parser.add_argument("--juntar", type=Path, nargs="*")
    args = parser.parse_args()
    if args.juntar:
        report([r for path in args.juntar for r in json.loads(path.read_text())], "junto")
        return
    set_build({})
    builds = {
        path: pick_arts(path, args.nivel, loadout(path, args.nivel), "bom") for path in PATH_CLASS
    }
    rows = []
    for index in range(args.lutas):
        seed = f"{args.semente}:{args.tamanho}:{args.nivel}:{index}"
        dice = random.Random(seed)
        # Sem repetir Caminho na mesa enquanto couber: 12 lugares, 6 no maximo.
        table = dice.sample(tuple(PATH_CLASS), 2 * args.tamanho)
        left, right = table[: args.tamanho], table[args.tamanho :]
        rows.append((left, right, *fight(
            left, right, args.nivel, builds, args.motor, args.vida, seed)))
    if args.saida:
        args.saida.write_text(json.dumps(rows))
    report(rows, f"{args.motor} {args.tamanho}x{args.tamanho} Nv.{args.nivel}")


if __name__ == "__main__":
    main()
