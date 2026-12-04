"""Telegram presentation for public Crafting Services (GDD v1.6.0 §27.3).

Services live inside the artisan's Personal Shop: there is no global directory
or search. Buttons carry packed ids, never authority; CraftServiceService
revalidates owner, revision, price, Ofício and materials on every click.
"""

from __future__ import annotations

import math
import re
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
from asterion.domain.craft_services import SERVICE_SLOTS
from asterion.domain.item_names import material_emoji
from asterion.domain.professions import PROFESSION_BY_ID, PROFESSION_IDS, RECIPE_DEFINITIONS

IMAGE_KEY = "market"
_REF = re.compile(r"\nRef: (svc:[\w:-]+)$")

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
    "inventory_full": "Seu Inventário não tem espaço para o resultado.",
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


def with_ref(text: str, ref: str) -> str:
    return f"{text}\n\nRef: {ref}"


def parse_ref(text: str | None) -> tuple[str, ...] | None:
    match = _REF.search(text or "")
    return None if match is None else tuple(match.group(1).split(":"))


def _button(text: str, data: str) -> InlineKeyboardButton:
    assert len(data.encode("utf-8")) <= 64, data
    return InlineKeyboardButton(text=text, callback_data=data)


def _keyboard(*rows: Sequence[InlineKeyboardButton]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[list(row) for row in rows])


def _crowns(value: int) -> str:
    text = f"{value:,}".replace(",", ".")
    return f"{text} Coroa" if value == 1 else f"{text} Coroas"


def _when(moment: datetime) -> str:
    return moment.strftime("%d/%m %H:%M UTC")


def _offer_line(row: OfferView) -> str:
    suffix = "" if row.suspended_reason is None else " · ⏸ Suspenso"
    return f"{row.title} · {_crowns(row.price)}{suffix}"


SERVICE_KINDS = {
    "enchantment": ("✨", "Encantamento"),
    "equipment": ("⚒️", "Equipamento"),
    "rune": ("🔮", "Runa"),
    "consumable": ("🧪", "Consumível"),
}
SERVICES_TEXT = (
    "Ofereça Serviços de Ofício através da sua Loja. Cada oferta apresenta o resultado e o "
    "preço cobrado pelo trabalho. O cliente fornece os materiais e o pagamento no momento da "
    "contratação, enquanto o sistema valida novamente o Ofício, a Receita, o nível, os "
    "materiais e o preço antes da execução."
)
EDIT_SERVICE_TEXT = (
    "Esta oferta está ativa na sua Loja. Enquanto permanecer válida, você pode alterar seu "
    "preço. Uma alteração de preço atualiza os termos da oferta e invalida qualquer "
    "visualização ou confirmação baseada no preço anterior."
)


def service_emoji(row: OfferView) -> str:
    kind = row.recipe.output_kind if row.recipe is not None else ""
    return SERVICE_KINDS.get(kind, ("🛠️", ""))[0]


def service_kind_label(row: OfferView) -> str:
    kind = row.recipe.output_kind if row.recipe is not None else ""
    return SERVICE_KINDS.get(kind, ("🛠️", "Serviço"))[1]


def days_left(moment: datetime) -> str:
    """``7 Dias``: dias restantes, arredondados para cima (mínimo 1)."""
    seconds = (moment - datetime.now(moment.tzinfo)).total_seconds()
    days = max(1, math.ceil(seconds / 86400))
    return f"{days} Dia" if days == 1 else f"{days} Dias"


def service_block(row: OfferView) -> str:
    """Bloco de uma oferta de Serviço, sem linhas vazias internas (MD §5 e §6)."""
    kind = row.recipe.output_kind if row.recipe is not None else ""
    label = SERVICE_KINDS.get(kind, ("🛠️", "Serviço"))[1]
    return "\n".join(
        (
            f"{service_emoji(row)} {row.title} · {label}",
            f"🪙 Preço · {_crowns(row.price)}",
            f"⏳ Duração · {days_left(row.expires_at)}",
        )
    )


