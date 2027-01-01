"""Lista de frascos das lutas entre jogadores (Arena, encontro no Desbravar e Guildas).

Um botão por opção já completa: o frasco e, quando ele pede, o efeito que vai tirar. A escolha
vale na hora e não gasta a ação da rodada; o frasco só sai do cinto se for mesmo usado.
"""

from __future__ import annotations

from collections.abc import Callable

from asterion.application.belt import FLASK_ACTION
from asterion.bot.combat_ui import consumable_block, consumable_choice_name
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import button, keyboard
from asterion.domain.combat import CONSUMABLE_COOLDOWN_KEY, Combat, choice_state
from asterion.domain.consumables import PVP_CONSUMABLE_LIMIT, definition
from asterion.domain.item_names import consumable_emoji, consumable_short_name

NO_FLASK = "Nenhum frasco do seu cinto pode ser usado agora."
FLASK_LABEL = "🧪 Consumíveis"
FLASK_QUEUED = "🧪 Frasco separado, sem gastar sua ação."


def flask_label(state: Combat, key: str) -> tuple[str, bool]:
    """Rótulo do botão e se os frascos estão em recarga, como no PvE."""
    fighter = choice_state(state, key).fighters[key]
    if fighter.cooldowns.get(CONSUMABLE_COOLDOWN_KEY, 0) > fighter.opportunity:
        return f"⏳{FLASK_LABEL} (1)", True
    return FLASK_LABEL, False


def render_flasks(
    state: Combat,
    options,
    quantities: tuple[tuple[str, int], ...],
    pack: Callable[[int, str], str],
    *,
    image_key: str,
    media_seed: str | None = None,
    timer: str | None = None,
) -> Screen:
    """``pack(índice, alvo)`` monta o botão no formato da luta que chamou."""
    stock = dict(quantities)
    lines = [
        "🧪 <i>Seus dedos correm pelos frascos do cinto. No meio do duelo só dá tempo de abrir "
        "um, e sua ação da rodada continua livre.</i>",
        "",
        f"⚔️ <b>Entre jogadores</b> · até <code>{PVP_CONSUMABLE_LIMIT}</code> frascos por luta. "
        "Cura e Barreira valem a metade.",
        "",
    ]
    rows = []
    shown: set[str] = set()
    for index, option in enumerate(options):
        item = definition(option.item_id)
        if item is None:
            continue
        if item.id not in shown:
            shown.add(item.id)
            lines.extend([consumable_block(item.id, item.name, stock.get(item.id, 0)), ""])
        label = f"{consumable_emoji(item.name)} {consumable_short_name(item.name)}"
        if option.effect_id is not None:
            effect = consumable_choice_name(
                state, item.id, option.target_id, option.effect_id
            )
            label = f"{label} · {effect}"
        rows.append([button(label, pack(FLASK_ACTION, f"c{index}"))])
    rows.append([button("↩️ Retornar", pack(FLASK_ACTION, "r"))])
    return Screen(
        "\n".join(lines).rstrip(),
        image_key,
        keyboard(*rows),
        "HTML",
        media_seed=media_seed,
        timer=timer,
    )
