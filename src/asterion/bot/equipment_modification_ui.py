"""Telegram presentation of authoritative equipment modification previews."""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from hashlib import sha256
from html import escape
from typing import Any

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import home
from asterion.domain.equipment_modifications import POINT_ATTRIBUTES, rune_attributes
from asterion.domain.item_names import material_emoji
from asterion.domain.professions import profession_name


def _value(entry: Any, key: str, default: Any = None) -> Any:
    if isinstance(entry, Mapping):
        return entry.get(key, default)
    return getattr(entry, key, default)


def _label(entry: Any) -> str:
    return escape(
        str(
            _value(
                entry,
                "name",
                _value(entry, "family", _value(entry, "attribute", "Componente")),
            )
        )
    )


def _amount(value: Any) -> str:
    if isinstance(value, Decimal):
        value = format(value, "f")
    return escape(str(value))


def _component_line(number: int, entry: Any, *, icon: str) -> str:
    rarity = escape(str(_value(entry, "rarity", "")))
    grade = escape(str(_value(entry, "grade", "I")))
    potency = _amount(_value(entry, "potency", ""))
    return f"{number} {icon} {_label(entry)} · {rarity} · Grau {grade} · {potency}"


def _button(label: str, callback: str) -> InlineKeyboardButton:
    if len(callback.encode("utf-8")) > 64:
        raise ValueError("Equipment callback exceeds Telegram's 64-byte limit")
    return InlineKeyboardButton(text=label, callback_data=callback)


def _base36(value: int) -> str:
    if value < 0:
        raise ValueError("Versions cannot be negative")
    alphabet = "0123456789abcdefghijklmnopqrstuvwxyz"
    if value == 0:
        return "0"
    result = ""
    while value:
        value, remainder = divmod(value, 36)
        result = alphabet[remainder] + result
    return result


def _rune_stack_token(stack_id: Any) -> str:
    return sha256(str(stack_id).encode()).hexdigest()[:8]


def _screen(lines: list[str], rows: list[list[InlineKeyboardButton]]) -> Screen:
    return Screen(
        "\n".join(lines),
        "equipment_item",
        InlineKeyboardMarkup(inline_keyboard=rows),
        parse_mode="HTML",
    )


def _reason(preview: Any) -> str:
    reason = _value(preview, "reason")
    if reason is None:
        return "Operação indisponível."
    labels = {
        "INVENTORY_FULL": "🔒 Inventário · Sem espaço",
        "CROWNS": "🔒 Coroas · Insuficientes",
        "MATERIALS": "🔒 Materiais · Insuficientes",
        "FRAGMENTS": "🔒 Fragmentos · Insuficientes",
        "FOREGROUND": "🔒 Configuração · Atividade em andamento",
        "LOCATION": "🔒 Local · Local Inapropriado",
        "EQUIPPED": "🔒 Equipamento · Desequipe antes de desmontar",
        "FAVORITE": "🔒 Item Favorito",
        "LOCKED": "🔒 Item Bloqueado",
        "EXTRACT_RUNES": "🔒 Extraia as Runas antes da Desmontagem",
        "PROFESSION_LEVEL": "🔒 Ofício · Nível insuficiente",
        "ELEVATION_LIMIT": "🔒 Raridade · Esta peça não pode subir mais",
        "PROFESSION": "🔒 Ofício · Requisito inválido",
    }
    return labels.get(str(reason), f"🔒 {escape(str(reason).replace('_', ' ').capitalize())}")


# ------------------------------------------------------------------ Forja (MD Mercado)

