"""O Chefe cresce com o equipamento do grupo (balanceamento geral, decisão do autor, 2026-12-29).

Vale em Covil, Juramento, Expedição e Masmorra. Cada passiva, Runa, Encantamento, espaço extra de
cinto e mistura sobe um pouco o HP e o ATQ dos inimigos, menos do que dá ao jogador. Quem não tem
nada disso enfrenta só o reforço fixo de ``BASE_HP`` e ``BASE_ATTACK``. Os
pesos seguem o quanto cada fonte pesou em
``scripts/sim_chefes.py``.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import replace
from decimal import Decimal

from asterion.domain.balance import by_level
from asterion.domain.consumables import CONSUMABLE_CATALOG, ConsumableFamily
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.rounding import game_ceil

D = Decimal

PASSIVE_WEIGHT = {"Épico": D("0.5"), "Lendário": D(1), "Mítico": D("1.5")}
PART_WEIGHT = {
    "Comum": D("0.2"), "Raro": D("0.4"), "Rara": D("0.4"), "Épico": D("0.6"), "Épica": D("0.6"),
    "Lendário": D("0.8"), "Lendária": D("0.8"), "Mítico": D(1), "Mítica": D(1),
}
# Quanto é "cheio" de cada fonte: 7 peças com passiva Lendária, Runa e Encantamento Míticos em
# todas, os 7 espaços extras e as 10 posições com mistura.
FULL_PASSIVES, FULL_PARTS, FULL_EXTRA_SLOTS, FULL_MIXTURES = D(7), D(14), D(7), D(10)
BASE_SLOTS = 3
# HP e ATQ de todo inimigo deste conteúdo, com ou sem equipamento (Pedro, 2027-01-01): as Artes e as
# raridades ficaram mais fortes, e sem isto o jogador simples vencia quase todo Chefe. O conteúdo do
# começo fica como estava. Entre dois níveis varia aos poucos.
BASE_LEVELS = (10, 20, 30)
BASE_HP = (D(1), D("1.06"), D("1.10"))
BASE_ATTACK = (D(1), D("1.03"), D("1.06"))


def base_toughness(level: int) -> tuple[Decimal, Decimal]:
    """(HP, ATQ) fixos do inimigo deste nível, antes do equipamento do grupo."""
    return by_level(BASE_HP, BASE_LEVELS, level), by_level(BASE_ATTACK, BASE_LEVELS, level)

# Peso de cada fonte cheia.
PASSIVES, EXTRA_SLOTS, PARTS, MIXTURES = D(1), D("0.7"), D("0.5"), D("0.4")

# HP e ATQ a mais dos inimigos por ponto de ameaça, por número de jogadores (1, 2, 3...).
# Calibrado com ``scripts/sim_chefes.py`` para as metas de 2026-12-29 (docs/DECISIONS.md).
CONTENT_SCALE: dict[str, tuple[Decimal, ...]] = {
    "covil": (D("0.17"), D("0.17"), D("0.17"), D("0.14")),
    "juramento": (D("0.20"), D("0.20"), D("0.23"), D("0.23")),
    "expedicao": (D("0.23"), D("0.21"), D("0.19"), D("0.17"), D("0.14"), D("0.11")),
    "masmorra": (D("0.23"), D("0.23"), D("0.23"), D("0.23")),
}

# Grupo no conteúdo do fim do jogo (decisão do autor, 2026-12-30): o golpe sem aviso dói mais e o
# avisado menos: o iniciante que Defende deixa de vencer quase sempre, sem piorar o que não Defende.
# ``(conteúdo, jogadores): (nível mínimo do inimigo, sem aviso, avisado)``. O Covil de 3 e de 4
# ficou como estava: não há fator que cumpra as duas coisas.
GROUP_BLOWS: dict[tuple[str, int], tuple[int, Decimal, Decimal]] = {
    ("covil", 2): (60, D("1.10"), D("0.60")),  # só o Covil do Regente (Ato 6)
    **{("juramento", size): (51, D("1.25"), D("0.60")) for size in (2, 3, 4)},
}


def shift_blows(combat, content: str, size: int) -> None:
    """Passa parte do dano do golpe avisado para o golpe comum. Chamar ao criar a luta."""
    rule = GROUP_BLOWS.get((content, size))
    if rule is None:
        return
    level, common, warned = rule
    if max(f.level for f in combat.fighters.values() if not f.character_class) < level:
        return
    for key, action in list(combat.enemy_actions.items()):
        factor = warned if action.prepared else common
        combat.enemy_actions[key] = replace(action, coefficient=action.coefficient * factor)


def member_threat(
    equipment: EquipmentConfigurationSnapshot, belt: Mapping[str, int]
) -> Decimal:
    """Ameaça de um jogador; ``belt`` é ``{id do frasco: quantidade}`` no começo da luta."""
    passives = sum(
        (PASSIVE_WEIGHT.get(item.rarity, D(0)) for item in equipment.items if item.passive),
        D(0),
    )
    parts = D(0)
    for item in equipment.items:
        installed = [item.rune, item.enchantment, *(rune for _, rune in item.runes)]
        # Na arma de duas mãos ``rune`` e ``runes`` podem repetir a mesma Runa.
        for part in {id(part): part for part in installed if part is not None}.values():
            parts += PART_WEIGHT.get(part.rarity, D(0))
    flasks = sum(belt.values())
    mixtures = sum(
        count
        for item_id, count in belt.items()
        if CONSUMABLE_CATALOG[item_id].family is not ConsumableFamily.HEALING
    )
    return (
        PASSIVES * min(D(1), passives / FULL_PASSIVES)
        + PARTS * min(D(1), parts / FULL_PARTS)
        + EXTRA_SLOTS * min(D(1), D(max(0, flasks - BASE_SLOTS)) / FULL_EXTRA_SLOTS)
        + MIXTURES * min(D(1), D(mixtures) / FULL_MIXTURES)
    )


def raise_enemies(
    combat,
    content: str,
    members: Iterable[tuple[EquipmentConfigurationSnapshot, Mapping[str, int]]],
) -> None:
    """Sobe HP e ATQ de quem não é jogador, pela ameaça média do grupo. Chamar ao criar a luta.

    Também aplica ``shift_blows``, que não depende do equipamento.

    ``members`` é ``(equipamento, cinto)`` de cada jogador.
    """
    members = tuple(members)
    shift_blows(combat, content, len(members))
    threat = sum((member_threat(gear, belt) for gear, belt in members), D(0)) / len(members)
    scale = CONTENT_SCALE[content]
    extra = scale[min(len(members), len(scale)) - 1] * threat
    for fighter in combat.fighters.values():
        if fighter.character_class:  # jogadores têm Classe
            continue
        hp, attack = base_toughness(fighter.level)
        if hp == attack == 1 and not threat:
            continue
        full = fighter.hp >= fighter.stats.hp
        fighter.stats = replace(
            fighter.stats,
            hp=game_ceil(fighter.stats.hp * hp * (1 + extra)),
            attack=fighter.stats.attack * attack * (1 + extra),
        )
        if full:
            fighter.hp = fighter.stats.hp