def recipe_token(row: OfferableRecipe | OrderPreview) -> int:
    return RECIPE_DEFINITIONS.index(row.recipe)


def render_my_services(view: MyServicesView, notice: str | None = None) -> Screen:
    """Serviços Pessoais (MD §5): ofertas ativas, uma por botão, e a gestão da oferta."""
    parts = [
        escape(notice) if notice else None,
        "<b>🛠️ Serviços Pessoais</b>",
        f"<i>{escape(SERVICES_TEXT)}</i>",
        f"📄 <b>Ofertas Ativas</b> · <code>{len(view.offers)}/{SERVICE_SLOTS}</code>",
    ]
    if view.offers:
        parts.append(
            "\n\n".join(
                escape(service_block(row))
                + ("" if row.suspended_reason is None else "\n⏸ Suspenso")
                for row in view.offers
            )
        )
    else:
        parts.append("Nenhum Serviço ativo.")
    rows = [
        [_button(f"{service_emoji(row)} {row.title}", f"svc:own:{pack(row.offer_id)}")]
        for row in view.offers
    ]
    rows += [
        [_button(f"↻ Republicar {row.title}", f"svc:rep:{pack(row.offer_id)}")]
        for row in view.expired
    ]
    if len(view.offers) < SERVICE_SLOTS and view.professions:
        rows.append([_button("➕ Oferecer Serviço", "svc:new")])
    rows.append([_button("↩️ Retornar", "mkt:mine")])
    return Screen(
        "\n\n".join(part for part in parts if part),
        IMAGE_KEY,
        _keyboard(*rows),
        "HTML",
    )


def render_pick_profession(view: MyServicesView) -> Screen:
    rows = [
        [
            _button(
                f"{PROFESSION_BY_ID[item].emoji} {PROFESSION_BY_ID[item].name}",
                f"svc:prof:{PROFESSION_IDS.index(item)}",
            )
        ]
        for item in view.professions
    ]
    rows.append([_button("← Meus Serviços", "svc:mine")])
    return Screen("🛠️ Oferecer Serviço\n\nEscolha o Ofício.", IMAGE_KEY, _keyboard(*rows))


def render_offerable(profession_id: str, recipes: Sequence[OfferableRecipe]) -> Screen:
    profession = PROFESSION_BY_ID[profession_id]
    lines = [f"🛠️ {profession.name} · Receitas", ""]
    rows = []
    for row in recipes:
        if row.reason is None:
            rows.append([_button(row.recipe.name, f"svc:rec:{recipe_token(row)}")])
    hidden = sum(1 for row in recipes if row.reason is not None)
    lines.append("Escolha a Receita." if rows else "Nenhuma Receita disponível no seu nível.")
    if hidden:
        lines.append(f"{hidden} Receita(s) acima do seu nível de Ofício não aparecem.")
    rows.append([_button("← Ofícios", "svc:new")])
    return Screen("\n".join(lines), IMAGE_KEY, _keyboard(*rows))


def price_prompt(recipe_index: int) -> str:
    name = RECIPE_DEFINITIONS[recipe_index].name
    return with_ref(
        f"Oferecer {name} como Serviço. Envie o preço em Coroas (sem contar a taxa da Receita, "
        "que o cliente paga à parte).",
        f"svc:create:{recipe_index}",
    )


def edit_price_prompt(row: OfferView) -> str:
    return with_ref(
        f"Envie o novo preço de {row.title} em Coroas. Pedidos abertos com o preço antigo "
        "precisarão ser refeitos.",
        f"svc:price:{pack(row.offer_id)}",
    )


