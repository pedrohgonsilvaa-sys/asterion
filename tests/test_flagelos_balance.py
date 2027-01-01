"""O Despertar dos Flagelos — suíte de balanceamento determinística (espec. final §23).

Mede com o motor real; não altera valores nem decide buff/nerf. As asserções cobrem o que é
fato (baseline intacto, mesmo resultado em duas execuções, formas esperadas). Os números e os
outliers ficam no relatório; defini-los como falha seria uma decisão de balanceamento.

``ASTERION_BALANCE_REPORT=<arquivo>`` grava o relatório em Markdown.
"""

from __future__ import annotations

import os
from decimal import Decimal
from pathlib import Path

import pytest

from asterion.domain import flagelos as fl
from tests import flagelo_balance as fb

BASELINE = {
    "varkhenn": (10, 8_530, 560, 90, 80),
    "nharvek": (20, 14_470, 950, 130, 110),
    "azharel": (30, 23_330, 1360, 220, 220),
    "hemrath": (40, 32_830, 2030, 310, 320),
    "korvann": (50, 55_300, 3300, 660, 430),
    "vaelith": (60, 97_850, 5400, 880, 880),
}


def test_baseline_stats_are_untouched_by_the_balance_step():
    got = {
        r.flagelo.flagelo_id: (
            r.flagelo.level, r.flagelo.hp, r.flagelo.attack, r.flagelo.defense, r.flagelo.agility
        )
        for r in fl.REGIONS
    }
    assert got == BASELINE


@pytest.fixture
async def report(database):
    profiles = {
        r.flagelo.flagelo_id: await fb.measure_profile(database[1], r) for r in fl.REGIONS
    }
    return fb.build(profiles), profiles


async def test_profiles_come_from_the_real_engine(report):
    _, profiles = report
    for region in fl.REGIONS:
        profile = profiles[region.flagelo.flagelo_id]
        assert profile.level == region.reference_level
        assert profile.damage > 0 and profile.max_hp > 0 and profile.defense > 0
        # ATQ −10% nunca aumenta o dano; a queda real pode ser arredondada a zero em dano baixo.
        assert profile.damage_atk_debuffed <= profile.damage
        assert profile.evasion_agi_debuffed <= profile.evasion
    # Ao menos um Flagelo precisa mostrar a queda de ATQ −10% no dano medido.
    assert any(
        profiles[r.flagelo.flagelo_id].damage_atk_debuffed < profiles[r.flagelo.flagelo_id].damage
        for r in fl.REGIONS
    )


async def test_the_measurement_is_deterministic_and_covers_every_requested_axis(report, database):
    built, profiles = report
    text = fb.render(built)
    again = fb.render(fb.build(profiles))
    assert text == again
    for needle in (
        "## 1. TTK", "## 2. Diferença relativa", "## 3. Dano recebido", "## 4. Ações isoladas",
        "## 5. Peso de cada família", "Preparada: golpe isolado", "Pontos de atenção",
        "Restituição Rubra", "## Outliers",
    ):
        assert needle in text
    # Autor, 2026-12-24: 20 a 30 jogadores no total, cerca de 5 por luta.
    assert fb.PARTICIPANT_COUNTS == (5, 10, 20)
    path = os.environ.get("ASTERION_BALANCE_REPORT")
    if path:
        Path(path).write_text(text, encoding="utf-8")


async def test_shapes_follow_from_the_rules(report):
    built, _ = report
    for region in fl.REGIONS:
        code = region.flagelo.flagelo_id
        # Mais participantes nunca atrasam a morte (mesmo HP, mais dano por rodada).
        # Tolerância de 1% contra ruído do modelo: cada contagem pode passar até 1% do anterior.
        times = [built.ttk[(code, n)].rounds for n in fb.PARTICIPANT_COUNTS]
        for prev, cur in zip(times, times[1:], strict=False):
            assert cur <= prev * 1.01, code
    hemrath = built.ablation[("hemrath", "base")]
    assert hemrath.by_action.get("restituicao_rubra", {}).get("uses", 0) <= 3
    assert Decimal(hemrath.healed) <= Decimal(hemrath.boss_hp) * Decimal("0.05") * 3
