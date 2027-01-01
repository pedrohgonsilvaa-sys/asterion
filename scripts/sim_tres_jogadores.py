"""Derrota no Desbravar solo de três jogadores: fraco, médio e bem equipado. Somente leitura.

Uso: python scripts/sim_tres_jogadores.py LUTAS [--niveis 1,3,12] [--processos 8]

LUTAS é por Caminho (são 12), por nível, jogador e estilo.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

from sim_desbravar import play, potions_for
from sim_jogador_real import gear, pick_arts, start, talents

from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.paths import PATH_CLASS


def fraco(level):
    """Comum +0, sem joias, peças 3 níveis atrás."""
    return "Comum", 0, min(3, level - 1), 0


def medio(level):
    """Comum +1 até o Nv.10, Raro +1 depois; 2 níveis atrás; 1 joia a partir do Nv.5."""
    rarity = "Comum" if level < 11 else "Raro"
    return rarity, min(1, level // 5), min(2, level - 1), 1 if level >= 5 else 0


def forte(level):
    """Peças do próprio nível: Comum +1 até o Nv.7, Raro +1 até o 10, Raro +3 depois; 2 joias."""
    if level < 8:
        return "Comum", 1 if level >= 5 else 0, 0, 2 if level >= 5 else 0
    return "Raro", 3 if level >= 11 else 1, 0, 2


PLAYERS = {"fraco": fraco, "medio": medio, "forte": forte}
# "basico" só ataca; "normal" usa Arte de dano quando pronta e Poção.
STYLES = {"basico": "só ataca", "normal": "Arte e Poção"}


def job(args):
    path, level, player, runs = args
    rarity, grade, lag, jewels = PLAYERS[player](level)
    items = gear(PATH_CLASS[path], level - lag, rarity, grade, jewels)
    equipment = EquipmentConfigurationSnapshot(
        1, items, path if level >= 10 else None, talents(PATH_CLASS[path], level, 0)
    )
    arts = pick_arts(path, level, equipment, "normal")
    out = []
    for style in STYLES:
        for index in range(runs):
            combat, creature = start(path, level, equipment, arts, f"tres:{path}:{level}:{index}")
            end, _ = play(combat, style, potions_for(creature.category))
            out.append((level, player, style, end.result != "victory"))
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--niveis", default="1,2,3,5,8,10,11,12,13,14,16,20,30,40,60")
    parser.add_argument("--processos", type=int, default=8)
    args = parser.parse_args()
    levels = [int(value) for value in args.niveis.split(",")]
    jobs = [
        (path, level, player, args.lutas)
        for level in levels for player in PLAYERS for path in PATH_CLASS
    ]
    found = defaultdict(list)
    with ProcessPoolExecutor(args.processos) as pool:
        for rows in pool.map(job, jobs):
            for level, player, style, lost in rows:
                found[level, player, style].append(lost)
    columns = [(player, style) for player in PLAYERS for style in STYLES]
    print("% de derrota. Colunas: " + " | ".join(f"{p}, {STYLES[s]}" for p, s in columns))
    for level in levels:
        cells = [100 * sum(found[level, p, s]) / len(found[level, p, s]) for p, s in columns]
        print(f"Nv.{level:02}  " + "  ".join(f"{value:5.1f}" for value in cells))


if __name__ == "__main__":
    main()