def render_price_request(
    recipe_index: int | None = None,
    row: OfferView | None = None,
    *,
    error: str | None = None,
) -> Screen:
    """Pede o preço do Serviço na própria tela: o valor digitado no chat edita esta mensagem."""
    if row is not None:
        title = "✏️ <b>Editar Preço</b>"
        body = (
            f"Novo preço de {escape(row.title)}. Pedidos abertos com o preço antigo precisarão "
            "ser refeitos."
        )
        back = f"svc:own:{pack(row.offer_id)}"
    else:
        recipe = RECIPE_DEFINITIONS[recipe_index]
        title = "🛠️ <b>Oferecer Serviço</b>"
        body = (
            f"Oferecer {escape(recipe.name)} como Serviço. A taxa da Receita não entra neste "
            "preço: o cliente paga à parte."
        )
        back = f"svc:prof:{PROFESSION_IDS.index(recipe.profession_id)}"
    parts = [title, f"<i>{body}</i>"]
    if error:
        parts.append(f"⚠️ {escape(error)}")
    parts.append("✏️ Envie no chat o preço em Coroas.")
    return Screen(
        "\n\n".join(parts),
        IMAGE_KEY,
        _keyboard([_button("↩️ Retornar", back)]),
        "HTML",
    )


def render_own_offer(row: OfferView) -> Screen:
    """Editar Serviço (MD §6)."""
    token = pack(row.offer_id)
    parts = [
        "<b>✨ Editar Serviço</b>",
        f"<i>{escape(EDIT_SERVICE_TEXT)}</i>",
        escape(service_block(row)),
    ]
    if row.suspended_reason is not None:
        reason = _SUSPENDED.get(row.suspended_reason, row.suspended_reason)
        parts.append(
            f"⏸ Suspenso · {escape(reason)}. Clientes não o veem até você voltar a atender."
        )
    return Screen(
        "\n\n".join(parts),
        IMAGE_KEY,
        _keyboard(
            [_button("✏️ Alterar Preço", f"svc:eprice:{token}")],
            [_button("❌ Remover Serviço", f"svc:x:{token}")],
            [_button("↩️ Retornar", "svc:mine")],
        ),
        "HTML",
    )


def render_confirm_cancel(row: OfferView) -> Screen:
    token = pack(row.offer_id)
    return Screen(
        f"Cancelar o Serviço {row.title}? Para mudar a Receita, cancele e crie outro.",
        IMAGE_KEY,
        _keyboard(
            [_button("Cancelar Serviço", f"svc:xok:{token}")],
            [_button("Voltar", f"svc:own:{token}")],
        ),
    )


def render_shop_services(view: ShopServicesView, notice: str | None = None) -> Screen:
    lines = [f"🛠️ Serviços · {view.shop_name}", ""]
    if view.offers:
        lines.append("Você traz os materiais; o artesão executa a Receita para você.")
    else:
        lines.append("Esta Loja não tem Serviços disponíveis no momento.")
    if notice:
        lines = [notice, "", *lines]
    rows = [
        [_button(_offer_line(row), f"svc:o:{pack(row.offer_id)}")]
        for row in view.offers
        if not view.is_owner
    ]
    rows.append([_button("← Mercado", "mkt:root")])
    return Screen("\n".join(lines), IMAGE_KEY, _keyboard(*rows))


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
        f"{material_emoji(item.name)} <b>{escape(item.name)}</b> · <code>×{item.required}</code>"
        for item in preview.ingredients
    )
    back = f"svc:shop:{pack(preview.shop_id)}" if preview.shop_id else "mkt:root"
    return Screen(
        "\n\n".join(
            (
                "<b>✨ Contratar Serviço</b>",
                f"<i>{escape(HIRE_TEXT)}</i>",
                f"{provider}\n{craft}",
                "\n".join(offer),
                f"📦 <b>Materiais Necessários</b>\n\n{materials}",
            )
        ),
        IMAGE_KEY,
        _keyboard(
            [_button("✅ Contratar", f"svc:cf:{pack(preview.order_id)}")],
            [_button("↩️ Retornar", back)],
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
    return Screen("\n".join(lines), IMAGE_KEY, _keyboard([_button("← Mercado", "mkt:root")]))


def service_notice(result: OrderResult) -> str:
    return (
        f"🛠️ Serviço executado na sua Loja: {result.title} para {result.client_name}.\n"
        f"Recebido · {_crowns(result.net)} (taxa {_crowns(result.fee)})"
    )
