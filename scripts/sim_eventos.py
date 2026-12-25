"""Flagelos e Ruptura do Veu com grupos de niveis misturados. Usa um banco de TESTE descartavel.

O dano, a vida e a cura de cada nivel vem do motor real (``tests/flagelo_balance.py``), com o
Sentinela tipico; cada grupo sorteia os niveis dentro da faixa pedida.

Uso: ASTERION_TEST_DATABASE_URL=... PYTHONPATH=src;. python scripts/sim_eventos.py PERFIS.pickle
     [--grupos 6] [--jogadores 3,5,8,15,20,30]
Sem o arquivo de perfis, ele e criado (precisa do banco, que perde os dados); depois nao.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import pickle
import random
from pathlib import Path
from statistics import mean
from types import SimpleNamespace

from asterion.domain import flagelos as fl
from asterion.domain import world_event_veu as ev
from tests import flagelo_balance as fb
from tests import veu_balance as vb

LEVELS = (10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60)


async def measure(path: Path) -> dict:
    """Grava o arquivo a cada chefe: pode parar e continuar."""
    from sqlalchemy import text
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    from asterion.infrastructure.db.models import Base

    url = os.environ["ASTERION_TEST_DATABASE_URL"]
    if "test" not in url.rsplit("/", 1)[-1]:
        raise SystemExit("O banco precisa ser de teste.")
    engine = create_async_engine(url)
    found = pickle.loads(path.read_bytes()) if path.exists() else {}
    keys = [(region.flagelo.flagelo_id, region.flagelo) for region in fl.REGIONS]
    keys.append(("veu", vb.profile_region().flagelo))
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    for name, boss in keys:
        if (name, LEVELS[-1]) in found:
            continue
        async with engine.begin() as connection:
            await connection.execute(text("TRUNCATE accounts CASCADE"))
        sessions = async_sessionmaker(engine, expire_on_commit=False)
        for level in LEVELS:
            region = SimpleNamespace(reference_level=level, flagelo=boss)
            found[name, level] = await fb.measure_profile(sessions, region)
        path.write_bytes(pickle.dumps(found))
        print("perfis:", name, flush=True)
    await engine.dispose()
    return found


def groups(profiles, name, low, high, size, count):
    dice = random.Random(f"{name}:{size}:{low}:{high}")
    levels = [n for n in LEVELS if low <= n <= high]
    for _ in range(count):
        yield tuple(profiles[name, dice.choice(levels)] for _ in range(size))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("perfis", type=Path)
    parser.add_argument("--grupos", type=int, default=6)
    parser.add_argument("--jogadores", default="3,5,8,15,20,30")
    args = parser.parse_args()
    profiles = pickle.loads(args.perfis.read_bytes()) if args.perfis.exists() else {}
    if ("veu", LEVELS[-1]) not in profiles:
        profiles = asyncio.run(measure(args.perfis))
    sizes = [int(value) for value in args.jogadores.split(",")]
    minutes = fl.TURN_SECONDS / 60
    print("Flagelo | jogadores | min no nivel certo (mortes por jogador) | min com niveis de "
          "referencia -10 a +20")
    for region in fl.REGIONS:
        name, level = region.flagelo.flagelo_id, region.reference_level
        cells = []
        for size in sizes:
            same = fb.simulate(region, profiles[name, level], size)
            mixed = [
                fb.simulate(region, group[0], size, group=group)
                for group in groups(profiles, name, max(10, level - 10), level + 20, size,
                                    args.grupos)
            ]
            cells.append(f"{size}j {same.rounds * minutes:.0f} ({same.deaths / size:.1f}) / "
                         f"{mean(r.rounds for r in mixed) * minutes:.0f}")
        print(f"{name:10} Nv.{level} | " + " | ".join(cells), flush=True)
    print("Ruptura: minutos do evento inteiro (limite de 60), por faixa de nivel")
    for low, high in ((30, 30), (10, 60), (10, 30), (30, 60)):
        cells = []
        for size in sizes:
            totals = [
                sum(
                    vb.simulate(nucleus.key, group[0], size, size, group).rounds
                    for nucleus in ev.NUCLEI
                )
                for group in groups(profiles, "veu", low, high, size, args.grupos)
            ]
            cells.append(f"{size}j {mean(totals) * vb.ROUND_SECONDS / 60:.0f}")
        print(f"  Nv.{low} a {high}: " + " | ".join(cells), flush=True)


if __name__ == "__main__":
    main()
