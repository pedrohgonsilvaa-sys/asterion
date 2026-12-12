"""Linha do Histórico com a ação de cada jogador na rodada (Flagelo e Véu).

Mesmo texto nos dois combates: Atacar (com dano), Defender, Arte (nome e efeito) e
Consumível (nome). Só apresentação; os números vêm do motor.
"""

from __future__ import annotations

from collections.abc import Iterable
from html import escape

# Efeito de suporte medido pelo motor -> verbo no passado.
_EFFECT_TEXT = {
    "heal": "curou",
    "barrier": "ergueu barreira",
    "protection": "protegeu",
    "cleanse": "removeu um efeito",
    "dispel": "dissipou o inimigo",
    "ward": "ganhou resguardo",
}


def _fmt(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def action_line(
    name: str, action: str, label: str, damage: int, effects: Iterable[str] = ()
) -> str | None:
    """``None`` para ação desconhecida."""
    who = escape(name) if name else "Um combatente"
    title = escape(label) if label else ""
    if action == "defend":
        return f"🛡️ {who} <b>defendeu</b>."
    if action == "attack":
        text = f"causou <b>{_fmt(damage)} de dano</b>" if damage > 0 else "não causou dano"
        return f"⚔️ {who} usou <b>Atacar</b> e {text}."
    if action == "art":
        parts = [_EFFECT_TEXT[kind] for kind in effects if kind in _EFFECT_TEXT]
        if damage > 0:
            parts.insert(0, f"causou {_fmt(damage)} de dano")
        effect = f" · {', '.join(parts)}" if parts else ""
        return f"✨ {who} usou <b>{title or 'uma Arte'}</b>{effect}."
    if action == "consumable":
        return f"🧪 {who} usou <b>{title or 'um Consumível'}</b>."
    return None
