"""Telas dos Encontros do Desbravar. Os textos vêm do catálogo; aqui só há formatação."""

from __future__ import annotations

from dataclasses import dataclass
from html import escape

from asterion.application.encounters import EncounterView, Gains
from asterion.bot.asset_catalog import encounter_key, location_key
from asterion.bot.creation_ui import Screen
from asterion.bot.inventory_ui import marked_html
from asterion.bot.item_lines import consumable_level, level_line, rarity_emoji
from asterion.bot.ui_format import (
    back,
    blocks,
    button,
    column,
    field,
    home,
    keyboard,
    level_up_line,
    number,
    reward_line,
    rewards,
)
from asterion.domain import encounters as enc
from asterion.domain.consumables import CONSUMABLE_CATALOG
from asterion.domain.elixirs import ELIXIRS
from asterion.domain.encounters import EncounterError
from asterion.domain.engagement import material_name
from asterion.domain.item_descriptions import consumable_text
from asterion.domain.item_names import consumable_emoji, material_emoji, pluralize_item

BOUGHT = "Compra concluída."
STALE = "Esta cena já ficou para trás."
BUSY = "Termine o que está fazendo antes de escolher."
FAR_AWAY = "Esta cena ficou em outra Região."
NO_CROWNS = "Você não tem Coroas suficientes para isso."
MATERIALS_TEXT = (
    "Matéria bruta da Região, separada e amarrada para viagem. Serve aos Ofícios, e o que está "
    "à mostra é exatamente o que você leva."
)
CLOSED_TEXT = (
    "Ninguém abre antes de pagar. Pode guardar mais do que custa, menos do que promete ou algo "
    "que não gosta de ser incomodado. Depois de pago, não há troca."
)


def _body(lines, **values: str) -> list[str]:
    """Parágrafos da cena, com os marcadores ``{pista}``, ``{hp}`` e ``{coroas}`` trocados."""
    shown = []
    for kind, text in lines:
        for name, value in values.items():
            text = text.replace(f"{{{name}}}", value)
        text = escape(text, quote=False)
        shown.append(text if kind == "speech" else f"<i>{text}</i>")
    return shown


def _result_body(lines, gains: Gains | None) -> list[str]:
    """Texto do resultado; sem nada a perder, a frase final da perda não aparece."""
    if gains is None:
        return _body(lines)
    lines = [
        (kind, text.removesuffix(" Você perdeu {hp} de HP.") if not gains.hurt else text)
        for kind, text in lines
    ]
    lines = [
        (kind, text.removesuffix(" Você perdeu {coroas} Coroas.") if not gains.toll else text)
        for kind, text in lines
    ]
    return _body(lines, hp=number(gains.hurt), coroas=number(gains.toll))


def _item_name(kind: str, item_id: str) -> tuple[str, str]:
    """(emoji, nome) de um item do Encontro."""
    if kind == "consumable":
        name = CONSUMABLE_CATALOG[item_id].name
        return consumable_emoji(name), name
    name = material_name(item_id)
    return material_emoji(name, "📦"), name


def _item_line(kind: str, item_id: str, quantity: int) -> str:
    emoji, name = _item_name(kind, item_id)
    return reward_line(emoji, f"{quantity} {escape(pluralize_item(name, quantity))}")


def _gain_block(gains: Gains) -> str:
    won = []
    if gains.xp:
        won.append(reward_line("✨", f"{number(gains.xp)} XP"))
    if gains.crowns:
        won.append(reward_line("🪙", f"{number(gains.crowns)} Coroas"))
    won.extend(_item_line(*item) for item in gains.items)
    if gains.equipment:
        name, rarity = gains.equipment
        won.append(f"{rarity_emoji(rarity)} <code>{escape(name)}</code>")
    if gains.codex:
        won.append("📖 <code>Códice Atualizado</code>")
    if gains.level:
        won.append(level_up_line(gains.level))
    return rewards(won)


@dataclass(frozen=True, slots=True)
class _Ware:
    """Uma mercadoria da banca, no molde da loja dos NPCs."""

    emoji: str
    name: str
    stock: str
    price: int
    description: str
    level: str | None = None  # linha do Nível exigido
    contents: tuple[str, ...] = ()  # lote: um material por linha
    kind: str | None = None  # Tipo; a mercadoria fechada não revela o seu