RUNES_TITLE = "🔮 Runas"
RUNES_TEXT = (
    "Escolha um equipamento para consultar as Runas compatíveis disponíveis para ele. A lista "
    "apresenta o nome, a raridade, o Grau e o efeito de cada Runa que pode ser instalada "
    "naquele equipamento."
)
RUNE_INSTALL_TEXT = (
    "Confira a Runa selecionada, seu efeito e o recurso necessário antes de confirmar a "
    "instalação. A operação somente será realizada após a confirmação."
)
ENCHANTMENTS_TITLE = "✨ Encantamentos"
ENCHANTMENTS_TEXT = (
    "Estes são os Encantamentos que você carrega na bolsa. Para ter mais, crie no Ofício de "
    "Artífice ou compre de outro jogador no Mercado. Cada opção apresenta nome, raridade, "
    "Grau e atributo antes da aplicação."
)
ENCHANTMENT_APPLY_TEXT = (
    "Confira o Encantamento selecionado, seu efeito e o recurso necessário antes de "
    "confirmar. A operação somente será realizada após a confirmação."
)
ENHANCE_TITLE = "⚒️ Aprimorar"
ENHANCE_DETAIL_TEXT = (
    "Confira a próxima etapa de aprimoramento antes de confirmar. A tela apresenta "
    "exatamente o nível atual, o próximo nível, o atributo resultante e os recursos que "
    "serão consumidos."
)
ELEVATE_TITLE = "🌟 Elevar Raridade"
ELEVATE_TEXT = (
    "A peça sobe de raridade e mantém o aprimoramento, as Runas, o Encantamento e os atributos "
    "que já tem. A operação sempre dá certo. No lugar do Núcleo vale qualquer Núcleo de "
    "Masmorra da mesma Região."
)
MASTERY_TITLE = "🌟 Mestria do Ofício"
MASTERY_TEXT = "Escolha 1 das 3 passivas para a peça que você fabricou. A escolha é definitiva."
DISMANTLE_TITLE = "🔧 Desmontar"
DISMANTLE_TEXT = (
    "O equipamento será destruído permanentemente. Confira os materiais que serão "
    "recuperados antes de confirmar. A operação não pode ser desfeita depois da confirmação."
)
DISMANTLE_WARNING = (
    "Esta operação é irreversível. O equipamento não poderá ser recuperado após a "
    "confirmação."
)
COMPONENTS_PER_PAGE = 8
_ATTRIBUTES = (
    ("hp", "❤️", "HP"),
    ("attack", "⚔️", "ATQ"),
    ("defense", "🛡️", "DEF"),
    ("agility", "💨", "AGI"),
    ("per", "🎯", "PRE"),
    ("crit", "💥", "CRIT"),
    ("evasion", "⚡️", "Esquiva"),
    ("block", "💢", "Bloqueio"),
)


def _html(*parts: str | None) -> str:
    return "\n\n".join(part for part in parts if part)


def _field(emoji: str, label: str, value: Any) -> str:
    return f"{emoji} <b>{escape(label)}</b> · <code>{escape(str(value))}</code>"


def _paren(emoji: str, label: str, value: Any) -> str:
    return f"{emoji} <b>{escape(label)}</b> · (<code>{escape(str(value))}</code>)"


def _fragment_name(material_id: str | None) -> str:
    from asterion.domain.approved_texts import MATERIAL_TEXTS

    known = MATERIAL_TEXTS.get(material_id or "")
    return known[0] if known else "Fragmento de Aprimoramento"


def _materials_block(lines: list[str], details: Any) -> str:
    coins = f"{_value(details, 'crowns_owned', 0)}/{_value(details, 'crown_cost', 0)}"
    return "\n".join(
        ["🧱 <b>Materiais Necessários</b>", "", *lines, f"🪙 <code>Coroas · {coins}</code>"]
    )


def _material_row(name: str, owned: Any, required: Any) -> str:
    return f"{material_emoji(name)} <code>{escape(name)} · {owned}/{required}</code>"


def _forge_item_block(item: Any, *, enhancement: bool = False) -> str:
    """``⚪️ **Adaga**`` e uma linha por atributo: ``⚔️ **ATQ** · `112` ``."""
    from asterion.bot.item_lines import rarity_emoji, stat_parts

    title = f"{rarity_emoji(item.rarity)} <b>{escape(item.name)}</b>"
    if enhancement and item.enhancement:
        title += f" · <code>+{item.enhancement}</code>"
    lines = [title]
    for icon, label, value in stat_parts(item.contribution):
        lines.append(f"{icon} <b>{escape(label)}</b> · <code>{value.lstrip('+')}</code>")
    return "\n".join(lines)


