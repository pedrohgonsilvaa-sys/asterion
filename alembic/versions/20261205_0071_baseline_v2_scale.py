"""Baseline Numérica v2.0: converte personagens, itens e Coroas para a escala nova.

Escala Nv.1-60 v1.0.0 FINAL, seção 5 (fatia 1). Passos cobertos aqui:

- 3. HP: HP máximo recalculado na escala nova; ``HP atual = ceil(HP / máx. antigo
  × máx. novo)``, mínimo 1 para quem estava vivo.
- 4. XP no nível: ``ceil(XP × XPnovo(n) / XPantigo(n))``; o nível não muda.
- 5. Coroas: carteira ``ceil(÷10)``; Tesouraria da Guilda ``ceil(÷100)``; Obras em
  andamento (custo e progresso) ``ceil(÷100)``.
- 6. Itens: núcleo recalculado pelo nível do item; secundárias planas
  ``ceil(valor × escala nova / escala antiga)``. Percentuais, Runas, Encantamentos,
  Aprimoramento, Grau e Classe de Armadura não mudam.
- 7. Mercado: preço dos anúncios abertos ``ceil(÷10)``, mínimo 1.
- 9. Vigor: não muda.
- 12. Idempotente: a linha ``baseline-2.0`` em ``numeric_baselines`` impede a
  segunda conversão.

Fora desta migration (ver o relatório da fatia 1): passo 2 (encerrar combates
abertos, feito na janela de manutenção), passo 8 (PXP de Ofício, junto da fórmula
§2.11) e passo 10 (``fallen_xp``, fatia da penalidade de morte).

O downgrade não desfaz a conversão (dividir Coroas não é reversível) e mantém o
marcador, para que um novo upgrade não converta duas vezes.

Revision ID: 20261205_0071
Revises: 20261204_0070
Create Date: 2026-12-05 00:00:00
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from decimal import ROUND_CEILING, ROUND_DOWN, ROUND_HALF_UP, Decimal, localcontext
from types import SimpleNamespace
from typing import Any

import sqlalchemy as sa

from alembic import op

revision: str = "20261205_0071"
down_revision: str | None = "20261204_0070"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

D = Decimal
VERSION = "baseline-2.0"

# Cópias congeladas da escala FINAL (§2.5), para a migration não depender do código
# que pode mudar depois.
CORE60 = {
    "Principal": {"ATQ": 16},
    "Secundária": {"ATQ": 6, "DEF": 4},
    "2H": {"ATQ": 24},
    "Cabeça": {"HP": 32, "DEF": 4},
    "Torso": {"HP": 64, "DEF": 8},
    "Mãos": {"ATQ": 6, "DEF": 4},
    "Pés": {"HP": 32, "AGI": 6},
    "Acessório": {"HP": 32, "ATQ": 6, "AGI": 4},
    "Artefato": {"HP": 32, "ATQ": 6, "DEF": 4, "AGI": 4},
}
TEMPLATE_CORE60 = {"weapon.type.base.escudo": {"HP": 16, "DEF": 6}}
# Secundárias planas: (escala nova, escala antiga), §5.6.
FLAT_SECONDARY_RATIO = {
    "HP": (D("5.5"), D("8.5")),
    "ATQ": (D("0.86"), D("1.35")),
    "DEF": (D("1.5"), D("2.30")),
    "AGI": (D("2.25"), D("3.00")),
}
# Nome persistido do slot -> chave da tabela de núcleo.
SLOT_ALIASES = {
    "Principal": "Principal",
    "Arma Principal": "Principal",
    "main_hand": "Principal",
    "Secundária": "Secundária",
    "Arma Secundária": "Secundária",
    "off_hand": "Secundária",
    "2H": "2H",
    "Cabeça": "Cabeça",
    "head": "Cabeça",
    "Torso": "Torso",
    "torso": "Torso",
    "Mãos": "Mãos",
    "hands": "Mãos",
    "Pés": "Pés",
    "feet": "Pés",
    "Acessório": "Acessório",
    "accessory": "Acessório",
    "Artefato": "Artefato",
    "artifact": "Artefato",
}


def _ceil(value: Decimal) -> int:
    with localcontext() as ctx:
        ctx.prec = 50
        cut = D(value).quantize(D("1E-8"), rounding=ROUND_DOWN)
        return int(cut.to_integral_value(rounding=ROUND_CEILING))


def _growth(level: int) -> Decimal:
    with localcontext() as ctx:
        ctx.prec = 50
        return D(16) ** (D(level - 60) / D(59))


def _xp_new(level: int) -> int:
    return _ceil(D(100 + 15 * level) / D(10)) * 10


def _xp_old(level: int) -> int:
    value = D(4000 + 750 * level + 43 * level * level)
    return int(value.quantize(D("1E2"), rounding=ROUND_HALF_UP))


def _convert_item_payload(payload: dict[str, Any], item_level: int) -> dict[str, Any] | None:
    """Return the converted payload, or None when the item shape is unknown."""
    slot = SLOT_ALIASES.get(str(payload.get("slot", "")))
    if slot is None or not 1 <= int(item_level) <= 60:
        return None
    core60 = TEMPLATE_CORE60.get(str(payload.get("weapon_type_id") or ""), CORE60[slot])
    g = _growth(int(item_level))
    converted = dict(payload)
    if isinstance(payload.get("core"), dict):
        converted["core"] = {name: _ceil(D(value) * g) for name, value in core60.items()}
    secondaries = payload.get("secondaries")
    if isinstance(secondaries, list):
        new_secondaries = []
        for entry in secondaries:
            if isinstance(entry, dict) and entry.get("attribute") in FLAT_SECONDARY_RATIO:
                new_scale, old_scale = FLAT_SECONDARY_RATIO[entry["attribute"]]
                value = _ceil(D(str(entry["value"])) * new_scale / old_scale)
                entry = {**entry, "value": str(value)}
            new_secondaries.append(entry)
        converted["secondaries"] = new_secondaries
    return converted


def _new_max_hp(bind, row) -> Decimal:
    """Max HP on the new scale through the authoritative composition rules."""
    from asterion.application.equipment_configuration import (
        build_equipment_configuration,
        resolve_character_combat_stats,
    )
    from asterion.domain.combat_math import resolve_combat_stats
    from asterion.domain.equipment import parse_equipment_slot
    from asterion.domain.talents import (
        TALENT_DEFINITIONS,
        talent_points_at_level,
        validate_talent_choices,
    )

    character = SimpleNamespace(
        id=row.id,
        character_class=row.character_class,
        level=row.level,
        race=row.race,
        selected_path=row.selected_path,
        combat_configuration_version=row.combat_configuration_version,
        legacy_level=row.legacy_level,
    )
    try:
        choices = [
            (slot, talent_id)
            for slot, talent_id, public in bind.execute(
                sa.text(
                    "SELECT point_slot, talent_id, publicly_acquired "
                    "FROM character_talent_choices WHERE character_id = :id "
                    "ORDER BY point_slot"
                ),
                {"id": row.id},
            )
            if public
        ]
        if row.legacy_level > 0:
            all_choices = validate_talent_choices(row.character_class, 60, choices)
            active = talent_points_at_level(row.level)
            talent_choices = tuple(
                choice
                for choice in all_choices
                if choice[0] <= active and TALENT_DEFINITIONS[choice[1]].level <= row.level
            )
        else:
            talent_choices = tuple(choices)
        entries = []
        for slot_name, item_id, owner, item_slot, item_level, rarity, payload in bind.execute(
            sa.text(
                "SELECT s.slot, i.id, i.character_id, i.slot, i.item_level, i.rarity, i.payload "
                "FROM character_equipment_slots s "
                "JOIN equipment_items i ON i.id = s.equipment_item_id "
                "WHERE s.character_id = :id ORDER BY s.slot"
            ),
            {"id": row.id},
        ):
            entries.append(
                (
                    parse_equipment_slot(slot_name),
                    SimpleNamespace(
                        id=item_id,
                        character_id=owner,
                        slot=item_slot,
                        item_level=item_level,
                        rarity=rarity,
                        payload=payload if isinstance(payload, dict) else json.loads(payload),
                    ),
                )
            )
        configuration = build_equipment_configuration(
            character, entries, talent_choices=talent_choices
        )
        return resolve_character_combat_stats(character, configuration).hp
    except Exception:  # noqa: BLE001 - invalid legacy rows fall back to the bare Class
        return resolve_combat_stats(row.character_class, row.level, row.race).hp


def upgrade() -> None:
    op.execute(
        "CREATE TABLE IF NOT EXISTS numeric_baselines ("
        " version VARCHAR(32) PRIMARY KEY,"
        " applied_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now())"
    )
    bind = op.get_bind()
    already = bind.execute(
        sa.text("SELECT 1 FROM numeric_baselines WHERE version = :v"), {"v": VERSION}
    ).first()
    if already is not None:
        return

    # 6. Itens (antes do HP, porque o HP máximo novo lê o núcleo novo).
    for table in ("equipment_items", "warehouse_equipment_items"):
        rows = bind.execute(sa.text(f"SELECT id, item_level, payload FROM {table}")).all()
        for item_id, item_level, payload in rows:
            data = payload if isinstance(payload, dict) else json.loads(payload)
            converted = _convert_item_payload(data, item_level)
            if converted is not None and converted != data:
                bind.execute(
                    sa.text(f"UPDATE {table} SET payload = CAST(:p AS JSONB) WHERE id = :id"),
                    {"p": json.dumps(converted), "id": item_id},
                )
    for table in ("market_listings", "trade_items"):
        rows = bind.execute(
            sa.text(f"SELECT id, item_snapshot FROM {table} WHERE item_kind = 'equipment'")
        ).all()
        for row_id, snapshot in rows:
            data = snapshot if isinstance(snapshot, dict) else json.loads(snapshot)
            payload = data.get("payload")
            if not isinstance(payload, dict) or "item_level" not in data:
                continue
            converted = _convert_item_payload(payload, data["item_level"])
            if converted is not None and converted != payload:
                bind.execute(
                    sa.text(
                        f"UPDATE {table} SET item_snapshot = CAST(:p AS JSONB) WHERE id = :id"
                    ),
                    {"p": json.dumps({**data, "payload": converted}), "id": row_id},
                )

    # 3 e 4. HP e XP de cada personagem.
    characters = bind.execute(
        sa.text(
            "SELECT id, character_class, level, race, selected_path, legacy_level, "
            "combat_configuration_version, hp, max_hp, xp FROM characters"
        )
    ).all()
    for row in characters:
        old_max = D(row.max_hp)
        old_hp = D(row.hp)
        new_max = D(_new_max_hp(bind, row))
        if old_hp <= 0 or old_max <= 0:
            new_hp = D(0) if old_hp <= 0 else new_max
        else:
            new_hp = min(new_max, D(max(1, _ceil(old_hp / old_max * new_max))))
        level = int(row.level)
        xp = int(row.xp)
        new_xp = 0 if level >= 60 else _ceil(D(xp) * _xp_new(level) / _xp_old(level))
        bind.execute(
            sa.text("UPDATE characters SET hp = :hp, max_hp = :max_hp, xp = :xp WHERE id = :id"),
            {"hp": new_hp, "max_hp": new_max, "xp": new_xp, "id": row.id},
        )

    # 5. Coroas.
    op.execute("UPDATE characters SET crowns = CEIL(crowns / 10.0)::bigint")
    op.execute("UPDATE guilds SET treasury_crowns = CEIL(treasury_crowns / 100.0)::bigint")
    op.execute(
        "UPDATE guild_projects SET cost = CEIL(cost / 100.0)::bigint, "
        "funded = CEIL(funded / 100.0)::bigint WHERE status IN ('funding','building')"
    )
    # 7. Mercado.
    op.execute(
        "UPDATE market_listings SET unit_price = GREATEST(1, CEIL(unit_price / 10.0)::bigint) "
        "WHERE status = 'active'"
    )

    bind.execute(sa.text("INSERT INTO numeric_baselines (version) VALUES (:v)"), {"v": VERSION})


def downgrade() -> None:
    # A conversão não é reversível; o marcador fica para não converter duas vezes.
    pass