def _wares(view: EncounterView) -> tuple[_Ware, ...]:
    data = enc.get(view.encounter)
    open_price, closed_price = view.prices
    kind, item_id, quantity = view.goods[0]
    emoji, name = _item_name(kind, item_id)
    stock = str(quantity)
    description, level, contents = MATERIALS_TEXT, None, ()
    ware_type = "Material"
    if kind == "consumable":
        ware_type = "Consumível"
        description = marked_html(consumable_text(item_id, marked=True))
        level = level_line(consumable_level(item_id), view.level)
    elif len(view.goods) > 1:
        emoji, name = "🧱", "Lote de Materiais"
        # Os dois materiais sorteados são diferentes: um de cada (iguais viram um item só).
        contents = tuple(
            reward_line(mark, escape(title))
            for mark, title in (_item_name(k, i) for k, i, _ in view.goods)
        )
    wares = (
        _Ware(emoji, name, stock, open_price, description, level, contents, ware_type),
        _Ware(data["options"][1].partition(" ")[0], data["closed"], "1", closed_price, CLOSED_TEXT),
    )
    if view.elixir is None:
        return wares
    elixir = ELIXIRS[view.elixir]
    return (
        *wares,
        _Ware(
            elixir.emoji,
            elixir.name,
            "1",
            elixir.price,
            marked_html(consumable_text(elixir.id, marked=True)),
            level_line(elixir.required_level, view.level),
            kind="Consumível",
        ),
    )


def _render_stall(view: EncounterView) -> Screen:
    """Banca do mercador: narração, Coroas, mercadorias e um botão para cada uma."""
    data = enc.get(view.encounter)
    truth = data["truths"][view.truth]
    wares = _wares(view)
    return _screen(
        view,
        blocks(
            _title(data),
            *_body(data["intro"], pista=truth["clue"]),
            field("👛", "Carteira", number(view.crowns)),
            *(
                "\n".join(
                    [
                        f"{ware.emoji} <b>{escape(ware.name)}</b>",
                        *([field("🏷️", "Tipo", ware.kind)] if ware.kind else []),
                        *([ware.level] if ware.level else []),
                        *ware.contents,
                        field("📦", "Quantidade", ware.stock),
                        field("🪙", "Preço", f"{number(ware.price)} Coroas"),
                    ]
                )
                for ware in wares
            ),
        ),
        *column(
            *(
                button(f"{ware.emoji} {ware.name}", f"enc:ware:{view.version}:{index}")
                for index, ware in enumerate(wares)
            ),
            button(data["options"][2], f"enc:pick:{view.version}:2"),
        ),
        home(),
    )


def render_ware(view: EncounterView, index: int) -> Screen:
    """Confirmação da compra, igual à da loja dos NPCs."""
    wares = _wares(view)
    if not 0 <= index < len(wares):
        raise EncounterError("stale")
    ware = wares[index]
    return _screen(
        view,
        blocks(
            "🧾 <b>Confirmar Compra</b>",
            f"<i>{ware.description}</i>",
            "\n".join(
                [
                    f"{ware.emoji} <b>{escape(ware.name)}</b>",
                    *([field("🏷️", "Tipo", ware.kind)] if ware.kind else []),
                    *([ware.level] if ware.level else []),
                    *ware.contents,
                    field("📦", "Quantidade", ware.stock),
                    # O preço é do lote inteiro: com mais de um item só o Total é honesto.
                    *(
                        [field("🪙", "Preço", f"{number(ware.price)} Coroas")]
                        if ware.stock == "1"
                        else []
                    ),
                    field("💰", "Total", f"{number(ware.price)} Coroas"),
                ]
            ),
            field("👛", "Carteira", f"{number(view.crowns)} Coroas"),
        ),
        [
            button(
                "✅ Confirmar",
                f"enc:elx:{view.version}" if index == 2 else f"enc:pick:{view.version}:{index}",
            ),
            button("❌ Cancelar", f"enc:stall:{view.version}"),
        ],
        back(f"enc:stall:{view.version}"),
        home(),
    )


def _title(data: dict) -> str:
    return f"{data['emoji']} <b>{escape(data['name'], quote=False)}</b>"


def _screen(view: EncounterView, text: str, *rows) -> Screen:
    return Screen(
        text,
        encounter_key(view.encounter),
        keyboard(*rows),
        "HTML",
        fallback_image_key=location_key(view.location),
        media_seed=view.seed,
    )


def render_encounter(view: EncounterView) -> Screen:
    data = enc.get(view.encounter)
    truth = data["truths"][view.truth]
    if view.choice is None:
        if view.prices:
            return _render_stall(view)
        rows = column(
            *(
                button(label, f"enc:pick:{view.version}:{index}")
                for index, label in enumerate(data["options"])
            )
        )
        return _screen(
            view, blocks(_title(data), *_body(data["intro"], pista=truth["clue"])), *rows
        )
    body = _result_body(truth["results"][view.choice]["text"], view.gains)
    if view.fight is not None:
        rows = [[button("⚔️ Lutar", f"enc:fight:{view.version}")]]
        return _screen(view, blocks(_title(data), *body), *rows)
    return _screen(
        view,
        blocks(
            _title(data),
            *body,
            _gain_block(view.gains),
        ),
        [button("⚔️ Desbravar", "tdo:explore")],
        [button("↩️ Retornar", "tdo:explore:back")],
        home(),
    )
