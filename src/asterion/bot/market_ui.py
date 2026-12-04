"""Telegram presentation for Mercado, Loja Pessoal and Negociação (GDD v1.6.0 §28, §29).

Buttons carry packed ids and terms, never authority: the services revalidate
owner, server, price and state in their own transaction on every click.
Free-text prompts end in a "Ref:" line so a reply finds its action again.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from datetime import datetime
from html import escape
from uuid import UUID

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.craft_services import OfferView
from asterion.application.item_escrow import NegotiableEntry
from asterion.application.market import (
    ListingView,
    Promotion,
    PurchasePreview,
    PurchaseResult,
    ShopView,
)
from asterion.application.trades import TradeItemView, TradeView
from asterion.bot.craft_service_ui import days_left, service_emoji, service_kind_label
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import pack
from asterion.bot.item_lines import rarity_emoji, stat_parts
from asterion.domain.craft_services import SERVICE_SLOTS
from asterion.domain.item_names import consumable_emoji, material_emoji
from asterion.domain.market import (
    SHOP_DESCRIPTION_MAX,
    SHOP_NAME_MAX,
)

IMAGE_KEY = "market"
PAGE_SIZE = 8
KIND_CODES = {"equipment": "e", "material": "m", "consumable": "c", "rune": "r"}
KIND_BY_CODE = {code: kind for kind, code in KIND_CODES.items()}
KIND_LABELS = (
    ("equipment", "Equipamentos"),
    ("material", "Materiais"),
    ("consumable", "Consumíveis"),
    ("rune", "Runas"),
)

_REF = re.compile(r"\nRef: ((?:mkt|trd):[\w:-]+)$")

ERROR_MESSAGES = {
    "character_missing": "Crie um personagem antes de abrir o Mercado.",
    "market_locked": "O Mercado abre quando o Prólogo terminar.",
    "foreground_locked": "Termine a atividade em andamento antes de mexer nos itens.",
    "shop_unavailable": "Loja indisponível ou Código inválido. Confira e tente de novo.",
    "search_rate_limited": "Muitas buscas seguidas. Aguarde um pouco e tente de novo.",
    "listing_slots_full": "Sua Loja já tem 6 ofertas ativas.",
    "listing_unavailable": "Esta oferta não está mais disponível.",
    "not_listing_owner": "Esta oferta não é da sua Loja.",
    "own_listing": "Você não pode comprar a própria oferta.",
    "offer_updated": "A oferta mudou. Confira o valor atual antes de comprar.",
    "insufficient_quantity": "Não há quantidade suficiente nesta oferta.",
    "not_enough_crowns": "Você não tem Coroas suficientes.",
    "inventory_full": "Seu Inventário não tem espaço para este item.",
    "preview_expired": "Esta confirmação expirou. Abra a oferta de novo.",
    "purchase_unavailable": "Esta compra não está mais disponível.",
    "seller_wallet_limit": "A carteira do vendedor não pode receber este valor agora.",
    "mythic_confirmation_required": "Item Mítico precisa de confirmação extra.",
    "invalid_price": "O preço precisa ser de pelo menos 1 Coroa.",
    "price_out_of_range": "Esse valor não pode ser registrado.",
    "price_unchanged": "A oferta já tem esse preço.",
    "invalid_quantity": "Quantidade inválida.",
    "invalid_kind": "Tipo de item inválido.",
    "item_unavailable": "Este item não está mais disponível.",
    "item_equipped": "Desequipe o item antes de negociar.",
    "item_bound": "Item vinculado não pode ser negociado.",
    "item_locked": "Desbloqueie o item antes de negociar.",
    "item_component_bound": "Remova o componente vinculado antes de negociar.",
    "promotion_cooldown": "Você divulgou a Loja há pouco. A Recarga ainda não terminou.",
    "promotion_failed": "Não foi possível publicar agora. Tente de novo.",
    "name_empty": "O nome não pode ficar vazio.",
    "name_too_long": f"O nome pode ter até {SHOP_NAME_MAX} caracteres.",
    "description_empty": "A descrição não pode ficar vazia.",
    "description_too_long": f"A descrição pode ter até {SHOP_DESCRIPTION_MAX} caracteres.",
    "text_invalid_characters": "O texto tem caracteres não permitidos.",
    "text_links_forbidden": "Links e menções não são permitidos.",
    "text_imitates_system": "O texto não pode imitar mensagens do sistema.",
    "partner_unavailable": "Personagem não encontrado neste servidor.",
    "self_trade": "Você não pode trocar consigo mesmo.",
    "trade_busy": "Um dos personagens já está em outra Troca.",
    "trade_unavailable": "Esta Troca não está mais ativa.",
    "not_invited": "Este convite não é para você.",
    "not_a_party": "Você não participa desta Troca.",
    "trade_changed": "A Troca mudou. Confira os itens e confirme de novo.",
    "trade_empty": "Adicione ao menos um item antes de confirmar.",
    "waiting_partner": "Aguarde a confirmação do outro jogador.",
}
ERROR_FALLBACK = "Não foi possível concluir esta ação."


def error_text(code: str) -> str:
    return ERROR_MESSAGES.get(code, ERROR_FALLBACK)


def with_ref(text: str, ref: str) -> str:
    return f"{text}\n\nRef: {ref}"


def parse_ref(text: str | None) -> tuple[str, ...] | None:
    match = _REF.search(text or "")
    return None if match is None else tuple(match.group(1).split(":"))


def parse_whole(raw: str) -> int | None:
    cleaned = raw.strip().replace(".", "")
    if not cleaned.isascii() or not cleaned.isdigit() or len(cleaned) > 19:
        return None
    return int(cleaned)


def _button(text: str, data: str) -> InlineKeyboardButton:
    assert len(data.encode("utf-8")) <= 64, data
    return InlineKeyboardButton(text=text, callback_data=data)


def _keyboard(*rows: Sequence[InlineKeyboardButton]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[list(row) for row in rows])


def number(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _when(moment: datetime) -> str:
    return moment.strftime("%d/%m %H:%M UTC")


def _rarity(rarity: str | None) -> str:
    return f" · {rarity}" if rarity else ""


def _crowns(value: int) -> str:
    return f"{number(value)} Coroa" if value == 1 else f"{number(value)} Coroas"


def _offer_price(row: ListingView) -> str:
    if row.initial > 1:
        return f"{row.remaining}× · {_crowns(row.unit_price)} cada"
    return _crowns(row.unit_price)


MARKET_TEXT = (
    "O comércio de Asterion reúne lojas de outros aventureiros, trocas diretas e serviços "
    "para transformar recursos em novas possibilidades. Cada negociação acontece por conta "
    "e risco de quem decide fechar o negócio."
)
MARKET_HINT = (
    "Confira os itens, compare ofertas e mantenha seus recursos sob controle antes de "
    "confirmar qualquer transação."
)
# Emoji de cada tipo de oferta na vitrine.
KIND_EMOJI = {"equipment": "⚔️", "material": "🧱", "consumable": "🧪", "rune": "🔮"}


def _b(text: str) -> str:
    return f"<b>{escape(text)}</b>"


def _i(text: str) -> str:
    return f"<i>{escape(text)}</i>"


def _m(text: str) -> str:
    return f"<code>{escape(text)}</code>"


def _html(*parts: str | None) -> str:
    return "\n\n".join(part for part in parts if part)


def _showcase(shop: ShopView) -> str:
    if not shop.listings:
        return "📦 <b>Itens na Vitrine:</b>\n" + _m("➖ Vazio")
    lines = [
        f"{KIND_EMOJI.get(row.kind, '📦')} {_b(row.title)} · {_m('🪙 ' + _offer_price(row))}"
        for row in shop.listings
    ]
    return "\n".join(["📦 <b>Itens na Vitrine:</b>", *lines])


def render_root(trade: TradeView | None) -> Screen:
    """Menu do Mercado (decisão do autor 2026-11-26 §8.1)."""
    return Screen(
        _html("🏪 <b>Mercado</b>", _i(MARKET_TEXT), _i(MARKET_HINT)),
        "menu.mercado",
        _keyboard(
            # Decisão do autor 2026-11-29: Ofícios (agora com Edran) e Armazém (no
            # Inventário) saem do Mercado; os quatro serviços ficam um abaixo do outro.
            [_button("🔎 Lojas do Mercado", "mkt:search")],
            [_button("🏪 Loja Pessoal", "mkt:mine")],
            [_button("🤝 Negociação", "trd:root")],
            [_button("↩️ Retornar", "menu:back")],
        ),
        "HTML",
    )


def render_search_prompt(error: str | None = None) -> Screen:
    """Lojas do Mercado (§8.2). A busca segue o modelo oficial: o Código da Loja (GDD §28.4)."""
    return Screen(
        _html(
            "🔎 <b>Lojas do Mercado</b>",
            _i("Informe o código da loja que deseja visitar."),
            _i("O código será usado para localizar a loja de outro aventureiro."),
            escape(error) if error else None,
            "✏️ Digite o código da loja:",
        ),
        IMAGE_KEY,
        _keyboard([_button("↩️ Retornar", "mkt:root")]),
        "HTML",
    )


SHOP_TEXT = (
    "Esta é a sua Loja no Mercado. Aqui ficam reunidas as ofertas que você disponibilizou "
    "para outros aventureiros, incluindo itens e Serviços. As ofertas ativas aparecem "
    "diretamente na Loja, enquanto as opções de gerenciamento permitem criar, editar ou "
    "remover suas ofertas."
)
ADS_TEXT = (
    "Gerencie os itens atualmente à venda na sua Loja. Cada anúncio mantém sua própria "
    "quantidade, preço e validade. O preço pode ser alterado enquanto a oferta estiver "
    "ativa; para mudar a quantidade anunciada, é necessário remover o anúncio e criar outro."
)
NEW_LISTING_TEXT = (
    "Defina quanto do item você deseja colocar à venda e o preço cobrado pela unidade. O "
    "item e a quantidade selecionada serão reservados para a Loja quando o anúncio for "
    "confirmado."
)
LISTING_QUANTITY_PROMPT = "✏️ Envie no chat a quantidade desejada."
LISTING_PRICE_PROMPT = "✏️ Envie no chat o preço por unidade, em Coroas."
CONFIRM_LISTING_TEXT = (
    "Confira os termos da oferta antes de colocá-la à venda. Ao confirmar, a quantidade será "
    "reservada na sua Loja e o anúncio ficará ativo pelo período definido."
)
LISTING_VALIDITY = "7 Dias"
_ITEM_ICON = {"material": "🧱", "consumable": "🧪", "rune": "🔷"}


def _item_icon(row: ListingView) -> str:
    if row.kind == "material":
        return material_emoji(row.title)
    if row.kind == "consumable":
        return consumable_emoji(row.title)
    return rarity_emoji(row.rarity) if row.kind == "equipment" else _ITEM_ICON.get(row.kind, "📦")


def _entry_icon(entry: NegotiableEntry) -> str:
    if entry.kind == "equipment":
        return rarity_emoji(entry.rarity)
    if entry.kind == "material":
        return material_emoji(getattr(entry, "title", "") or "")
    if entry.kind == "consumable":
        return consumable_emoji(getattr(entry, "title", "") or "")
    return _ITEM_ICON.get(entry.kind, "📦")


def _days(moment: datetime) -> str:
    return days_left(moment)


def listing_block(row: ListingView, *, formatted: bool = True) -> str:
    """Bloco de um anúncio, sem linhas vazias internas (MD §1, §4 formatados; §2, §3 planos)."""

    def field(emoji: str, label: str, value: str) -> str:
        if formatted:
            return f"{emoji} <b>{escape(label)}</b> · <code>{escape(value)}</code>"
        return f"{emoji} {escape(label)} · {escape(value)}"

    title = f"{_item_icon(row)} " + (_b(row.title) if formatted else escape(row.title))
    lines = [title]
    if row.contribution is not None:
        for icon, label, value in stat_parts(row.contribution):
            lines.append(field(icon, label, value.lstrip("+")))
    lines += [
        field("📦", "Quantidade", str(row.remaining)),
        field("⏳", "Validade", _days(row.expires_at)),
        field("🪙", "Valor", _crowns(row.unit_price)),
    ]
    return "\n".join(lines)


def render_my_shop(
    shop: ShopView, services: Sequence[OfferView] = (), notice: str | None = None
) -> Screen:
    """Loja Pessoal (MD §1): código, vagas, ofertas ativas e gestão."""
    blocks = [listing_block(row) for row in shop.listings]
    blocks += [
        "\n".join(
            (
                f"{service_emoji(offer)} {_b(offer.title)} · "
                f"{_m(service_kind_label(offer))}",
                f"🪙 {_b('Valor')} · {_m(_crowns(offer.price))}",
            )
        )
        for offer in services
    ]
    return Screen(
        _html(
            escape(notice) if notice else None,
            "🏪 <b>Loja Pessoal</b>",
            _i(SHOP_TEXT),
            "\n".join(
                (
                    f"🏷️ {_b('Código')} · {_m(shop.code)}",
                    f"📦 {_b('Itens')} · {_m(f'{len(shop.listings)}/{shop.listing_slots}')}",
                    f"🛠️ {_b('Serviços')} · {_m(f'{len(services)}/{SERVICE_SLOTS}')}",
                )
            ),
            "\n\n".join(blocks) if blocks else None,
        ),
        "menu.loja_pessoal",
        _keyboard(
            [_button("➕ Vender", "mkt:add"), _button("🛠️ Serviços", "svc:mine")],
            [_button("📋 Anúncios", "mkt:ads"), _button("📣 Divulgar", "mkt:promote")],
            [_button("↩️ Retornar", "mkt:root")],
        ),
        "HTML",
    )


def render_public_shop(shop: ShopView, notice: str | None = None) -> Screen:
    """Loja de outro aventureiro (§8.3)."""
    rows = [
        [_button(f"{KIND_EMOJI.get(row.kind, '📦')} {row.title}", f"mkt:l:{pack(row.listing_id)}")]
        for row in shop.listings
    ]
    # GDD §27.3: Serviços públicos são acessados dentro da Loja Pessoal do artesão.
    rows.append([_button("🛠️ Serviços", f"svc:shop:{pack(shop.shop_id)}")])
    rows.append([_button("↩️ Retornar", "mkt:root")])
    return Screen(
        _html(
            escape(notice) if notice else None,
            f"🏪 {_b(shop.name)}",
            _i(
                "Uma banca organizada reúne equipamentos, materiais e outros itens deixados "
                "à venda por este aventureiro."
            ),
            _showcase(shop),
        ),
        IMAGE_KEY,
        _keyboard(*rows),
        "HTML",
    )


def render_my_ads(shop: ShopView) -> Screen:
    """Anúncios Pessoais (MD §4): os anúncios ativos, um botão por anúncio."""
    rows = [
        [_button(f"{_item_icon(row)} {row.title}", f"mkt:own:{pack(row.listing_id)}")]
        for row in shop.listings
    ]
    rows.append([_button("↩️ Retornar", "mkt:mine")])
    return Screen(
        _html(
            "📋 <b>Anúncios Pessoais</b>",
            _i(ADS_TEXT),
            f"📄 {_b('Página')} · {_m('1/1')}",
            "\n\n".join(listing_block(row) for row in shop.listings) or None,
        ),
        IMAGE_KEY,
        _keyboard(*rows),
        "HTML",
    )


def render_new_listing(
    kind: str,
    source_id: UUID,
    entry: NegotiableEntry,
    quantity: int | None = None,
    error: str | None = None,
) -> Screen:
    """Novo Anúncio (MD §2): o jogador digita a quantidade e depois o preço, na mesma tela.

    Não há botão de avançar: cada valor enviado no chat edita esta tela, e o Confirmar
    só aparece na tela seguinte (Confirmar Anúncio).
    """
    lines = [f"{_entry_icon(entry)} {escape(entry.title)}"]
    if entry.contribution is not None:
        for icon, label, value in stat_parts(entry.contribution):
            lines.append(f"{icon} {escape(label)} · {escape(value.lstrip('+'))}")
    if quantity is None:
        lines.append(f"📦 Disponível · {entry.quantity}")
        prompt = LISTING_QUANTITY_PROMPT
    else:
        lines.append(f"📦 Quantidade · {quantity}")
        prompt = LISTING_PRICE_PROMPT
    lines.append(f"⏳ Validade · {LISTING_VALIDITY}")
    return Screen(
        _html(
            "📋 <b>Novo Anúncio</b>",
            _i(NEW_LISTING_TEXT),
            "\n".join(lines),
            f"⚠️ {escape(error)}" if error else None,
            prompt,
        ),
        IMAGE_KEY,
        _keyboard([_button("↩️ Retornar", "mkt:add")]),
        "HTML",
    )


def render_confirm_listing(
    kind: str, source_id: UUID, entry: NegotiableEntry, quantity: int, price: int
) -> Screen:
    """Confirmar Anúncio (MD §3)."""
    lines = [f"{_entry_icon(entry)} {escape(entry.title)}"]
    if entry.contribution is not None:
        for icon, label, value in stat_parts(entry.contribution):
            lines.append(f"{icon} {escape(label)} · {escape(value.lstrip('+'))}")
    lines += [
        f"📦 Quantidade · {quantity}",
        f"⏳ Validade · {LISTING_VALIDITY}",
        f"🪙 Valor · {_crowns(price)}",
    ]
    data = f"mkt:lc:{KIND_CODES[kind]}:{pack(source_id)}:{quantity}:{price}"
    return Screen(
        _html("📋 <b>Confirmar Anúncio</b>", _i(CONFIRM_LISTING_TEXT), "\n".join(lines)),
        IMAGE_KEY,
        _keyboard(
            [_button("✅ Confirmar", data), _button("❌ Cancelar", "mkt:add")],
            [_button("↩️ Retornar", "mkt:add")],
        ),
        "HTML",
    )


def render_edit_shop(shop: ShopView) -> Screen:
    rows = [[_button("Editar Nome", "mkt:ename")]]
    if shop.has_custom_name:
        rows.append([_button("Remover Nome", "mkt:cname")])
    rows.append([_button("Editar Descrição", "mkt:edesc")])
    if shop.description:
        rows.append([_button("Remover Descrição", "mkt:cdesc")])
    rows.append([_button("← Loja Pessoal", "mkt:mine")])
    return Screen(
        f"✏️ Editar Loja\n\nNome · {shop.name}\n\nO Código da Loja nunca muda.",
        IMAGE_KEY,
        _keyboard(*rows),
    )


def render_kinds(prefix: str, title: str, back: str) -> Screen:
    rows = [[_button(label, f"{prefix}:src:{KIND_CODES[kind]}:0")] for kind, label in KIND_LABELS]
    rows.append([_button("← Voltar", back)])
    return Screen(f"{title}\n\nEscolha o tipo de item.", IMAGE_KEY, _keyboard(*rows))


def render_sources(
    prefix: str, kind: str, entries: Sequence[NegotiableEntry], page: int, back: str
) -> Screen:
    eligible = [entry for entry in entries if entry.eligible]
    hidden = len(entries) - len(eligible)
    start = max(page, 0) * PAGE_SIZE
    code = KIND_CODES[kind]
    rows = []
    for entry in eligible[start : start + PAGE_SIZE]:
        suffix = f" ×{entry.quantity}" if entry.quantity > 1 else ""
        rows.append(
            [
                _button(
                    f"{entry.title}{_rarity(entry.rarity)}{suffix}",
                    f"{prefix}:pick:{code}:{pack(entry.id)}:{entry.quantity}",
                )
            ]
        )
    nav = []
    if page > 0:
        nav.append(_button("‹", f"{prefix}:src:{code}:{page - 1}"))
    if start + PAGE_SIZE < len(eligible):
        nav.append(_button("›", f"{prefix}:src:{code}:{page + 1}"))
    if nav:
        rows.append(nav)
    rows.append([_button("← Voltar", back)])
    text = "Escolha o item." if eligible else "Nenhum item Negociável deste tipo no Inventário."
    if hidden:
        text += f"\n\n{hidden} item(ns) vinculado(s), equipado(s) ou travado(s) não aparecem."
    return Screen(text, IMAGE_KEY, _keyboard(*rows))


def quantity_prompt(kind: str, source_id: UUID, available: int) -> str:
    return with_ref(
        f"✏️ Envie no chat a quantidade desejada. Você tem {available}.",
        f"mkt:lqty:{KIND_CODES[kind]}:{pack(source_id)}:{available}",
    )


def price_prompt(kind: str, source_id: UUID, quantity: int) -> str:
    return with_ref(
        "✏️ Informe o preço por unidade.",
        f"mkt:lprice:{KIND_CODES[kind]}:{pack(source_id)}:{quantity}",
    )


def render_confirm_mythic_listing(kind: str, source_id: UUID, quantity: int, price: int) -> Screen:
    data = f"mkt:lm:{KIND_CODES[kind]}:{pack(source_id)}:{quantity}:{price}"
    return Screen(
        f"⚠️ Item Mítico\n\nConfirme que quer colocar este item à venda por {_crowns(price)}.",
        IMAGE_KEY,
        _keyboard([_button("Confirmar anúncio", data)], [_button("Cancelar", "mkt:mine")]),
    )


def render_own_listing(row: ListingView) -> Screen:
    token = pack(row.listing_id)
    return Screen(
        f"📦 {row.title}{_rarity(row.rarity)}\n\n{_offer_price(row)}\n"
        f"Expira em {_when(row.expires_at)}",
        IMAGE_KEY,
        _keyboard(
            [_button("Editar Preço", f"mkt:eprice:{token}")],
            [_button("Remover da Loja", f"mkt:rm:{token}")],
            [_button("← Loja Pessoal", "mkt:mine")],
        ),
    )


def render_confirm_remove(row: ListingView) -> Screen:
    token = pack(row.listing_id)
    return Screen(
        f"Remover {row.title} da Loja? {row.remaining}× voltam para você.",
        IMAGE_KEY,
        _keyboard(
            [_button("Remover", f"mkt:rmok:{token}")],
            [_button("Voltar", f"mkt:own:{token}")],
        ),
    )


def render_listing(row: ListingView, notice: str | None = None) -> Screen:
    head = f"{notice}\n\n" if notice else ""
    return Screen(
        f"{head}📦 {row.title}{_rarity(row.rarity)}\n\n{_offer_price(row)}\n"
        f"Expira em {_when(row.expires_at)}",
        IMAGE_KEY,
        _keyboard(
            [_button("Comprar", f"mkt:buy:{pack(row.listing_id)}:{row.remaining}")],
            [_button("← Mercado", "mkt:root")],
        ),
    )


def render_purchase_preview(preview: PurchasePreview) -> Screen:
    action = "mkt:cm" if preview.mythic else "mkt:cp"
    return Screen(
        f"🧾 Confirmar compra\n\n{preview.title} × {preview.quantity}\n"
        f"Preço por unidade · {_crowns(preview.unit_price)}\n"
        f"Total · {_crowns(preview.total)}\n\nSua carteira · {_crowns(preview.wallet)}",
        IMAGE_KEY,
        _keyboard(
            [_button("Confirmar compra", f"{action}:{pack(preview.purchase_id)}")],
            [_button("Cancelar", "mkt:root")],
        ),
    )


def render_confirm_mythic_purchase(purchase_id: UUID) -> Screen:
    return Screen(
        "⚠️ Item Mítico\n\nEsta é a confirmação final da compra.",
        IMAGE_KEY,
        _keyboard(
            [_button("Comprar item Mítico", f"mkt:cp2:{pack(purchase_id)}")],
            [_button("Cancelar", "mkt:root")],
        ),
    )


def render_purchase_done(result: PurchaseResult) -> Screen:
    return Screen(
        f"✅ Compra concluída\n\n{result.title} × {result.quantity}\n"
        f"Total pago · {_crowns(result.gross)}",
        IMAGE_KEY,
        _keyboard([_button("← Mercado", "mkt:root")]),
    )


def sale_notice(result: PurchaseResult) -> str:
    return (
        f"🪙 Venda na sua Loja: {result.title} × {result.quantity}.\n"
        f"Recebido · {_crowns(result.net)} (taxa {_crowns(result.fee)})"
    )


def promotion_text(promotion: Promotion) -> str:
    lines = [
        f"🛒 {promotion.shop_name}",
        f"De {promotion.owner_name}",
        f"Código · {promotion.code}",
        f"Ofertas disponíveis · {promotion.offers}",
    ]
    if promotion.summary:
        lines += ["", promotion.summary]
    return "\n".join(lines)


def promotion_keyboard(link: str | None) -> InlineKeyboardMarkup | None:
    if link is None:
        return None
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Abrir Loja", url=link)]]
    )


def render_promotion_copy(promotion: Promotion, link: str | None) -> Screen:
    body = promotion_text(promotion)
    if link:
        body += f"\n{link}"
    return Screen(
        f"Copie o texto abaixo e publique no tópico Mercado da Comunidade:\n\n{body}",
        IMAGE_KEY,
        _keyboard([_button("← Loja Pessoal", "mkt:mine")]),
    )


# ------------------------------------------------------------- Direct Trade


TRADE_START_TEXT = (
    "Escolha outro aventureiro para iniciar uma troca direta. Você poderá oferecer itens "
    "negociáveis e receber itens do outro jogador na mesma negociação. Coroas não fazem parte "
    "da Negociação; a operação é feita exclusivamente com itens elegíveis."
)
TRADE_START_PROMPT = (
    "✏️ Digite no chat o nome do jogador com quem deseja negociar. A negociação permanecerá "
    "disponível por 5 minutos. Após esse período, ela será encerrada automaticamente."
)
TRADE_TEXT = (
    "Escolha os itens que deseja oferecer e aguarde a proposta do outro aventureiro. A troca "
    "só será concluída quando os dois lados confirmarem a mesma proposta."
)


def _trade_side(character_class: str | None, tag: str | None, name: str) -> str:
    """``(EMOJI DA CLASSE) **[TAG] Nome**``; sem Guilda, só o nome."""
    from asterion.bot.world_ui import CLASS_EMOJI

    label = f"[{tag}] {name}" if tag else name
    emoji = CLASS_EMOJI.get(character_class or "")
    return f"{emoji} {_b(label)}" if emoji else _b(label)


def _trade_icon(item: TradeItemView) -> str:
    if item.kind == "equipment":
        return rarity_emoji(item.rarity)
    if item.kind in {"material", "consumable"}:
        name = getattr(item, "title", None) or getattr(item, "name", "") or ""
        return material_emoji(name) if item.kind == "material" else consumable_emoji(name)
    return _ITEM_ICON.get(item.kind, "📦")


def _trade_lines(items: Sequence[TradeItemView]) -> str:
    if not items:
        return "➖ Vazio"
    return "\n".join(
        f"{_trade_icon(item)} {_b(item.title)} · {_m(f'×{item.quantity}')}" for item in items
    )


def render_trade_start() -> Screen:
    """Negociação — Início (MD §8): o nome do jogador chega por texto, sem botão de convite."""
    return Screen(
        _html("🤝 <b>Negociação</b>", _i(TRADE_START_TEXT), TRADE_START_PROMPT),
        IMAGE_KEY,
        _keyboard([_button("↩️ Retornar", "mkt:root")]),
        "HTML",
    )


def render_trade(view: TradeView, notice: str | None = None) -> Screen:
    token = pack(view.trade_id)
    head = escape(notice) if notice else None
    if view.status == "invited" and not view.viewer_is_initiator:
        return Screen(
            _html(head, f"🤝 {_b(view.counterpart_name)} convidou você para uma Negociação."),
            IMAGE_KEY,
            _keyboard(
                [
                    _button("✅ Aceitar", f"trd:yes:{token}"),
                    _button("❌ Recusar", f"trd:no:{token}"),
                ],
                [_button("↩️ Retornar", "mkt:root")],
            ),
            "HTML",
        )
    if view.status == "invited":
        return Screen(
            _html(head, f"🤝 Aguardando {_b(view.counterpart_name)} aceitar a Troca."),
            IMAGE_KEY,
            _keyboard(
                [_button("❌ Cancelar", f"trd:x:{token}")],
                [_button("↩️ Retornar", f"trd:ret:{token}")],
            ),
            "HTML",
        )
    # A confirmação em duas etapas (domínio) continua; o botão segue até a última etapa.
    confirm = [_button("✅ Confirmar", f"trd:c:{token}:{view.revision}")]
    if view.my_steps >= view.steps_required:
        confirm = []
    rows = [
        [_button("➕ Adicionar", "trd:add"), _button("🔄 Atualizar", "trd:root")],
        [*confirm, _button("❌ Cancelar", f"trd:x:{token}")],
    ]
    if view.my_items:
        rows.insert(1, [_button("➖ Retirar", "trd:out")])
    rows.append([_button("↩️ Retornar", f"trd:ret:{token}")])
    return Screen(
        _html(
            head,
            "🤝 <b>Negociação</b>",
            _i(TRADE_TEXT),
            _trade_side(view.my_class, view.my_guild_tag, view.my_name)
            + "\n"
            + _trade_lines(view.my_items),
            _trade_side(view.counterpart_class, view.counterpart_guild_tag, view.counterpart_name)
            + "\n"
            + _trade_lines(view.their_items),
        ),
        IMAGE_KEY,
        _keyboard(*rows),
        "HTML",
    )


def render_trade_withdraw(view: TradeView) -> Screen:
    token = pack(view.trade_id)
    rows = [
        [
            _button(
                f"{item.title} × {item.quantity}",
                f"trd:rm:{token}:{pack(item.item_id)}",
            )
        ]
        for item in view.my_items
    ]
    rows.append([_button("↩️ Retornar", "trd:root")])
    return Screen("Qual item retirar da Troca?", IMAGE_KEY, _keyboard(*rows))


def render_trade_closed(text: str) -> Screen:
    return Screen(text, IMAGE_KEY, _keyboard([_button("↩️ Retornar", "mkt:root")]))


def trade_quantity_prompt(kind: str, source_id: UUID, available: int) -> str:
    return with_ref(
        f"Quantas unidades oferecer? Você tem {available}.",
        f"trd:qty:{KIND_CODES[kind]}:{pack(source_id)}:{available}",
    )
