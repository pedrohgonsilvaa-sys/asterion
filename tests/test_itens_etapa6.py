"""Etapa 6 dos itens: o Chefe cresce com o equipamento do grupo."""

from dataclasses import replace
from decimal import Decimal

from asterion.domain import gear_threat
from asterion.domain.consumables import CONSUMABLE_CATALOG, ConsumableFamily
from asterion.domain.equipment_stats import (
    EquipmentConfigurationSnapshot,
    InstalledComponent,
)
from asterion.domain.rounding import game_ceil
from tests.test_itens_etapa4 import _fighting
from tests.test_itens_etapa5 import _piece

D = Decimal
HEAL = next(
    i.id for i in CONSUMABLE_CATALOG.values() if i.family is ConsumableFamily.HEALING
)
MIXTURE = next(i.id for i in CONSUMABLE_CATALOG.values() if i.id.startswith("consumable.dew."))


def _gear(*items):
    return EquipmentConfigurationSnapshot(1, items)


def _enemies(combat):
    return [f for f in combat.fighters.values() if not f.character_class]


def test_without_extras_only_the_base_toughness_applies():
    plain = _gear(replace(_piece("veu", 0), passive=None))
    assert gear_threat.member_threat(plain, {HEAL: 3}) == 0
    combat = _fighting()
    before = [f.stats for f in _enemies(combat)]
    gear_threat.raise_enemies(combat, "covil", [(plain, {HEAL: 3})])
    for enemy, old in zip(_enemies(combat), before, strict=True):
        hp, attack = gear_threat.base_toughness(enemy.level)
        assert enemy.stats.hp == game_ceil(old.hp * hp)
        assert enemy.stats.attack == old.attack * attack


def test_each_source_adds_threat():
    piece = replace(_piece("veu", 0), passive=None, rarity="Lendário")
    rune = InstalledComponent("familia", "ATQ", "Mítica", 3, "1", True)
    base = gear_threat.member_threat(_gear(piece), {HEAL: 3})
    for gear, belt in (
        (_gear(replace(piece, passive="sede")), {HEAL: 3}),
        (_gear(replace(piece, rune=rune)), {HEAL: 3}),
        (_gear(piece), {HEAL: 4}),
        (_gear(piece), {HEAL: 2, MIXTURE: 1}),
    ):
        assert gear_threat.member_threat(gear, belt) > base


def test_geared_group_raises_enemy_hp_and_attack_only():
    geared = _gear(replace(_piece("veu", 0), passive="sede", rarity="Mítico"))
    combat = _fighting()
    enemies = _enemies(combat)
    for enemy in enemies:  # a luta de teste zera o ATQ do inimigo
        enemy.stats = replace(enemy.stats, attack=D(100))
    players = [f.stats for f in combat.fighters.values() if f.character_class]
    before = [(f.stats.hp, f.stats.attack, f.stats.defense) for f in enemies]
    gear_threat.raise_enemies(combat, "juramento", [(geared, {HEAL: 10})])
    assert enemies and players
    for fighter, (hp, attack, defense) in zip(enemies, before, strict=True):
        assert fighter.stats.hp > hp and fighter.hp == fighter.stats.hp
        assert fighter.stats.hp % 1 == 0
        assert fighter.stats.attack > attack and fighter.stats.defense == defense
    assert [f.stats for f in combat.fighters.values() if f.character_class] == players
