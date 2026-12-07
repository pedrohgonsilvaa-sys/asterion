"""Tabela de drop regional: pesos por tipo de peça (D10) e grupo assinatura (D9)."""

from collections import Counter

import pytest

from asterion.domain.regional_equipment import (
    DROP_PIECE_WEIGHTS,
    REGION_IDS,
    REGION_SIGNATURE_WEAPON_GROUP,
)
from asterion.domain.road import materialize_equipment
from asterion.domain.weapon_metadata import WEAPON_GROUP_TAGS, weapon_definition

SAMPLES = 4_000
PIECE_SHARE = {
    "Principal": 25, "Secundária": 5, "Cabeça": 10, "Torso": 10, "Mãos": 10, "Pés": 10,
    "Acessório": 15, "Artefato": 15,
}


def _draw(region_key, rarity="Comum", samples=SAMPLES):
    return [
        materialize_equipment(f"drop:{region_key}:{rarity}:{i}", rarity, 30, region_key=region_key)
        for i in range(samples)
    ]


def _piece(payload):
    return "Principal" if payload["slot"] in {"Principal", "2H"} else payload["slot"]


def test_piece_weights_sum_to_100_with_the_approved_split():
    weights = dict(DROP_PIECE_WEIGHTS)
    assert sum(weights.values()) == 100
    assert weights == {
        "Principal": 25, "Secundária": 5, "Cabeça": 10, "Torso": 10, "Mãos": 10,
        "Pés": 10, "Acessório": 15, "Artefato": 15,
    }
    assert set(REGION_SIGNATURE_WEAPON_GROUP) == set(REGION_IDS)
    assert set(REGION_SIGNATURE_WEAPON_GROUP.values()) <= set(WEAPON_GROUP_TAGS)


@pytest.mark.parametrize("region_key", sorted(REGION_IDS))
def test_regional_drop_distribution_by_seed(region_key):
    items = _draw(region_key)
    pieces = Counter(_piece(item) for item in items)
    for piece, expected in PIECE_SHARE.items():
        assert abs(pieces[piece] / SAMPLES * 100 - expected) < 2.5, (region_key, piece)
    weapons = [item for item in items if _piece(item) == "Principal"]
    groups = Counter(weapon_definition(item["weapon_type_id"]).weapon_group for item in weapons)
    total = sum(groups.values())
    signature = REGION_SIGNATURE_WEAPON_GROUP[region_key]
    assert abs(groups[signature] / total * 100 - 50) < 5, region_key
    for group in set(WEAPON_GROUP_TAGS) - {signature}:
        assert abs(groups[group] / total * 100 - 25) < 5, (region_key, group)
    # Escudo is the only Secundária drop and sits outside the three groups.
    shields = [item for item in items if item["slot"] == "Secundária"]
    assert shields
    assert all(weapon_definition(item["weapon_type_id"]).weapon_group is None for item in shields)


def test_mythic_drops_never_roll_torso_and_keep_the_other_proportions():
    items = _draw("tdo", "Mítico", 2_000)
    pieces = Counter(_piece(item) for item in items)
    assert pieces["Torso"] == 0
    assert abs(pieces["Principal"] / 2_000 * 100 - 25 / 90 * 100) < 3.5


def test_drop_is_deterministic_for_the_same_seed():
    first = materialize_equipment("same-seed", "Raro", 20, region_key="altos")
    second = materialize_equipment("same-seed", "Raro", 20, region_key="altos")
    assert first == second