def _effect_text(attribute: str, potency: Any) -> str:
    amount = str(potency).replace(" p.p.", "%").replace(".", ",").strip()
    return f"+{amount} {attribute}"


def _effect_line(attribute: str, potency: Any) -> str:
    from asterion.bot.item_lines import COMPONENT_STATS

    emoji = COMPONENT_STATS.get(attribute, ("✨", attribute))[0]
    return _field(emoji, "Efeito", _effect_text(attribute, potency))


def rune_title(family: str, grade: int | None = None) -> str:
    from asterion.domain.item_names import rune_title as _rune_title

    return _rune_title(family, grade)


def rune_attribute(family: str) -> str:
    from asterion.domain.equipment_modifications import RUNE_FAMILIES

    return RUNE_FAMILIES.get(family, ("", ""))[0] or family


def _grade(value: Any) -> str:
    from asterion.bot.ui_format import roman

    return roman(value) if isinstance(value, int) else str(value)


def _page(candidates: tuple, page: int) -> tuple[int, int, tuple]:
    pages = max(1, -(-len(candidates) // COMPONENTS_PER_PAGE))
    page = min(max(page, 0), pages - 1)
    start = page * COMPONENTS_PER_PAGE
    return page, pages, candidates[start : start + COMPONENTS_PER_PAGE]


def _page_row(page: int, pages: int, callback) -> list[InlineKeyboardButton]:
    row = []
    if page > 0:
        row.append(_button("◀️ Anterior", callback(page - 1)))
    if page < pages - 1:
        row.append(_button("▶️ Próxima", callback(page + 1)))
    return row


def _forge_screen(text: str, rows: list[list[InlineKeyboardButton]]) -> Screen:
    return Screen(
        text,
        "equipment_item",
        InlineKeyboardMarkup(inline_keyboard=[row for row in rows if row] + [home()]),
        parse_mode="HTML",
    )


def render_enhancement(preview: Any) -> Screen:
    item_id = preview.item.item_instance_id.hex
    details = preview.details
    item = preview.item
    target = _value(details, "target_enhancement", item.enhancement + 1)
    parts = [
        f"<b>{escape(ENHANCE_TITLE)}</b>",
        f"<i>{escape(ENHANCE_DETAIL_TEXT)}</i>",
        _forge_item_block(item),
    ]
    change = [_paren("📈", "Aprimoramento", f"+{item.enhancement} → +{target}")]
    current = _value(details, "current_contribution")
    updated = _value(details, "next_contribution")
    if current is not None and updated is not None:
        for attribute, emoji, label in _ATTRIBUTES:
            before = _value(current, attribute, Decimal(0))
            after = _value(updated, attribute, Decimal(0))
            if before != after:
                suffix = "%" if attribute in {"per", "crit", "evasion", "block"} else ""
                change.append(
                    _paren(emoji, label, f"+{_amount(before)}{suffix} → +{_amount(after)}{suffix}")
                )
    parts.append("\n".join(change))
    fragment = _fragment_name(_value(details, "fragment_id"))
    needed = _value(details, "fragment_required", 0)
    owned = _value(details, "fragment_owned", 0) or 0
    parts.append(_materials_block([_material_row(fragment, owned, needed)], details))
    rows = []
    # Faltando Coroas o botão continua: o motivo aparece num pop-up ao tocar.
    if preview.available or preview.reason == "CROWNS":
        rows.append(
            [
                _button(
                    "⚒️ Aprimorar",
                    f"em:hc:{item_id}:{preview.item_version}:{preview.combat_configuration_version}",
                )
            ]
        )
    elif preview.reason == "FRAGMENTS":
        missing = needed - owned
        parts.append(
            f"<i>Faltam {_amount(missing)} de {escape(fragment)} para este aprimoramento. "
            "Junte mais e volte à Forja.</i>"
        )
    else:
        parts.append(_reason(preview))
    rows.append([_button("↩️ Retornar", "forge:l:h:0")])
    return _forge_screen(_html(*parts), rows)


def render_runes(preview: Any, *, affinity: str, page: int = 0) -> Screen:
    from asterion.bot.item_lines import rarity_emoji

    item_id = preview.item.item_instance_id.hex
    details = preview.details
    current = _value(details, "current")
    installed = rune_title(str(_value(current, "family", ""))) if current else "Nenhuma"
    candidates = tuple(_value(details, "candidates", ()))
    page, pages, shown = _page(candidates, page)
    head = "\n".join(
        (_forge_item_block(preview.item), _field("🔮", "Runa Instalada", installed))
    )
    parts = [
        f"<b>{escape(RUNES_TITLE)}</b>",
        f"<i>{escape(RUNES_TEXT)}</i>",
        _field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None,
        head,
    ]
    if not candidates:
        parts.append(
            "<i>Você ainda não tem Runa que sirva nesta peça. Consiga uma na caça ou no "
            "Mercado e volte aqui.</i>"
        )
    if not preview.available:
        parts.append(_reason(preview))
    rows = []
    for candidate in shown:
        token = _rune_stack_token(_value(candidate, "stack_id"))
        rows.append(
            [
                _button(
                    f"{rarity_emoji(_value(candidate, 'rarity'))} "
                    f"{rune_title(str(_value(candidate, 'family', '')))}",
                    f"em:rp:{item_id}:{affinity}:{token}:"
                    f"{_base36(preview.item_version)}:"
                    f"{_base36(preview.combat_configuration_version)}",
                )
            ]
        )
    rows.append(_page_row(page, pages, lambda target: f"em:r:{item_id}:{affinity}:{target}"))
    if current and _value(details, "can_remove", False):
        rows.append(
            [
                _button(
                    "Remover Runa",
                    f"em:rr:{item_id}:{affinity}:{preview.item_version}:{preview.combat_configuration_version}",
                )
            ]
        )
    if preview.item.two_handed:
        other = "B" if affinity == "A" else "A"
        rows.append([_button(f"Afinidade {other}", f"em:r:{item_id}:{other}")])
    rows.append([_button("↩️ Retornar", "forge:l:r:0")])
    return _forge_screen(_html(*parts), rows)


RUNE_REMOVE_TEXT = (
    "A Runa volta para a sua bolsa. A Forja Pública cobra pela retirada."
)


def render_rune_removal(preview: Any, *, affinity: str) -> Screen:
    item_id = preview.item.item_instance_id.hex
    details = preview.details
    current = _value(details, "current")
    cost = _value(details, "remove_cost", 0)
    parts = [
        "🔮 <b>Remover Runa</b>",
        f"<i>{escape(RUNE_REMOVE_TEXT)}</i>",
        "\n".join(
            (
                _forge_item_block(preview.item),
                _field(
                    "🔮", "Runa Instalada", rune_title(str(_value(current, "family", "")))
                ),
            )
        ),
        _field("🪙", "Custo", f"{_amount(cost)} Coroas"),
    ]
    rows = []
    if not preview.available:
        parts.append(_reason(preview))
    elif _value(details, "wallet", 0) < cost:
        parts.append("🔒 Coroas · Insuficientes")
    elif not _value(details, "can_remove", False):
        parts.append("🔒 Inventário · Sem espaço")
    else:
        rows.append(
            [
                _button(
                    "✅ Remover Runa",
                    f"em:rx:{item_id}:{affinity}:{preview.item_version}:"
                    f"{preview.combat_configuration_version}",
                )
            ]
        )
    rows.append([_button("↩️ Retornar", f"em:r:{item_id}:{affinity}")])
    return _forge_screen(_html(*parts), rows)


def render_rune_preview(preview: Any, *, affinity: str) -> Screen:
    from asterion.bot.item_lines import rarity_emoji

    item_id = preview.item.item_instance_id.hex
    details = preview.details
    candidate = _value(details, "candidate")
    family = str(_value(candidate, "family", ""))
    parts = [
        "🔮 <b>Instalar Runa</b>",
        f"<i>{escape(RUNE_INSTALL_TEXT)}</i>",
        "\n".join(
            (
                f"🔮 <b>{escape(rune_title(family))}</b> · "
                f"<code>Grau {escape(_grade(_value(candidate, 'grade', 'I')))}</code>",
                _field(
                    rarity_emoji(_value(candidate, "rarity")),
                    "Raridade",
                    _value(candidate, "rarity", ""),
                ),
                *(
                    _effect_line(attribute, potency)
                    for attribute, potency in zip(
                        rune_attributes(family, _value(candidate, "grade", None)),
                        str(_value(candidate, "potency", "")).split(" + "),
                        strict=False,
                    )
                ),
            )
        ),
    ]
    parts.append(_field("🪙", "Custo", f"{_amount(_value(details, 'crown_cost', 0))} Coroas"))
    rows = []
    if preview.available:
        rows.append(
            [
                _button(
                    "✅ Instalar Runa",
                    f"em:ri:{item_id}:{affinity}:"
                    f"{_rune_stack_token(_value(candidate, 'stack_id'))}:"
                    f"{_base36(preview.item_version)}:"
                    f"{_base36(preview.combat_configuration_version)}",
                )
            ]
        )
    else:
        parts.append(_reason(preview))
    rows.append([_button("↩️ Retornar", f"em:r:{item_id}:{affinity}")])
    return _forge_screen(_html(*parts), rows)


def render_enchantments(preview: Any, *, page: int = 0) -> Screen:
    from asterion.bot.item_lines import rarity_emoji

    item_id = preview.item.item_instance_id.hex
    details = preview.details
    current = _value(details, "current")
    current_name = str(_value(current, "name", "Nenhum")) if current else "Nenhum"
    candidates = tuple(_value(details, "candidates", ()))
    page, pages, shown = _page(candidates, page)
    parts = [
        f"<b>{escape(ENCHANTMENTS_TITLE)}</b>",
        f"<i>{escape(ENCHANTMENTS_TEXT)}</i>",
        _field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None,
        "\n".join(
            (_forge_item_block(preview.item), _field("✨", "Encantamento Atual", current_name))
        ),
    ]
    if not candidates:
        parts.append(
            "<i>Você não carrega nenhum Encantamento que sirva nesta peça. Crie um no Ofício "
            "de Artífice ou compre no Mercado.</i>"
        )
    if not preview.available:
        parts.append(_reason(preview))
    rows = []
    for offset, candidate in enumerate(shown):
        index = page * COMPONENTS_PER_PAGE + offset
        rows.append(
            [
                _button(
                    f"{rarity_emoji(_value(candidate, 'rarity'))} {_value(candidate, 'name', '')}",
                    f"em:ep:{item_id}:{index}:{preview.item_version}:{preview.combat_configuration_version}",
                )
            ]
        )
    rows.append(_page_row(page, pages, lambda target: f"em:e:{item_id}:{target}"))
    rows.append([_button("↩️ Retornar", "forge:l:e:0")])
    return _forge_screen(_html(*parts), rows)


def render_enchantment_preview(preview: Any, *, candidate_index: int) -> Screen:
    from asterion.bot.item_lines import rarity_emoji

    item_id = preview.item.item_instance_id.hex
    details = preview.details
    candidate = _value(details, "candidate")
    parts = [
        "✨ <b>Aplicar Encantamento</b>",
        f"<i>{escape(ENCHANTMENT_APPLY_TEXT)}</i>",
        "\n".join(
            (
                f"✨ <b>{escape(str(_value(candidate, 'name', '')))}</b> · "
                f"<code>Grau {escape(_grade(_value(candidate, 'grade', 'I')))}</code>",
                _field(
                    rarity_emoji(_value(candidate, "rarity")),
                    "Raridade",
                    _value(candidate, "rarity", ""),
                ),
                _effect_line(
                    str(_value(candidate, "stat", "")), _value(candidate, "potency", "")
                ),
            )
        ),
    ]
    parts.append(_field("🪙", "Custo", f"{_amount(_value(details, 'crown_cost', 0))} Coroas"))
    rows = []
    if preview.available:
        token = str(_value(details, "token", ""))
        if len(token) != 8 or any(char not in "0123456789abcdef" for char in token):
            raise ValueError("Missing enchantment preview token")
        rows.append(
            [
                _button(
                    "✅ Aplicar Encantamento",
                    f"em:ec:{item_id}:{candidate_index}:{preview.item_version}:{preview.combat_configuration_version}:{token}",
                )
            ]
        )
    else:
        parts.append(_reason(preview))
    rows.append([_button("↩️ Retornar", f"em:e:{item_id}")])
    return _forge_screen(_html(*parts), rows)


def render_elevation(preview: Any) -> Screen:
    from asterion.bot.item_lines import rarity_emoji

    item, details = preview.item, preview.details
    parts = [
        f"<b>{escape(ELEVATE_TITLE)}</b>",
        f"<i>{escape(ELEVATE_TEXT)}</i>",
        _forge_item_block(item, enhancement=True),
    ]
    if details:
        target = details["target_rarity"]
        change = [
            _field("📈", "Nível", item.item_level),
            _field(rarity_emoji(target), "Raridade", f"{item.rarity} → {target}"),
        ]
        if extra := details["new_secondary"]:
            change.append(_effect_line(extra["attribute"], extra["value"]))
        change.append(
            _field(
                "🛠️", "Ofício",
                f"{profession_name(details['profession_id'])} Nv.{details['required_level']}",
            )
        )
        parts.append("\n".join(change))
        parts.append(
            _materials_block(
                [
                    _material_row(row["name"], row["owned"], row["required"])
                    for row in details["ingredients"]
                ],
                details,
            )
        )
    rows = []
    # Faltando algo o botão continua: o motivo aparece num pop-up ao tocar.
    popup = preview.reason in {"MATERIALS", "CROWNS", "PROFESSION_LEVEL"}
    if details and (preview.available or popup):
        rows.append(
            [
                _button(
                    "🌟 Elevar",
                    f"em:vc:{item.item_instance_id.hex}:{_base36(preview.item_version)}:"
                    f"{_base36(preview.combat_configuration_version)}:{details['token']}",
                )
            ]
        )
    else:
        parts.append(_reason(preview))
    rows.append([_button("↩️ Retornar", "forge:l:v:0")])
    return _forge_screen(_html(*parts), rows)


def render_passive_choice(item: Any, combat_configuration_version: int) -> Screen:
    from asterion.domain.item_passives import PASSIVE_BY_ID

    token = item.item_instance_id.hex
    options = [PASSIVE_BY_ID[passive_id] for passive_id in item.passive_options]
    parts = [
        f"<b>{escape(MASTERY_TITLE)}</b>",
        f"<i>{escape(MASTERY_TEXT)}</i>",
        _forge_item_block(item),
        *(
            f"🌟 <b>{escape(option.name)}</b>\n{escape(option.describe(item.rarity))}"
            for option in options
        ),
    ]
    rows = [
        [
            _button(
                f"🌟 {option.name}",
                f"em:pc:{token}:{index}:{item.item_version}:{combat_configuration_version}",
            )
        ]
        for index, option in enumerate(options)
    ]
    rows.append([_button("↩️ Retornar", f"eq:v:{token}")])
    return _forge_screen(_html(*parts), rows)



def render_reroll_choices(
    item: Any, combat_configuration_version: int, costs: tuple[int, int] | None = None
) -> Screen:
    """``costs`` são as Coroas que o personagem tem e as que o Reroll cobra."""
    from asterion.bot.item_lines import COMPONENT_STATS

    item_id = item.item_instance_id.hex
    parts = [
        "🎲 <b>Reroll de Secundário</b>",
        "<i>Troque um atributo secundário da peça por outro compatível, pagando em Coroas.</i>",
        _forge_item_block(item, enhancement=True),
        None
        if item.secondaries
        else "<i>Esta peça não tem atributo secundário. Escolha outra, ou eleve a raridade "
        "dela para ganhar um.</i>",
    ]
    if item.secondaries and costs:
        parts.append(f"🪙 <code>Coroas · {costs[0]}/{costs[1]}</code>")
    rows = []
    for index, (name, value) in enumerate(item.secondaries):
        emoji, label = COMPONENT_STATS.get(name, ("✨", name))
        suffix = "" if name in POINT_ATTRIBUTES else "%"
        rows.append(
            [
                _button(
                    f"{emoji} {label} +{value}{suffix}",
                    f"em:lp:{item_id}:{index}:{item.item_version}:{combat_configuration_version}",
                )
            ]
        )
    rows.append([_button("↩️ Retornar", "forge:l:l:0")])
    return _forge_screen(_html(*parts), rows)


def render_reroll_preview(preview: Any, *, index: int) -> Screen:
    from asterion.bot.item_lines import COMPONENT_STATS

    item_id = preview.item.item_instance_id.hex
    details = preview.details
    current = _value(details, "current")
    name = str(_value(current, "attribute", ""))
    emoji, label = COMPONENT_STATS.get(name, ("✨", name))
    suffix = "" if name in POINT_ATTRIBUTES else "%"
    coins = f"{_value(details, 'crowns_owned', 0)}/{_value(details, 'crown_cost', 0)}"
    parts = [
        "🎲 <b>Confirmar Reroll</b>",
        "<i>O atributo abaixo será trocado por outro compatível, sorteado.</i>",
        _forge_item_block(preview.item, enhancement=True),
        _paren(emoji, label, f"+{_value(current, 'value', '')}{suffix}"),
        f"🪙 <code>Coroas · {coins}</code>",
    ]
    rows = []
    if preview.available or preview.reason == "CROWNS":
        rows.append(
            [
                _button(
                    "🎲 Confirmar Reroll",
                    f"em:lc:{item_id}:{index}:{preview.item_version}:{preview.combat_configuration_version}",
                )
            ]
        )
    else:
        parts.append(_reason(preview))
    rows.append([_button("↩️ Retornar", f"em:l:{item_id}")])
    return _forge_screen(_html(*parts), rows)


def render_dismantle_preview(preview: Any, *, reinforced: bool = False) -> Screen:
    item_id = preview.item.item_instance_id.hex
    materials = "\n".join(
        f"{material_emoji(_label(material))} "
        f"<code>{_amount(_value(material, 'quantity', 0))} {_label(material)}</code>"
        + (" (🔗)" if _value(material, "bound", False) else "")
        for material in _value(preview.details, "materials", ())
    )
    bound = any(
        _value(material, "bound", False) for material in _value(preview.details, "materials", ())
    )
    block = _forge_item_block(preview.item)
    if bound:
        block += "\n🔗 <code>Vinculado</code>"
    parts = [
        f"<b>{escape(DISMANTLE_TITLE)}</b>",
        f"<i>{escape(DISMANTLE_TEXT)}</i>",
        block,
        "🎁 <b>Materiais Recuperados</b>\n\n" + materials,
    ]
    if bound:
        parts.append("<i>Itens vinculados geram materiais vinculados.</i>")
    needs_mythic = bool(_value(preview.details, "needs_mythic_confirmation", False))
    if needs_mythic:
        parts.append("⚠️ Equipamento Mítico · Confirmação reforçada")
    warning = DISMANTLE_WARNING
    if preview.reason == "EQUIPPED":
        warning += " A peça está equipada. Desequipe para poder desmontar."
    parts.append(f"<i>{escape(warning)}</i>")
    rows = []
    if preview.available:
        if needs_mythic and not reinforced:
            rows.append(
                [
                    _button(
                        "🔧 Desmontar",
                        f"em:dm:{item_id}:{preview.item_version}:{preview.combat_configuration_version}",
                    )
                ]
            )
        else:
            rows.append(
                [
                    _button(
                        "🔧 Desmontar",
                        f"em:dc:{item_id}:{preview.item_version}:{preview.combat_configuration_version}:{int(needs_mythic)}",
                    )
                ]
            )
    elif preview.reason == "EQUIPPED":
        rows.append(
            [
                _button(
                    "📤 Desequipar",
                    f"em:du:{item_id}:{preview.item_version}:{preview.combat_configuration_version}",
                )
            ]
        )
    else:
        parts.append(_reason(preview))
    rows.append([_button("↩️ Retornar", "forge:l:d:0")])
    return _forge_screen(_html(*parts), rows)
