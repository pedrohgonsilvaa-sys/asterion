"""Recarga de Artes e Defender nas lutas por rodada (Flagelos e Ruptura do Véu).

Mesma regra do Desbravar (``combat._cooldown_deadline`` e ``allowed_actions``): uma Arte de
recarga N usada na rodada R volta em R+N+1, e Defender não repete na rodada seguinte. Nada é
gravado: a recarga sai das ações já registradas, que cada serviço busca na própria tabela.
"""

from __future__ import annotations

from collections.abc import Iterable
from uuid import UUID

from asterion.application.active_arts import load_active_art_configuration
from asterion.domain.arts import active_art_definition
from asterion.domain.class_trials import class_player_actions
from asterion.domain.item_passives import ECO


def art_action(character, art_id: str):
    """A Arte equipada no catálogo do motor (``None`` se não existir para a Classe)."""
    definition = active_art_definition(art_id)
    path = definition.path_id if definition is not None else character.selected_path
    try:
        return class_player_actions(character.character_class, (art_id,), path).get(art_id)
    except ValueError:
        return None


def _cooldown(character, art_id: str) -> int:
    action = art_action(character, art_id)
    if action is None:
        return 0
    return int(action.cooldown if action.cooldown is not None else action.blocked_opportunities)


def action_key(action_type: str, art_slot: int | None) -> str:
    """"defend" ou "art1".."art3"."""
    return f"art{art_slot}" if action_type == "art" else action_type


async def blocked_turns(session, character) -> dict[str, int]:
    """Quantos turnos cada ação fica bloqueada depois do uso."""
    arts = await load_active_art_configuration(session, character, lock_rows=False)
    return {"defend": 1} | {
        f"art{entry['slot']}": _cooldown(character, str(entry.get("art_id", "")))
        for entry in arts.to_data().get("active_arts", ())
        if isinstance(entry, dict) and entry.get("slot")
    }


def echoed_actions(participant) -> list[UUID]:
    """Passiva Eco: as ações que não gastaram a recarga."""
    flags = (participant.combat_state or {}).get("passives", {})
    return [UUID(action_id) for action_id in flags.get(ECO, ())]


def remaining_turns(
    blocked: dict[str, int], used: Iterable[tuple[str, int | None, int]], round_number: int
) -> dict[str, int]:
    """Turnos que faltam em ``round_number``; ``used``: (ação, slot, rodada). Só o bloqueado."""
    recharge: dict[str, int] = {}
    for action_type, slot, number in used:
        key = action_key(action_type, slot)
        left = number + blocked.get(key, 0) + 1 - round_number
        if left > 0:
            recharge[key] = max(left, recharge.get(key, 0))
    return recharge
