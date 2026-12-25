"""Mede a razão (AGI do monstro ÷ AGI do jogador típico) por nível.

É a base de ``balance.AGILITY_TYPICAL``: se os equipamentos ou os monstros mudarem de AGI, rode e
corrija a tabela. Também mostra o fator médio do dano recebido, que deve ficar perto de 1.

    PYTHONPATH=src python scripts/sim_agilidade.py --lutas 25
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))

from sim_jogador_real import PATH_CLASS, loadout, start  # noqa: E402

from asterion.domain.balance import agility_damage  # noqa: E402

LEVELS = (1, 3, 5, 8, 10, 15, 20, 30, 40, 50, 60)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lutas", type=int, default=25)
    parser.add_argument("--semente", default="agi")
    args = parser.parse_args()
    print("Nv. | razao media | menor e maior Caminho | fator medio do dano recebido")
    for level in LEVELS:
        ratios, factors = {}, []
        for path in PATH_CLASS:
            equipment, found = loadout(path, level), []
            for index in range(args.lutas):
                combat, _ = start(path, level, equipment, (), f"{args.semente}{index}{path}")
                own = combat.fighters["player"].stat("agility")
                foe = combat.fighters["enemy"].stat("agility")
                found.append(float(foe / own))
                factors.append(float(agility_damage(level, own, foe)))
            ratios[path] = mean(found)
        print(
            f"{level:3} | {mean(ratios.values()):.3f} | {min(ratios.values()):.2f} a "
            f"{max(ratios.values()):.2f} | {mean(factors):.3f}",
            flush=True,
        )


if __name__ == "__main__":
    main()
