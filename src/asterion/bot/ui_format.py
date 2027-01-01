"""Padrão visual global do Bloco UI 1 (v1.1.0 §1), em HTML do Telegram.

Títulos em negrito, narrativas em itálico, valores numéricos em monoespaçado,
barras de 10 segmentos, bloco de Recompensas com uma linha vazia após o título e retorno
``↩️ Retornar``. Só formatação: nenhum número de jogo nasce aqui.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from decimal import Decimal
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.domain.creation import STARTING_CHARACTER_TITLE
from asterion.domain.item_names import material_emoji, pluralize_item

BACK_LABEL = "↩️ Retornar"
HOME_LABEL = "🏠 Menu Principal"
HOME_CALLBACK = "menu:back"
BAR_SEGMENTS = 10
HP_FILL, VIGOR_FILL, XP_FILL = "🟩", "🟨", "🟦"
REWARDS_HEADING = "🎁 <b>Recompensas:</b>"


def number(value: int) -> str:
    """``1250`` → ``1.250`` (separador de milhar brasileiro)."""
    return f"{int(value):,}".replace(",", ".")


def title(text: str) -> str:
    return f"<b>{escape(text)}</b>"


def narrative(text: str) -> str:
    return f"<i>{escape(text)}</i>"


# Chave de imagem que o envio troca pela skin atual do personagem (raça, gênero e
# classe). Toda tela interna do menu Personagem usa esta chave (spec 2026-11-28).
CHARACTER_SKIN = "character"


def mono(text: str) -> str:
    return f"<code>{escape(text)}</code>"


def bar(current, maximum, fill: str) -> str:
    """Barra de 10 segmentos; qualquer valor positivo mostra ao menos um."""
    segments = BAR_SEGMENTS
    filled = min(segments, max(0, int(current * segments / maximum))) if maximum else 0
    if current > 0 and maximum:
        filled = max(1, filled)
    return fill * filled + "⬜" * (segments - filled)


def field(emoji: str, label: str, value: str) -> str:
    """``⭐ **Nível** · `10` ``."""
    return f"{emoji} <b>{escape(label)}</b> · {mono(value)}"


def reward_line(emoji: str, value: str) -> str:
    """Item de recompensa: valor em monoespaçado, sem ``+`` nem ``x3``."""
    return f"{emoji} {mono(value)}"


_LEGACY_TOTAL = re.compile(r"^(\S+) (XP|Coroas) · ([\d.]+)$")
_LEGACY_ITEM = re.compile(r"^📦 (.+) · (\d+)$")


def reward_html(line: str) -> str:
    """Converte uma linha de recompensa de texto ``✨ XP · 120`` para ``✨ `120 XP` ``.

    Linhas sem quantidade (Equipamento, Runa, Receita) só são escapadas.
    """
    total = _LEGACY_TOTAL.match(line)
    if total:
        emoji, label, value = total.groups()
        emoji = "🪙" if label == "Coroas" else emoji
        return f"{emoji} {mono(f'{value} {label}')}"
    item = _LEGACY_ITEM.match(line)
    if item:
        name, quantity = item.groups()
        shown = pluralize_item(name, int(quantity)) if quantity.isdigit() else name
        return f"{material_emoji(name, '📦')} {mono(f'{quantity} {shown}')}"
    return escape(line)


def rewards(lines: Iterable[str]) -> str:
    """``🎁 Recompensas:``, uma linha em branco e os itens (Fase C1, vale no jogo todo)."""
    items = [line for line in lines if line]
    return "\n".join([REWARDS_HEADING, "", *items]) if items else ""


def fallen_xp_notice(amount: int, place: str | None) -> str | None:
    """Aviso da derrota: quanto XP caiu e onde vencer para recuperar."""
    if amount <= 0:
        return None
    articles = {"Terras": "nas", "Planícies": "nas", "Várzeas": "nas"}
    articles |= {"Vales": "nos", "Altos": "nos", "Confins": "nos"}
    article = articles.get((place or "").split(" ")[0], "em")  # Masmorra fica com "em"
    where = f"{article} {place}" if place else "no mesmo lugar"
    return narrative(
        f"Você perdeu {number(amount)} XP, vença uma luta {where} para recuperar tudo. "
        "Se cair de novo antes disso, esse XP se perde de vez."
    )


def event_xp_notice(amount: int) -> str:
    """Aviso da queda num evento: só a primeira tira XP, e a vitória do grupo devolve."""
    return narrative(
        f"Você perdeu {number(amount)} XP, ajude a vencer este evento para recuperar tudo."
    )


def recovered_xp_line(amount: int) -> str:
    """Recompensas: o XP Caído que voltou com a vitória."""
    return reward_line("🔁", f"Recuperou {number(amount)} XP")


def level_up_line(level: int | str) -> str:
    """Recompensas: nível novo."""
    return reward_line("⬆️", f"Subiu de Nível {level}!")


def button(label: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=label, callback_data=callback)


def back(callback: str) -> list[InlineKeyboardButton]:
    return [button(BACK_LABEL, callback)]


def home() -> list[InlineKeyboardButton]:
    """``🏠 Menu Principal``: último botão das telas da Fase C1."""
    return [button(HOME_LABEL, HOME_CALLBACK)]


def back_home(callback: str) -> list[list[InlineKeyboardButton]]:
    """``↩️ Retornar`` e ``🏠 Menu Principal``, um abaixo do outro."""
    return [back(callback), home()]


def column(*buttons: InlineKeyboardButton) -> list[list[InlineKeyboardButton]]:
    return [[item] for item in buttons]


def pairs(buttons: list[InlineKeyboardButton]) -> list[list[InlineKeyboardButton]]:
    return [buttons[index : index + 2] for index in range(0, len(buttons), 2)]


def options(buttons: list[InlineKeyboardButton]) -> list[list[InlineKeyboardButton]]:
    """Botões de opção (Fase C2): quantidade par lado a lado; ímpar um abaixo do outro."""
    return pairs(buttons) if len(buttons) % 2 == 0 else column(*buttons)


def pairs_last_alone(buttons: list[InlineKeyboardButton]) -> list[list[InlineKeyboardButton]]:
    """Pares lado a lado; com número ímpar, só o último vai sozinho na linha."""
    if len(buttons) % 2 == 0:
        return pairs(buttons)
    return [*pairs(buttons[:-1]), [buttons[-1]]]


def keyboard(*rows: list[InlineKeyboardButton]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[row for row in rows if row])


def blocks(*parts: str | None) -> str:
    """Blocos separados por uma linha; blocos vazios não deixam espaço sobrando."""
    return "\n\n".join(part for part in parts if part)


# Identidade padrão do personagem. Sem Título escolhido nem persistido, vale o Título
# inicial persistido (decisão do autor, HUD do Refúgio).
DEFAULT_TITLE = STARTING_CHARACTER_TITLE
_ROMAN = ((10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"))


def roman(value: int) -> str:
    result = ""
    for size, symbol in _ROMAN:
        while value >= size:
            result += symbol
            value -= size
    return result


# Emoji do Título inicial (v2.0): diferente do 🎖️ genérico dos demais Títulos.
INITIAL_TITLE_EMOJI = "🚶"
INITIAL_APPEARANCE_EMOJI = "🌒"


def cosmetic_lines(
    *,
    title: str | None,
    title_id: str | None = None,
    appearance_id: str | None = None,
    frame_id: str | None = None,
) -> list[str]:
    """Título do HUD e da tela do Personagem (v3.4: sem Aparência e sem Moldura).

    Os parâmetros de Aparência e Moldura continuam aceitos, mas não aparecem mais.
    """
    return [f"🎖️ {mono(title or DEFAULT_TITLE)}"]


def legacy_line(legacy_level: int, level: int) -> str:
    """Com Legado, o Nível vai na frente dele, sem o emoji do Nível."""
    return f"🏛️ Legado {roman(legacy_level)} · {mono(f'Nv. {level}')}"


def identity(
    *,
    emoji: str,
    name: str,
    level: int,
    legacy_level: int = 0,
    guild_tag: str | None = None,
    title: str | None = None,
    title_id: str | None = None,
    appearance_id: str | None = None,
    frame_id: str | None = None,
) -> str:
    """``🗡️ **[RSN] Oheen** · `Nv. 1` `` e, logo abaixo, sem espaço entre elas,
    as linhas de Título, Aparência e Moldura (se equipada).

    TAG da Guilda e nome em negrito; sem Guilda, a TAG some. Com Legado, o Nível sai da
    primeira linha e vai para a do Legado (``🏛️ Legado I · `Nv. 1` ``).
    O Título fica em monoespaçado e, sem Título, vale o Título inicial persistido.
    """
    tag = f"[{guild_tag}] " if guild_tag else ""
    # v3.4: o Legado só aparece quando já existe, numa linha própria.
    level_text = "" if legacy_level > 0 else f" · {mono(f'Nv. {level}')}"
    legacy_lines = [legacy_line(legacy_level, level)] if legacy_level > 0 else []
    return "\n".join(
        (
            f"{emoji} <b>{escape(tag + name)}</b>{level_text}",
            *legacy_lines,
            *cosmetic_lines(
                title=title, title_id=title_id, appearance_id=appearance_id, frame_id=frame_id
            ),
        )
    )


# Especificação consolidada 2026-11-26 (Inventário, Equipamentos, Materiais, Artes e
# Doutrinas §10): seleções 2×2, primeira palavra no botão para nomes longos e
# paginação com ◀️ Anterior / ▶️ Próxima.
KEYCAPS = ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟")
PREVIOUS_LABEL = "◀️ Anterior"
NEXT_LABEL = "▶️ Próxima"


def keycap(position: int) -> str:
    """``1`` → ``1️⃣``; acima de 10, o número em texto."""
    return KEYCAPS[position - 1] if 1 <= position <= len(KEYCAPS) else f"{position}."


def first_word(name: str) -> str:
    """Primeira palavra do nome, para botões de nomes longos."""
    parts = name.split()
    return parts[0] if parts else name


def page_bounds(total: int, page: int, size: int) -> tuple[int, int, int]:
    """(página válida, total de páginas, início): botão antigo cai numa página que existe."""
    pages = max(1, -(-total // size))
    page = min(max(page, 0), pages - 1)
    return page, pages, page * size


def page_nav(page: int, pages: int, callback) -> list[InlineKeyboardButton]:
    """``◀️ Anterior`` / ``▶️ Próxima``; ``callback(n)`` monta o callback da página ``n``."""
    row = []
    if page > 0:
        row.append(button(PREVIOUS_LABEL, callback(page - 1)))
    if page < pages - 1:
        row.append(button(NEXT_LABEL, callback(page + 1)))
    return row


# UI aprovada (Inventário, Entregas Pendentes e Armazém): botões numéricos se adaptam
# à quantidade de itens da página: 1, 2, 3 → uma fila; 4 → 2×2; 5 → 3+2; 6 → 3+3.
def numeric_row_sizes(count: int) -> list[int]:
    """Tamanho de cada fila de botões numéricos, equilibrada e com no máximo 3 por fila."""
    if count <= 0:
        return []
    if count <= 3:
        return [count]
    if count == 4:
        return [2, 2]
    rows = -(-count // 3)
    base, extra = divmod(count, rows)
    return [base + 1 if index < extra else base for index in range(rows)]


# Telegram aceita até 8 botões por fila; com keycaps (1️⃣…) cabem todos na mesma linha.
COMPACT_NUMERIC_PER_ROW = 8


def compact_numeric_rows(
    buttons: list[InlineKeyboardButton],
) -> list[list[InlineKeyboardButton]]:
    """Botões só numéricos na menor quantidade de filas: até 8 por fila (UI 2026-11-28)."""
    size = COMPACT_NUMERIC_PER_ROW
    return [buttons[start : start + size] for start in range(0, len(buttons), size)]


def numeric_rows(buttons: list[InlineKeyboardButton]) -> list[list[InlineKeyboardButton]]:
    """Distribui os botões numéricos nas filas de ``numeric_row_sizes``."""
    rows, start = [], 0
    for size in numeric_row_sizes(len(buttons)):
        rows.append(buttons[start : start + size])
        start += size
    return rows


def points_text(value: Decimal | int) -> str:
    """Pontos com vírgula e sem casa vazia: ``3``, ``1,5``."""
    text = str(int(value)) if value == int(value) else f"{value:.1f}"
    return text.replace(".", ",")
