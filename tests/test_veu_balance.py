"""A Ruptura do Véu: suíte de medição (meta soulslike). Mede com o motor real; não decide ajuste.

``ASTERION_BALANCE_REPORT=<arquivo>`` grava o relatório em Markdown.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from asterion.domain import world_event_veu as ev
from tests import veu_balance as vb


@pytest.fixture
async def report(database):
    profile = await vb.measure_profile(database[1])
    return vb.build(profile)


async def test_every_nucleus_is_measured_and_deterministic(report):
    for definition in ev.NUCLEI:
        for n in vb.PARTICIPANT_COUNTS:
            for label, _ in vb.SHARES:
                assert (definition.key, n, label) in report.results
    again = vb.build(report.profile)
    text = vb.render(report)
    assert text == vb.render(again)
    for needle in ("TTK por Núcleo", "Mortes por jogador", "Preparada do Chefe", "Conferência"):
        assert needle in text
    path = os.environ.get("ASTERION_BALANCE_REPORT")
    if path:
        Path(path).write_text(text, encoding="utf-8")


async def test_profile_comes_from_the_real_engine(report):
    profile = report.profile
    assert profile.level == 30
    assert profile.damage > 0 and profile.max_hp > 0 and profile.defense > 0
    assert report.prepared_plain > report.prepared_defended > 0
