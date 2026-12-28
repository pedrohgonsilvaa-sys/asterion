"""Telegram presentation for public Crafting Services (GDD v1.6.0 §27.3).

Services live inside the artisan's Personal Shop: there is no global directory
or search. Buttons carry packed ids, never authority; CraftServiceService
revalidates owner, revision, price, Ofício and materials on every click.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import datetime
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.craft_services import (
    MyServicesView,
    OfferableRecipe,
    OfferView,
    OrderPreview,
    OrderResult,
    ShopServicesView,
)
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import pack
from asterion.bot.item_lines import rarity_emoji, rarity_name
from asterion.bot.ui_format import (
    back_home,
    column,
    field,
    narrative,
    page_bounds,
    page_nav,
    roman,
)
from asterion.domain.craft_services import SERVICE_SLOTS
from asterion.domain.item_names import consumable_emoji, material_emoji
from asterion.domain.professions import (
    PROFESSION_BY_ID,
    PROFESSION_IDS,
    RECIPE_DEFINITIONS,
    RecipeDefinition,
)
from asterion.domain.region_passage import REGION_NAMES
from asterion.domain.weapon_metadata import weapon_definition, weapon_type_id_for_recipe

IMAGE_KEY = "menu.loja_pessoal"

ERROR_MESSAGES = {
    "character_missing": "Crie um personagem antes de abrir o Mercado.",
    "market_locked": "O Mercado abre quando o Prólogo terminar.",
    "foreground_locked": "Termine a atividade em andamento antes de pedir um Serviço.",
    "shop_unavailable": "Loja indisponível.",
    "unknown_profession": "Ofício desconhecido.",
    "recipe_unavailable": "Esta Receita não pode ser oferecida como Serviço.",
    "recipe_not_known": "Você não conhece esta Receita.",
    "profession_inactive": "Este Ofício não está ativo.",
    "profession_level": "Seu nível de Ofício não atende esta Receita.",
    "service_slots_full": f"Sua Loja já tem {SERVICE_SLOTS} Serviços ativos.",
    "offer_unavailable": "Este Serviço não está mais disponível.",
    "not_offer_owner": "Este Serviço não é da sua Loja.",
    "own_service": "Você não pode contratar o próprio Serviço. Use a Criação normal.",
    "artisan_unavailable": "O artesão não atende mais esta Receita agora.",
    "offer_updated": "O Serviço mudou. Confira o valor atual antes de pedir.",
    "order_stale": "Seus materiais mudaram. Abra o Serviço de novo.",
    "order_unavailable": "Este pedido não está mais disponível.",
    "preview_expired": "Esta confirmação expirou. Abra o Serviço de novo.",
    "not_enough_crowns": "Você não tem Coroas suficientes.",
    "artisan_wallet_limit": "A carteira do artesão não pode receber este valor agora.",
    "client_level": "Seu nível não atende o Grau desta Receita.",
    "materials": "Você não tem os materiais desta Receita.",
    "wrong_location": "Peça Serviços num local seguro de Criação.",
    "delivery_blocked": "Resolva suas Entregas Pendentes antes.",
    "inventory_full": "Sua bolsa não tem espaço para o resultado.",
    "invalid_price": "O preço precisa ser de pelo menos 1 Coroa.",
    "price_out_of_range": "Esse valor não pode ser registrado.",
    "price_unchanged": "O Serviço já tem esse preço.",
}
ERROR_FALLBACK = "Não foi possível concluir esta ação."

_SUSPENDED = {
    "recipe_changed": "Receita alterada por atualização",
    "recipe_not_known": "Receita desconhecida",
    "profession_inactive": "Ofício inativo",
    "profession_level": "Nível de Ofício insuficiente",
    "recipe_unavailable": "Receita indisponível",
}


def error_text(code: str) -> str:
    return ERROR_MESSAGES.get(code, ERROR_FALLBACK)


def _button(text: str, data: str) -> InlineKeyboardButton:
    assert len(data.encode("utf-8")) <= 64, data
    return InlineKeyboardButton(text=text, callback_data=data)


def _keyboard(*rows: Sequence[InlineKeyboardButton]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[list(row) for row in rows if row])


def _crowns(value: int) -> str:
    text = f"{value:,}".replace(",", ".")
    return f"{text} Coroa" if value == 1 else f"{text} Coroas"


def _html(*parts: str | None) -> str:
    return "\n\n".join(part for part in parts if part)


def _warning(text: str | None) -> str | None:
    return f"<i>{escape(text)}</i>" if text else None


SERVICE_KINDS = {
    "enchantment": ("✨", "Encantamento"),
    "equipment": ("⚒️", "Equipamento"),
    "rune": ("🔷", "Runa"),
    "consumable": ("🧪", "Consumível"),
}
SERVICES_TEXT = (
    "Aqui você vende o seu ofício, não os seus itens. O cliente traz os materiais e paga o seu "
    "preço; você executa a Receita sem sair do lugar e recebe as Coroas e a experiência do "
    "trabalho."
)
# v1.35: avisos de lista vazia em itálico e sem emoji.
NO_SERVICES = (
    "Você ainda não oferece nenhum Serviço. Escolha uma Receita que conhece e defina o preço "
    "do seu trabalho."
)
NO_SHOP_SERVICES = "Nenhum Serviço disponível nesta Loja."
OFFER_SERVICE_EMOJI = "📝"
PICK_PROFESSION_TEXT = (
    "Cada Ofício que você exerce pode render um Serviço. Escolha o Ofício do trabalho que vai "
    "oferecer: em seguida você verá as Receitas que já conhece e que o seu nível de Ofício "
    "permite fazer, e então define quanto cobra por elas."
)
OFFERABLE_TEXT = (
    "Escolha a Receita que vai oferecer. O cliente vê o mesmo item que você faria para si."
)
SET_PRICE_TEXT = (
    "Defina quanto cobra pelo seu trabalho. A taxa da Receita não entra neste preço: o cliente "
    "paga à parte."
)
EDIT_PRICE_TEXT = (
    "O novo preço vale na hora. Quem estava prestes a contratar pelo preço antigo precisa abrir "
    "o Serviço de novo."
)
PRICE_PROMPT = (
    "<i>Todo serviço precisa de um preço justo, que faça valer o trabalho sem afastar quem "
    "procura o seu ofício. Envie no chat o preço em Coroas que você deseja cobrar por este "
    "serviço, usando apenas números.</i>"
)
# Um só parágrafo, mais enxuto, no pedido de preço de um novo Serviço.
OFFER_PRICE_PROMPT = (
    "Defina quanto cobra pelo seu trabalho. A taxa da Receita não entra neste preço: o cliente "
    "paga à parte. Envie no chat o preço em Coroas que você deseja cobrar por este serviço, "
    "usando apenas números."
)
EDIT_PRICE_PROMPT = (
    "<i>O valor do seu trabalho pode mudar com o tempo. Envie no chat o novo preço em "
    "Coroas, usando apenas números, e ele passará a valer para os próximos clientes.</i>"
)
PUBLIC_SERVICES_TEXT = (
    "Você traz os materiais; o artesão executa a Receita para você e cobra pelo trabalho."
)


def recipe_emoji(recipe: RecipeDefinition | None, title: str = "") -> str:
    """Emoji do item da Receita: raridade; Consumível usa o emoji próprio."""
    if recipe is None:
        return "🛠️"
    if recipe.output_kind == "consumable":
        return consumable_emoji(recipe.output_name or title or recipe.name)
    if recipe.rarity:
        return rarity_emoji(recipe.rarity)
    return SERVICE_KINDS.get(recipe.output_kind, ("🛠️", ""))[0]


def recipe_type(recipe: RecipeDefinition | None) -> tuple[str, str]:
    """``(emoji, Tipo)``: forma da arma, parte do corpo da armadura ou tipo do item.

    v1.78: o emoji de Tipo é 🏷️, como na Loja, em Serviços e em todos os ofícios.
    """
    if recipe is None:
        return "🏷️", "Serviço"
    if recipe.output_kind == "equipment":
        weapon = weapon_definition(weapon_type_id_for_recipe(recipe.recipe_id))
        if weapon is not None:
            return "🏷️", weapon.form_label
        return "🏷️", recipe.output_slot or "Equipamento"
    return "🏷️", SERVICE_KINDS.get(recipe.output_kind, ("🛠️", "Serviço"))[1]


def service_emoji(row: OfferView) -> str:
    return recipe_emoji(row.recipe, row.title)


def _suspended_line(row: OfferView) -> str | None:
    if row.suspended_reason is None:
        return None
    reason = _SUSPENDED.get(row.suspended_reason, row.suspended_reason)
    return field("⏸️", "Suspenso", reason)


def service_block(row: OfferView, position: int | None = None) -> str:
    """Formato do Serviço (Fase C3 §10.4): item, Tipo, Preço e, se houver, Suspenso.

    ``position`` numera o Serviço na lista (``#1 ⚪️ **Nome**``), como o Inventário (v1.35).
    """
    type_emoji, type_label = recipe_type(row.recipe)
    number = f"#{position} " if position else ""
    lines = [
        f"{number}{service_emoji(row)} <b>{escape(row.title)}</b>",
        field(type_emoji, "Tipo", type_label),
        *_profession_lines(row.recipe),
        field("🪙", "Preço", _crowns(row.price)),
    ]
    if suspended := _suspended_line(row):
        lines.append(suspended)
    return "\n".join(lines)


def public_service_block(row: OfferView) -> str:
    """Serviço na Loja de outro aventureiro (Fase C3, alterações 2 §1)."""
    type_emoji, type_label = recipe_type(row.recipe)
    lines = [f"🛠️ <b>{escape(row.title)}</b>"]
    rarity = rarity_name(row.recipe.rarity) if row.recipe is not None else None
    if rarity:
        lines.append(field(rarity_emoji(rarity), "Raridade", rarity))
    lines += [
        field(type_emoji, "Tipo", type_label),
        *_profession_lines(row.recipe),
        field("🪙", "Preço", _crowns(row.price)),
    ]
    return "\n".join(lines)


def _profession_lines(recipe: RecipeDefinition | None) -> list[str]:
    """v1.47: ``📜 Ofício · Ferreiro``, para o cliente ver que o item é um Serviço."""
    if recipe is None or recipe.profession_id not in PROFESSION_BY_ID:
        return []
    return [field("📜", "Ofício", PROFESSION_BY_ID[recipe.profession_id].name)]


def days_left(moment: datetime) -> str:
    """``7 Dias``: dias restantes, arredondados para cima (mínimo 1)."""
    seconds = (moment - datetime.now(moment.tzinfo)).total_seconds()
    days = max(1, math.ceil(seconds / 86400))
    return f"{days} Dia" if days == 1 else f"{days} Dias"


def recipe_token(row: OfferableRecipe | OrderPreview) -> int:
    return RECIPE_DEFINITIONS.index(row.recipe)


def render_my_services(view: MyServicesView, notice: str | None = None) -> Screen:
    """Serviços (Fase C3 §10): uma linha ``[item] [✏️] [🚫]`` por Serviço."""
    rows = []
    for position, row in enumerate(view.offers, start=1):
        token = pack(row.offer_id)
        rows.append(
            [
                _button(f"#{position} {service_emoji(row)}", f"svc:own:{token}"),
                _button("✏️", f"svc:eprice:{token}"),
                _button("🚫", f"svc:x:{token}"),
            ]
        )
    rows += [
        [_button(f"🔁 Republicar {row.title}", f"svc:rep:{pack(row.offer_id)}")]
        for row in view.expired
    ]
    if len(view.offers) < SERVICE_SLOTS and view.professions:
        rows.append([_button(f"{OFFER_SERVICE_EMOJI} Oferecer Serviço", "svc:new")])
    blocks = "\n\n".join(
        service_block(row, position) for position, row in enumerate(view.offers, start=1)
    )
    return Screen(
        _html(
            "🛠️ <b>Serviços</b>",
            narrative(SERVICES_TEXT),
            field("🛠️", "Serviços", f"{len(view.offers)}/{SERVICE_SLOTS}"),
            blocks or narrative(NO_SERVICES),
            _warning(notice),
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home("mkt:mine")),
        "HTML",
    )


def render_pick_profession(view: MyServicesView) -> Screen:
    """Oferecer Serviço, escolha do Ofício (Fase C3 §10.1)."""
    buttons = [
        _button(
            f"{PROFESSION_BY_ID[item].emoji} {PROFESSION_BY_ID[item].name}",
            f"svc:prof:{PROFESSION_IDS.index(item)}",
        )
        for item in view.professions
    ]
    return Screen(
        _html("🛠️ <b>Serviços</b>", narrative(PICK_PROFESSION_TEXT)),
        IMAGE_KEY,
        _keyboard(*column(*buttons), *back_home("mkt:mine")),
        "HTML",
    )


OFFERABLE_PAGE_SIZE = 8


def _recipe_preview(recipe: RecipeDefinition) -> str:
    """Prévia da Receita na lista: nome, Tipo e Grau, como a lista de Receitas dos Ofícios."""
    from asterion.bot.professions_ui import recipe_level_line

    type_emoji, type_label = recipe_type(recipe)
    return "\n".join(
        (
            f"{recipe_emoji(recipe)} <b>{escape(recipe.output_name or recipe.name)}</b>",
            field(type_emoji, "Tipo", type_label),
            *([level] if (level := recipe_level_line(recipe)) else []),
            field("✨", "Grau", roman(recipe.grade)),
        )
    )


def render_offerable(
    profession_id: str,
    recipes: Sequence[OfferableRecipe],
    page: int = 0,
    grade: int = 0,
) -> Screen:
    """Tela do Ofício (Fase C3 §10.2): Receitas que podem virar Serviço, 8 por página (v1.35)."""
    profession = PROFESSION_BY_ID[profession_id]
    offerable = [row for row in recipes if row.reason is None]
    grades = sorted({row.recipe.grade for row in offerable})
    available = [row for row in offerable if not grade or row.recipe.grade == grade]
    available.sort(key=lambda row: row.recipe.grade)
    page, pages, start = page_bounds(len(available), page, OFFERABLE_PAGE_SIZE)
    visible = available[start : start + OFFERABLE_PAGE_SIZE]
    prof_index = PROFESSION_IDS.index(profession_id)
    rows = [
        [
            _button(
                f"{recipe_emoji(row.recipe)} {row.recipe.output_name or row.recipe.name}",
                f"svc:rec:{recipe_token(row)}",
            )
        ]
        for row in visible
    ]
    suffix = f":{grade}" if grade else ""
    rows.append(page_nav(page, pages, lambda target: f"svc:prof:{prof_index}:{target}{suffix}"))
    if len(grades) > 1:
        labels = tuple(REGION_NAMES.values())
        regions = [
            _button(f"🗺️ {labels[item - 1]}", f"svc:prof:{prof_index}:0:{item}")
            for item in grades
            if item != grade
        ]
        if grade:
            regions.append(_button("🗺️ Todas as Regiões", f"svc:prof:{prof_index}:0"))
        rows.extend(regions[start : start + 2] for start in range(0, len(regions), 2))
    if not available:
        listing = narrative("Nenhuma Receita disponível no seu nível de Ofício.")
    else:
        listing = "\n\n".join(_recipe_preview(row.recipe) for row in visible)
    return Screen(
        _html(
            f"{profession.emoji} <b>{escape(profession.name)}</b>",
            narrative(OFFERABLE_TEXT),
            field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None,
            listing,
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home("svc:new")),
        "HTML",
    )


def recipe_card(recipe: RecipeDefinition) -> list[str | None]:
    """Ficha do item da Receita no padrão da Mochila (v1.35): título, descrição em itálico e
    dados. Atributos numéricos não aparecem: nascem só quando o item é criado."""
    from asterion.bot.professions_ui import _own_description, recipe_level_line
    from asterion.bot.recipe_texts import RECIPE_TEXTS
    from asterion.domain.weapon_proficiency import weapon_proficiency_label

    description, _tipo = RECIPE_TEXTS.get(recipe.name, ("", ""))
    description = _own_description(recipe) or description
    level = recipe_level_line(recipe)
    facts = [*([level] if level else []), field("✨", "Grau", roman(recipe.grade))]
    if rarity := rarity_name(recipe.rarity):
        facts.append(field(rarity_emoji(rarity), "Raridade", rarity))
    facts.append(field("📦", "Quantidade", "1"))
    if recipe.output_kind == "equipment":
        weapon = weapon_definition(weapon_type_id_for_recipe(recipe.recipe_id))
        if weapon is not None:
            hands = {"1 mão": "1 Mão", "2 mãos": "2 Mãos"}.get(
                weapon.handedness_label, weapon.handedness_label
            )
            facts.append(field("✋", "Empunhadura", hands))
            if proficiency := weapon_proficiency_label(weapon):
                facts.append(field("🎓", "Proficiência", proficiency.split(" · ")[-1]))
    else:
        facts.append(field("🏷️", "Tipo", recipe_type(recipe)[1]))
    return [
        f"{recipe_emoji(recipe)} <b>{escape(recipe.output_name or recipe.name)}</b>",
        narrative(description) if description else None,
        "\n".join(facts),
    ]


def render_recipe_offer(recipe_index: int, *, error: str | None = None) -> Screen:
    """Receita escolhida: abre direto o preço (v1.35), com a ficha do item e as instruções
    em itálico. O erro de preço substitui o pedido."""
    recipe = RECIPE_DEFINITIONS[recipe_index]
    request = (
        (narrative(SET_PRICE_TEXT), _warning(error)) if error else (narrative(OFFER_PRICE_PROMPT),)
    )
    return Screen(
        _html(*recipe_card(recipe), *request),
        IMAGE_KEY,
        _keyboard(*back_home(f"svc:prof:{PROFESSION_IDS.index(recipe.profession_id)}")),
        "HTML",
    )


def render_price_request(
    recipe_index: int | None = None,
    row: OfferView | None = None,
    *,
    error: str | None = None,
) -> Screen:
    """Pede o preço na própria tela: Editar Preço (com ``row``) ou novo Serviço."""
    if row is None:
        return render_recipe_offer(recipe_index, error=error)
    return Screen(
        _html(
            "✏️ <b>Editar Preço</b>",
            narrative(EDIT_PRICE_TEXT),
            service_block(row),
            _warning(error) or EDIT_PRICE_PROMPT,
        ),
        IMAGE_KEY,
        _keyboard(*back_home("svc:mine")),
        "HTML",
    )


def render_own_offer(row: OfferView) -> Screen:
    """Detalhe de um Serviço seu: o mesmo bloco que o cliente vê."""
    return Screen(
        _html(
            f"🛠️ <b>{escape(row.title)}</b>",
            narrative(PUBLIC_SERVICES_TEXT),
            service_block(row),
        ),
        IMAGE_KEY,
        _keyboard(*back_home("svc:mine")),
        "HTML",
    )


def render_confirm_cancel(row: OfferView) -> Screen:
    """Remover Serviço: mesma forma do Remover Anúncio."""
    token = pack(row.offer_id)
    return Screen(
        _html(
            "🚫 <b>Remover Serviço</b>",
            service_block(row),
            "⚠️ Para mudar a Receita, remova o Serviço e ofereça outro.",
        ),
        IMAGE_KEY,
        _keyboard(
            [_button("✅ Remover", f"svc:xok:{token}"), _button("❌ Cancelar", "svc:mine")],
            *back_home("svc:mine"),
        ),
        "HTML",
    )


def render_shop_services(view: ShopServicesView, notice: str | None = None) -> Screen:
    """Serviços de outra Loja, visão do cliente (Fase C3 §11)."""
    offers = () if view.is_owner else view.offers
    rows = [
        [_button(f"{service_emoji(row)} {row.title}", f"svc:o:{pack(row.offer_id)}")]
        for row in offers
    ]
    blocks = "\n\n".join(service_block(row) for row in offers)
    return Screen(
        _html(
            f"🛠️ <b>Serviços · {escape(view.shop_name)}</b>",
            narrative(PUBLIC_SERVICES_TEXT),
            blocks or narrative(NO_SHOP_SERVICES),
            _warning(notice),
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home(f"mkt:shop:{pack(view.shop_id)}")),
        "HTML",
    )


HIRE_TEXT = (
    "Você está contratando um Serviço oferecido por outro aventureiro. Confira o prestador, o "
    "Ofício, o nível e os requisitos da oferta antes de confirmar. Os materiais e o pagamento "
    "serão validados novamente no momento da contratação."
)


def render_order_preview(preview: OrderPreview) -> Screen:
    """Contratar Serviço (MD §7): prestador, Ofício, oferta e materiais necessários."""
    from asterion.bot.world_ui import CLASS_EMOJI

    recipe = preview.recipe
    profession = PROFESSION_BY_ID[recipe.profession_id]
    kind_emoji, kind_label = SERVICE_KINDS.get(recipe.output_kind, ("🛠️", "Serviço"))
    name = (
        f"[{preview.artisan_guild_tag}] {preview.artisan_name}"
        if preview.artisan_guild_tag
        else preview.artisan_name
    )
    emoji = CLASS_EMOJI.get(preview.artisan_class or "")
    provider = f"{emoji} " if emoji else ""
    provider += f"<b>{escape(name)}</b> · <code>Prestador</code>"
    craft = f"{profession.emoji} <b>{escape(profession.name)}</b>"
    if preview.profession_level is not None:
        craft += f" · <code>Nv. {preview.profession_level}</code>"
    offer = [
        f"{kind_emoji} {escape(preview.title)} · {kind_label}",
        f"🪙 Preço · {_crowns(preview.price)}",
    ]
    if preview.offer_expires_at is not None:
        offer.append(f"⏳ Duração · {days_left(preview.offer_expires_at)}")
    materials = "\n\n".join(
        f"{material_emoji(item.name)} <b>{escape(item.name)}</b> · <code>{item.required}</code>"
        for item in preview.ingredients
    )
    back = f"mkt:shop:{pack(preview.shop_id)}" if preview.shop_id else "mkt:root"
    return Screen(
        "\n\n".join(
            (
                "✨ <b>Contratar Serviço</b>",
                f"<i>{escape(HIRE_TEXT)}</i>",
                f"{provider}\n{craft}",
                "\n".join(offer),
                f"📦 <b>Materiais Necessários</b>\n\n{materials}",
            )
        ),
        IMAGE_KEY,
        _keyboard(
            [_button("✅ Contratar", f"svc:cf:{pack(preview.order_id)}")],
            *back_home(back),
        ),
        "HTML",
    )


def render_order_done(result: OrderResult) -> Screen:
    lines = ["✅ Serviço concluído", "", result.title]
    if result.item_level is not None:
        lines.append(f"Nv.{result.item_level}")
    lines += [
        f"Total pago · {_crowns(result.price + result.recipe_cost)}",
        f"🎒 Destino · {result.delivery}",
    ]
    return Screen("\n".join(lines), IMAGE_KEY, _keyboard(*back_home("mkt:mine")))


def service_notice(result: OrderResult) -> str:
    return (
        f"🛠️ Serviço executado na sua Loja: {result.title} para {result.client_name}.\n"
        f"Recebido · {_crowns(result.net)} (taxa {_crowns(result.fee)})"
    )
