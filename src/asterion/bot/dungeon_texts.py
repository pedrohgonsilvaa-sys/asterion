"""Textos e apresentação de combate das Masmorras.

Isolado de propósito: os textos finais (docs/rascunhos/TEXTOS_MASMORRAS_v2.md) entram
aqui depois, sem mexer nas telas.
"""

from __future__ import annotations

# Emoji de criaturas de Masmorra sem texto no Desbravar (aprovados nos rascunhos).
DUNGEON_CREATURE_EMOJI = {
    "Profanador Calcinado": "⛏️",
    "Vigia Íntegro": "🗿",
}


def combat_narration(view) -> str:
    """Narração em itálico do encontro (por ora, o ambiente do encontro como placeholder)."""
    return str(getattr(view, "environment", "") or "")


def enemy_emoji(fighter, *, prepared: bool = False) -> str:
    """Emoji do cartão do inimigo: o da criatura quando existe, senão o marcador antigo."""
    from asterion.bot.road_combat_text import creature_emoji_for_name

    if prepared:
        return "☄️"
    return (
        creature_emoji_for_name(fighter.name)
        or DUNGEON_CREATURE_EMOJI.get(fighter.name)
        or ("🐺" if fighter.takes_turn else "✦")
    )
