"""Telegram presentation for Mercado, Loja Pessoal and Negociação (GDD v1.6.0 §28, §29).

Buttons carry packed ids and terms, never authority: the services revalidate
owner, server, price and state in their own transaction on every click.
Free text (código, nome, preço, quantidade) é pedido na própria tela (Fase C3,
correção da Fase A): a resposta do jogador edita a mesma mensagem, sem ``Ref:``.
"""

from __future__ import annotations

from collections.abc import Sequence
from html import escape
from uuid import UUID

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.craft_services import OfferView
from asterion.application.inventory_capacity import capacity_label
from asterion.application.item_escrow import NegotiableEntry
from asterion.application.item_order import name_then_rarity_key
from asterion.application.market import (
    ListingView,
    PurchasePreview,
    PurchaseResult,
    ShopView,
)
from asterion.application.trades import TradeItemView, TradeView
from asterion.bot.craft_service_ui import public_service_block, service_block, service_emoji
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import pack
from asterion.bot.item_lines import rarity_emoji, stat_parts
from asterion.bot.ui_format import back_home, field, home, narrative, page_bounds, page_nav, roman
from asterion.domain.armor_proficiency import ARMOR_CLASS_LABELS
from asterion.domain.consumables import definition as consumable_definition
from asterion.domain.craft_services import SERVICE_SLOTS
from asterion.domain.equipment import EquipmentSlot, assignment_for_item_slot
from asterion.domain.equipment_stats import item_snapshot_from_persisted
from asterion.domain.item_descriptions import (
    EQUIPMENT_SLOT_DESCRIPTIONS,
    WEAPON_FORM_DESCRIPTIONS,
    consumable_origin,
    consumable_text,
    equipment_description,
    material_description,
    rune_description,
)
from asterion.domain.item_names import (
    consumable_emoji,
    is_enchantment_name,
    material_emoji,
    rune_emoji,
)
from asterion.domain.market import (
    LISTING_SLOTS,
    MARKET_FEE_PERCENT,
    SHOP_DESCRIPTION_MAX,
    SHOP_NAME_MAX,
)
from asterion.domain.recipe_items import is_recipe_item_title
from asterion.domain.weapon_metadata import (
    resolve_weapon_metadata,
    weapon_definition,
    weapon_type_id_for_reward_source,
)

IMAGE_KEY = "menu.loja_pessoal"
PAGE_SIZE = 8
KIND_CODES = {"equipment": "e", "material": "m", "consumable": "c", "rune": "r"}
KIND_BY_CODE = {code: kind for kind, code in KIND_CODES.items()}
# Filtro "Todos" da tela Vender / Adicionar à Troca (mesma ordem da Mochila).
ALL_CODE = "a"
FILTER_ORDER = ("equipment", "consumable", "material", "rune")
FILTER_BUTTONS = (
    (ALL_CODE, "📋 Todos"),
    ("e", "🛡️ Equipamentos"),
    ("c", "🧪 Consumíveis"),
    ("m", "🧱 Materiais"),
    ("r", "🔷 Runas"),
    ("n", "✨ Encantamentos"),
    ("x", "📖 Receitas"),
)
FILTER_LABELS = {
    ALL_CODE: "Todos",
    "e": "Equipamentos",
    "c": "Consumíveis",
    "m": "Materiais",
    "r": "Runas",
    "n": "Encantamentos",
    "x": "Receitas",
}
# Encantamentos e Receitas são guardados como Runas (mesmo ``kind``), com filtro próprio.
RUNE_SECTION_CODES = ("r", "n", "x")

ERROR_MESSAGES = {
    "character_missing": "Crie um personagem antes de abrir o Mercado.",
    "market_locked": "O Mercado abre quando o Prólogo terminar.",
    "foreground_locked": "Termine a atividade em andamento antes de mexer nos itens.",
    "shop_unavailable": "Loja indisponível ou código inválido. Confira e tente de novo.",
    "search_rate_limited": "Muitas buscas seguidas. Aguarde um pouco e tente de novo.",
    "listing_slots_full": f"Sua Loja já tem {LISTING_SLOTS} anúncios ativos.",
    "listing_unavailable": "Este anúncio não está mais disponível.",
    "not_listing_owner": "Este anúncio não é da sua Loja.",
    "own_listing": "Você não pode comprar o próprio anúncio.",
    "offer_updated": "O anúncio mudou. Confira o valor atual antes de comprar.",
    "insufficient_quantity": "Não há quantidade suficiente neste anúncio.",
    "not_enough_crowns": "Você não tem Coroas suficientes.",
    "inventory_full": "Sua bolsa não tem espaço para este item.",
    "preview_expired": "Esta confirmação expirou. Abra o anúncio de novo.",
    "purchase_unavailable": "Esta compra não está mais disponível.",
    "seller_wallet_limit": "A carteira do vendedor não pode receber este valor agora.",
    "mythic_confirmation_required": "Item Mítico precisa de confirmação extra.",
    "invalid_price": "O preço precisa ser de pelo menos 1 Coroa.",
    "price_out_of_range": "Esse valor não pode ser registrado.",
    "price_unchanged": "O anúncio já tem esse preço.",
    "invalid_quantity": "Quantidade inválida.",
    "quantity_unavailable": "Você não tem mais unidades deste item na bolsa.",
    "quantity_minimum": "O anúncio precisa de ao menos 1 unidade. Para tirar tudo, remova o item.",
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
    "self_trade": "Você não pode negociar consigo mesmo.",
    "trade_busy": "Um dos personagens já está em outra Negociação.",
    "trade_unavailable": "Esta Negociação não está mais ativa.",
    "not_invited": "Este convite não é para você.",
    "not_a_party": "Você não participa desta Negociação.",
    "trade_changed": "A Negociação mudou. Confira os itens e confirme de novo.",
    "trade_empty": "Adicione ao menos um item antes de confirmar.",
    "waiting_partner": "Aguarde a confirmação do outro jogador.",
    "no_space": "Uma das bolsas não tem espaço. Confirme de novo depois de liberar.",
}
ERROR_FALLBACK = "Não foi possível concluir esta ação."


def error_text(code: str) -> str:
    return ERROR_MESSAGES.get(code, ERROR_FALLBACK)


def parse_whole(raw: str) -> int | None:
    cleaned = raw.strip().replace(".", "")
    if not cleaned.isascii() or not cleaned.isdigit() or len(cleaned) > 19:
        return None
    return int(cleaned)


def _button(text: str, data: str) -> InlineKeyboardButton:
    assert len(data.encode("utf-8")) <= 64, data
    return InlineKeyboardButton(text=text, callback_data=data)


def _keyboard(*rows: Sequence[InlineKeyboardButton]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[list(row) for row in rows if row])


def number(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _crowns(value: int) -> str:
    return f"{number(value)} Coroa" if value == 1 else f"{number(value)} Coroas"


def _unit(value: int) -> str:
    return _crowns(value)


def _b(text: str) -> str:
    return f"<b>{escape(text)}</b>"


def _html(*parts: str | None) -> str:
    return "\n\n".join(part for part in parts if part)


def _warning(text: str | None) -> str | None:
    return f"<i>{escape(text)}</i>" if text else None


def item_icon(kind: str, title: str, rarity: str | None) -> str:
    """Emoji do item: raridade no Equipamento, emoji próprio no Material e no Consumível."""
    if kind == "equipment":
        return rarity_emoji(rarity)
    if kind == "material":
        return material_emoji(title)
    if kind == "consumable":
        return consumable_emoji(title)
    if kind == "rune":
        return rarity_emoji(rarity) if rarity else rune_emoji(title)  # v1.4
    return "📦"


def _listing_icon(row: ListingView) -> str:
    return item_icon(row.kind, row.title, row.rarity)


def _entry_icon(entry: NegotiableEntry) -> str:
    return item_icon(entry.kind, entry.title, entry.rarity)


def _stat_lines(contribution) -> list[str]:
    if contribution is None:
        return []
    parts = stat_parts(contribution)
    return [field(icon, label, value.lstrip("+")) for icon, label, value in parts]


def item_description(kind: str, title: str, snapshot: dict | None) -> str | None:
    """Descrição do item, a mesma da Mochila (lida do snapshot, em custódia ou da Mochila)."""
    snapshot = snapshot or {}
    if kind == "equipment":
        payload = snapshot.get("payload") or {}
        template_id = payload.get("template_id")
        template = template_id if isinstance(template_id, str) else None
        if own := equipment_description(title, template):
            return own
        lore = payload.get("lore")
        if isinstance(lore, str) and lore.strip():
            return lore.strip()
        weapon = _snapshot_weapon(snapshot)
        assignment = assignment_for_item_slot(str(snapshot.get("slot") or ""))
        if assignment is None:
            return None
        if assignment.slot in {EquipmentSlot.PRINCIPAL, EquipmentSlot.SECUNDARIA}:
            return WEAPON_FORM_DESCRIPTIONS.get(weapon.form_label) if weapon else None
        return EQUIPMENT_SLOT_DESCRIPTIONS.get(assignment.slot.value)
    if kind == "consumable":
        definition = consumable_definition(str(snapshot.get("consumable_id") or ""))
        if definition is None:
            return None
        text = consumable_text(definition.id)
        origin = consumable_origin(definition.id)
        return f"{text} {origin}" if text and origin else text
    if kind == "material":
        from asterion.bot.inventory_ui import MATERIAL_DESCRIPTIONS

        key = str(snapshot.get("material_id") or "")
        return material_description(key) or MATERIAL_DESCRIPTIONS.get(key)
    if kind == "rune":
        return rune_description(title)
    return None


def listing_type(row: ListingView | PurchasePreview) -> str | None:
    """Tipo do equipamento: forma da arma (``Espada``) ou classe da armadura (``Leve``)."""
    if row.kind != "equipment":
        return None
    snapshot = row.item_snapshot or {}
    item_slot = str(snapshot.get("slot") or "")
    assignment = assignment_for_item_slot(item_slot)
    if assignment is None:
        return None
    return _equipment_type(snapshot, row.title)


def _equipment_type(snapshot: dict, title: str) -> str:
    """Mesmo Tipo da Mochila; Acessório e Artefato mostram o nome do slot."""
    from asterion.bot.item_lines import equipment_type_label

    payload = snapshot.get("payload") or {}
    weapon = _snapshot_weapon(snapshot)
    if weapon:
        return weapon.form_label
    return equipment_type_label(
        slot=str(snapshot.get("slot") or ""),
        template_id=payload.get("template_id"),
        name=payload.get("item_name") or title,
        payload=payload,
    )


KIND_TYPE_LABELS = {"consumable": "Consumível", "rune": "Runa", "material": "Material"}


def _type_lines(row: ListingView | PurchasePreview) -> list[str]:
    # v1.49: Consumível, Runa e Material também mostram o Tipo, como o Equipamento.
    label = listing_type(row) or KIND_TYPE_LABELS.get(row.kind)
    return [field("🏷️", "Tipo", label)] if label else []


def listing_description(row: ListingView) -> str | None:
    """Descrição do item anunciado, a mesma da Mochila (lida do snapshot em custódia)."""
    return item_description(row.kind, row.title, row.item_snapshot)


def _snapshot_weapon(snapshot: dict):
    payload = snapshot.get("payload") or {}
    return resolve_weapon_metadata(payload).definition or weapon_definition(
        weapon_type_id_for_reward_source(snapshot.get("source_key"))
    )


def quantity_field(quantity: int, label: str = "Quantidade") -> str:
    """``📦 **Quantidade** · `×1` ``: o padrão de todo item (v1.35)."""
    return field("📦", label, f"{quantity}")


def _equipment_facts(
    snapshot: dict,
    title: str,
    rarity: str | None,
    quantity_line: str | None,
    viewer_level: int = 0,
) -> list[str]:
    from asterion.bot.equipment_ui import HANDS_LABELS
    from asterion.bot.item_lines import level_line, rarity_name
    from asterion.domain.equipment_modifications import equipment_grade
    from asterion.domain.weapon_proficiency import weapon_proficiency_label

    label = rarity_name(rarity) or "Comum"
    facts = []
    if assignment_for_item_slot(str(snapshot.get("slot") or "")):
        facts.append(field("🏷️", "Tipo", _equipment_type(snapshot, title)))
    level = snapshot.get("item_level")
    if isinstance(level, int) and 1 <= level <= 60:
        facts.append(level_line(level, viewer_level))
        facts.append(field("✨", "Grau", roman(equipment_grade(level))))
    facts.append(field(rarity_emoji(rarity), "Raridade", label))
    if quantity_line:
        facts.append(quantity_line)
    assignment = assignment_for_item_slot(str(snapshot.get("slot") or ""))
    if assignment and assignment.slot in {EquipmentSlot.PRINCIPAL, EquipmentSlot.SECUNDARIA}:
        weapon = _snapshot_weapon(snapshot)
        if weapon and weapon.handedness_label:
            hands = HANDS_LABELS.get(weapon.handedness_label, weapon.handedness_label)
            facts.append(field("✋", "Empunhadura", hands))
        if proficiency := weapon_proficiency_label(weapon):
            facts.append(field("🎓", "Proficiência", proficiency.split(" · ")[-1]))
    elif assignment:
        try:
            armor = item_snapshot_from_persisted(
                item_instance_id=str(snapshot.get("id") or "0"),
                equipped_slot=assignment.slot.value,
                item_slot=str(snapshot.get("slot") or ""),
                item_level=int(level),
                rarity=str(rarity),
                payload=snapshot.get("payload") or {},
            ).armor_class
        except Exception:  # noqa: BLE001 - registro ilegível só perde a linha
            armor = None
        if armor_label := ARMOR_CLASS_LABELS.get(armor or ""):
            facts.append(field("🎓", "Proficiência", armor_label))
    return facts


def item_card(
    kind: str,
    title: str,
    rarity: str | None,
    snapshot: dict | None,
    contribution,
    quantity: int,
    *,
    quantity_in_card: bool,
    quantity_label: str = "Quantidade",
    icon: str | None = None,
    viewer_level: int = 0,
) -> list[str | None]:
    """Ficha do item no padrão da Mochila (v1.35): título, descrição em itálico, atributos
    e dados. ``quantity_in_card`` põe a Quantidade entre os dados; senão ela fica de fora, para
    a tela somá-la ao Preço no fim."""
    snapshot = snapshot or {}
    effect = None
    qty = quantity_field(quantity, quantity_label) if quantity_in_card else None
    if kind == "equipment":
        facts = _equipment_facts(snapshot, title, rarity, qty, viewer_level)
    elif kind == "consumable":
        from asterion.bot.inventory_ui import (
            COMBAT_USE_LINE,
            CONSUMABLE_USE_LINES,
            _consumable_effect_line,
        )
        from asterion.bot.item_lines import level_line
        from asterion.domain.consumables import grade_label

        definition = consumable_definition(str(snapshot.get("consumable_id") or ""))
        family = definition.family.value if definition else ""
        facts = [
            *([level_line(definition.required_level, viewer_level)] if definition else []),
            field("✨", "Grau", grade_label(definition.grade) if definition else "?"),
            *([qty] if qty else []),
            _consumable_effect_line(CONSUMABLE_USE_LINES.get(family, COMBAT_USE_LINE)),
            field("🏷️", "Tipo", "Consumível"),
        ]
    elif kind == "material":
        from asterion.bot.inventory_ui import MATERIAL_META

        meta = MATERIAL_META.get(str(snapshot.get("material_id") or ""), ("🧱", "Material"))[1]
        grade = meta.split("Grau ", 1)[1] if "Grau " in meta else None
        facts = [
            *([field("✨", "Grau", grade)] if grade else []),
            *([qty] if qty else []),
            field("🏷️", "Tipo", "Material"),
        ]
    else:
        from asterion.application.inventory import InventoryEntry
        from asterion.bot.inventory_ui import _recipe_detail_lines, rune_effect_line
        from asterion.bot.item_lines import rarity_name

        grade = snapshot.get("grade")
        rune = InventoryEntry(
            kind="rune", key="x", title=title, rarity=rarity, grade=int(grade) if grade else None
        )
        effect = rune_effect_line(rune)
        facts = [
            *([field("✨", "Grau", roman(int(grade)))] if grade else []),
            field(rarity_emoji(rarity), "Raridade", rarity_name(rarity) or "Comum"),
            *([qty] if qty else []),
            *([field("🏷️", "Tipo", "Encantamento")] if is_enchantment_name(title) else []),
            *([field("🏷️", "Tipo", "Receita")] if is_recipe_item_title(title) else []),
            *(
                []
                if is_enchantment_name(title) or is_recipe_item_title(title)
                else [field("🏷️", "Tipo", "Runa")]
            ),
            *_recipe_detail_lines(rune),
        ]
    description = item_description(kind, title, snapshot)
    return [
        f"{icon or item_icon(kind, title, rarity)} {_b(title)}",
        narrative(description) if description else None,
        "\n".join(_stat_lines(contribution)) or effect,
        _passive(snapshot, rarity) if kind == "equipment" else None,
        "\n".join(facts),
    ]


def _passive(snapshot: dict | None, rarity: str | None) -> str | None:
    from asterion.bot.item_lines import passive_text

    snapshot = snapshot or {}
    return passive_text(
        item_id=str(snapshot.get("id") or ""), slot=snapshot.get("slot"), rarity=rarity,
        payload=snapshot.get("payload"),
    )


def _level_lines(kind: str, snapshot: dict | None, viewer_level: int = 0) -> list[str]:
    from asterion.bot.item_lines import consumable_level, level_line

    snapshot = snapshot or {}
    if kind == "equipment":
        level = snapshot.get("item_level")
        required = level if isinstance(level, int) else None
    else:
        required = consumable_level(str(snapshot.get("consumable_id") or ""))
    line = level_line(required, viewer_level)
    return [line] if line else []


def listing_block(row: ListingView) -> str:
    """Item à venda no padrão da Mochila: título, Tipo, ``📦 Quantidade · ×N`` e Preço."""
    return "\n".join(
        (
            f"{_listing_icon(row)} {_b(row.title)}",
            *_type_lines(row),
            *_level_lines(row.kind, row.item_snapshot, row.viewer_level),
            quantity_field(row.remaining),
            field("🪙", "Preço", _unit(row.unit_price)),
        )
    )


def _shop_back(shop_id: UUID | None) -> str:
    return f"mkt:shop:{pack(shop_id)}" if shop_id else "mkt:root"


# ------------------------------------------------------------------- Mercado


MARKET_TEXT = (
    "O comércio de Asterion acontece entre aventureiros: lojas montadas com o que sobrou da "
    "estrada, trocas feitas olho no olho e artesãos que vendem o próprio ofício. Ninguém "
    "garante o negócio além de quem o fecha, então confira o item, compare os preços e só "
    "então confirme."
)
SEARCH_TEXT = (
    "Cada aventureiro que monta uma loja recebe um código próprio, que nunca muda. Com ele "
    "você encontra a Loja de quem quiser, seja divulgada em grupo ou passada de mão em mão."
)
SEARCH_PROMPT = (
    "<i>Cada Loja de Asterion tem um código próprio, que o dono pode compartilhar com quem "
    "quiser visitá-la. Envie no chat o código da Loja que você procura, exatamente como "
    "você o recebeu.</i>"
)
PUBLIC_SHOP_TEXT = (
    "Uma loja organizada reúne o que este aventureiro trouxe da estrada e decidiu passar "
    "adiante."
)
EMPTY_SHOWCASE = "Nenhum item à venda."


def render_root(trade: TradeView | None = None) -> Screen:
    """Mercado (Fase C3 §1)."""
    return Screen(
        _html("🏪 <b>Mercado</b>", narrative(MARKET_TEXT)),
        "menu.mercado",
        _keyboard(
            [_button("🔎 Lojas", "mkt:search")],
            [_button("🏪 Loja Pessoal", "mkt:mine")],
            [_button("🤝 Negociação", "trd:root")],
            [_button("📜 Encomendas", "ord:root")],
            home(),
        ),
        "HTML",
    )


def render_search_prompt(error: str | None = None) -> Screen:
    """Lojas (Fase C3 §2): o aviso de erro substitui o pedido (alterações A)."""
    return Screen(
        _html(
            "🔎 <b>Lojas</b>",
            # v1.35: o pedido faz parte da descrição; o erro o substitui.
            narrative(SEARCH_TEXT),
            _warning(error) or SEARCH_PROMPT,
        ),
        IMAGE_KEY,
        _keyboard(*back_home("mkt:root")),
        "HTML",
    )


def render_public_shop(
    shop: ShopView, services: Sequence[OfferView] = (), notice: str | None = None
) -> Screen:
    """Loja de outro aventureiro (Fase C3 §3; alterações B e alterações 2 §1)."""
    rows = [
        [_button(f"{_listing_icon(row)} {row.title}", f"mkt:l:{pack(row.listing_id)}")]
        for row in shop.listings
    ]
    rows += [
        [_button(f"{service_emoji(offer)} {offer.title}", f"svc:o:{pack(offer.offer_id)}")]
        for offer in services
    ]
    blocks = [listing_block(row) for row in shop.listings] or [narrative(EMPTY_SHOWCASE)]
    blocks += [public_service_block(offer) for offer in services]
    return Screen(
        _html(
            f"🏪 {_b(shop.name)}",
            narrative(shop.description or PUBLIC_SHOP_TEXT),
            "\n\n".join(blocks),
            _warning(notice),
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home("mkt:root")),
        "HTML",
    )


def render_listing(row: ListingView, *, owner: bool = False) -> Screen:
    """Item à venda, visão do comprador (Fase C3 §3.1). O dono vê sem ``🛒 Comprar``."""
    rows: list[list[InlineKeyboardButton]] = []
    if not owner:
        rows.append([_button("🛒 Comprar", f"mkt:buy:{pack(row.listing_id)}:{row.remaining}")])
    # v1.35: mesma ficha do Inventário; Quantidade e Preço fecham a tela.
    card = item_card(
        row.kind, row.title, row.rarity, row.item_snapshot, row.contribution, row.remaining,
        quantity_in_card=False, viewer_level=row.viewer_level,
    )  # fmt: skip
    return Screen(
        _html(
            *card,
            "\n".join((quantity_field(row.remaining), field("🪙", "Preço", _unit(row.unit_price)))),
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home("mkt:mine" if owner else _shop_back(row.shop_id))),
        "HTML",
    )


BUY_QUANTITY_PROMPT = (
    "<i>Antes de fechar a compra, diga quanto você deseja levar. Envie no chat a quantidade "
    "desejada, usando apenas números. Há {available} à venda.</i>"
)


def render_buy_quantity(row: ListingView, error: str | None = None) -> Screen:
    """Quantidade da compra (Fase C3 §3.2): pedida na mesma tela, sem mensagem nova."""
    return Screen(
        _html(
            "🛒 <b>Comprar</b>",
            listing_block(row),
            _warning(error) or BUY_QUANTITY_PROMPT.format(available=row.remaining),
        ),
        IMAGE_KEY,
        _keyboard(*back_home(f"mkt:l:{pack(row.listing_id)}")),
        "HTML",
    )


CONFIRM_PURCHASE_TEXT = (
    "Confira o valor antes de fechar o negócio. As Coroas saem da sua carteira na hora."
)


def render_purchase_preview(preview: PurchasePreview) -> Screen:
    """Confirmar Compra (Fase C3 §3.3)."""
    action = "mkt:cm" if preview.mythic else "mkt:cp"
    back = f"mkt:l:{pack(preview.listing_id)}"
    icon = item_icon(preview.kind, preview.title, preview.rarity)
    return Screen(
        _html(
            "🧾 <b>Confirmar Compra</b>",
            narrative(CONFIRM_PURCHASE_TEXT),
            "\n".join(
                (
                    f"{icon} {_b(preview.title)}",
                    *_type_lines(preview),
                    *_level_lines(preview.kind, preview.item_snapshot),
                    quantity_field(preview.quantity),
                    field("🪙", "Preço", _unit(preview.unit_price)),
                    field("💰", "Total", _crowns(preview.total)),
                    "",
                    field("👛", "Carteira", _crowns(preview.wallet)),
                )
            ),
        ),
        IMAGE_KEY,
        _keyboard(
            [
                _button("✅ Confirmar", f"{action}:{pack(preview.purchase_id)}"),
                _button("❌ Cancelar", back),
            ],
            *back_home(back),
        ),
        "HTML",
    )


def render_confirm_mythic_purchase(purchase_id: UUID, listing_id: UUID | None = None) -> Screen:
    """Confirmação extra do item Mítico (Fase C3 §3.3)."""
    back = f"mkt:l:{pack(listing_id)}" if listing_id else "mkt:root"
    return Screen(
        _html(
            "⚠️ <b>Item Mítico</b>",
            "⚠️ Esta é a confirmação final da compra de um item Mítico.",
        ),
        IMAGE_KEY,
        _keyboard(
            [
                _button("✅ Confirmar", f"mkt:cp2:{pack(purchase_id)}"),
                _button("❌ Cancelar", back),
            ],
            *back_home(back),
        ),
        "HTML",
    )


def render_purchase_done(result: PurchaseResult) -> Screen:
    """Compra Concluída (Fase C3 §3.4)."""
    icon = item_icon(result.kind, result.title, result.rarity)
    rows = [[_button("🏪 Voltar à Loja", _shop_back(result.shop_id))]] if result.shop_id else []
    return Screen(
        _html(
            "\n".join(
                (
                    f"{icon} {_b(result.title)} · <code>{result.quantity}</code>",
                    field("💰", "Total Pago", _crowns(result.gross)),
                )
            ),
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home("mkt:root")),
        "HTML",
    )


def sale_notice(result: PurchaseResult) -> str:
    """Aviso privado ao vendedor (Fase C3 §3.4)."""
    return (
        f"🪙 Venda na sua Loja: {result.title} × {result.quantity}. "
        f"Recebido {_crowns(result.net)} (taxa de {_crowns(result.fee)}, {MARKET_FEE_PERCENT}%)."
    )


# --------------------------------------------------------------- Loja Pessoal


SHOP_TEXT = (
    "Esta é a sua loja no Mercado. Tudo o que você pôs à venda e todo ofício que oferece "
    "aparecem aqui, do jeito que os outros aventureiros veem."
)
EDIT_PRICE_TEXT = (
    "O novo preço vale na hora. Quem estava prestes a comprar pelo preço antigo precisa abrir "
    "o item de novo. Envie no chat o novo preço por unidade, em Coroas, usando apenas números."
)
EDIT_QUANTITY_HINT = (
    " Os botões ➕ e ➖ aumentam ou diminuem a quantidade à venda."
)


def render_my_shop(
    shop: ShopView, services: Sequence[OfferView] = (), notice: str | None = None
) -> Screen:
    """Loja Pessoal: itens numerados com ``[n] [✏️] [🚫]``, depois Vender, Serviços e Divulgar.

    ``notice`` é um aviso ⚠️ (erro vindo do chat).
    """
    blocks = []
    item_rows = []
    for number, row in enumerate(shop.listings, start=1):
        blocks.append(
            "\n".join(
                (
                    f"<b>#{number}</b> {_listing_icon(row)} {_b(row.title)}",
                    *_type_lines(row),
                    quantity_field(row.remaining),
                    field("🪙", "Preço", _unit(row.unit_price)),
                )
            )
        )
        token = pack(row.listing_id)
        item_rows.append(
            [
                _button(f"#{number} {_listing_icon(row)}", f"mkt:own:{token}"),
                _button("✏️", f"mkt:eprice:{token}"),
                _button("🚫", f"mkt:rm:{token}"),
            ]
        )
    # Os Serviços seguem a numeração dos itens (#2, #3…), cada um com editar e remover.
    for number, offer in enumerate(services, start=len(shop.listings) + 1):
        blocks.append(service_block(offer, number))
        token = pack(offer.offer_id)
        item_rows.append(
            [
                _button(f"#{number} {service_emoji(offer)}", f"svc:own:{token}"),
                _button("✏️", f"svc:eprice:{token}"),
                _button("🚫", f"svc:x:{token}"),
            ]
        )
    return Screen(
        _html(
            "🏪 <b>Loja Pessoal</b>",
            narrative(SHOP_TEXT),
            "\n".join(
                (
                    field("🏷️", "Código", shop.code),
                    field("📦", "Itens", f"{len(shop.listings)}/{shop.listing_slots}"),
                    field("🛠️", "Serviços", f"{len(services)}/{SERVICE_SLOTS}"),
                )
            ),
            "\n\n".join(blocks) or None,
            _warning(notice),
        ),
        "menu.loja_pessoal",
        _keyboard(
            *item_rows,
            [_button("📋 Vender", "mkt:add")],
            # v1.50: o botão abre direto a escolha de Ofício, não a lista de Serviços.
            [_button("🛠️ Serviços", "svc:new")],
            [_button("📣 Divulgar", "mkt:promote")],
            *back_home("mkt:root"),
        ),
        "HTML",
    )


def render_edit_price(row: ListingView, error: str | None = None) -> Screen:
    """Editar Item: preço digitado no chat; ➕ e ➖ mudam a quantidade (só itens em pilha)."""
    stackable = row.kind != "equipment"
    token = pack(row.listing_id)
    text = EDIT_PRICE_TEXT + (EDIT_QUANTITY_HINT if stackable else "")
    rows = [
        [_button("➕", f"mkt:qp:{token}"), _button("➖", f"mkt:qm:{token}")]
    ] if stackable else []
    return Screen(
        _html(
            "✏️ <b>Editar Item</b>",
            _warning(error),
            narrative(text),
            "\n".join(
                (
                    quantity_field(row.remaining),
                    field("🪙", "Preço Atual", _unit(row.unit_price)),
                )
            ),
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home("mkt:mine")),
        "HTML",
    )


REMOVED_NOTICES = {
    "inventory": "Anúncio removido. O item voltou para a sua bolsa.",
    "pending": "Anúncio removido. O item foi para Entregas Pendentes.",
    "blocked": "Anúncio removido. Libere espaço para receber o item.",
}


# -------------------------------------------------- Vender e Adicionar à Troca


SELL_TEXT = (
    "Escolha o que vai para a loja. O item sai da sua bolsa e fica guardado na Loja enquanto o "
    "anúncio existir; se ninguém comprar, você o recebe de volta ao remover."
)
TRADE_PICK_TEXT = (
    "Escolha o que vai para a mesa. O item fica reservado na Negociação e só muda de dono "
    "quando os dois lados confirmarem a mesma proposta."
)
EMPTY_FILTER = "Você não tem nenhum item negociável neste filtro."


def filter_kinds(code: str) -> tuple[str, ...]:
    """Tipos de item de um filtro; ``a`` (Todos) cobre os quatro, na ordem da Mochila."""
    if code == ALL_CODE:
        return FILTER_ORDER
    if code in RUNE_SECTION_CODES:
        return ("rune",)
    return (KIND_BY_CODE[code],)


def _rune_section(title: str) -> str:
    if is_recipe_item_title(title):
        return "x"
    return "n" if is_enchantment_name(title) else "r"


def _source_name(entry: NegotiableEntry) -> str:
    """O Encantamento leva o Grau no nome: o mesmo nome existe em seis Graus."""
    if entry.kind == "rune" and entry.grade and is_enchantment_name(entry.title):
        return f"{entry.title} {roman(int(entry.grade))}"
    return entry.title


def _source_extra_lines(entry: NegotiableEntry) -> list[str]:
    """Linhas sob o nome, no padrão do Inventário: atributos, Grau, Região, efeito."""
    if entry.kind == "equipment":
        stats = stat_parts(entry.contribution, attack_icon="🗡️") if entry.contribution else []
        return [
            *(field(icon, label, value) for icon, label, value in stats),
            *_level_lines("equipment", entry.snapshot),
            *([text] if (text := _passive(entry.snapshot, entry.rarity)) else []),
        ]
    from asterion.application.inventory import InventoryEntry
    from asterion.bot.inventory_ui import item_extra_lines

    snapshot = entry.snapshot or {}
    grade = entry.grade
    key = "x"
    if entry.kind == "consumable":
        key = str(snapshot.get("consumable_id") or "")
        definition = consumable_definition(key)
        grade = int(definition.grade) if definition else None
    elif entry.kind == "material":
        key = str(snapshot.get("material_id") or "")
    try:
        return item_extra_lines(
            InventoryEntry(
                kind=entry.kind,
                key=key,
                title=entry.title,
                quantity=entry.quantity,
                rarity=entry.rarity,
                grade=grade,
            )
        )
    except Exception:  # noqa: BLE001 - linha de apresentação nunca derruba a tela
        return []


def _source_line(entry: NegotiableEntry, *, with_type: bool = False) -> str:
    """``⚪ **Adaga da Cinza** · `5` `` e, abaixo, os atributos (padrão do Inventário).

    v1.0: com ``with_type`` (todos os filtros) entra a linha 🏷️ Tipo, no fim do bloco.
    """
    from asterion.bot.inventory_ui import type_line

    head = f"{_entry_icon(entry)} {_b(_source_name(entry))} · <code>{entry.quantity}</code>"
    type_part = [type_line(entry)] if with_type else []
    return "\n".join((head, *_source_extra_lines(entry), *type_part))


def render_sources(
    prefix: str,
    code: str,
    entries: Sequence[NegotiableEntry],
    page: int,
    back: str,
    *,
    listings: tuple[int, int] | None = None,
    space: tuple[int, int] | None = None,
) -> Screen:
    """Vender / Adicionar à Troca (Fase C3 §4 e §12): itens da Mochila com filtro.

    A lista segue o Inventário: ordem alfabética e, em nomes iguais, da raridade menor para a
    maior; Página sempre visível; linha Espaço; cada item com os seus atributos.
    """
    if code in RUNE_SECTION_CODES:
        entries = [entry for entry in entries if _rune_section(entry.title) == code]
    eligible = sorted(
        (entry for entry in entries if entry.eligible),
        key=lambda entry: name_then_rarity_key(_source_name(entry), entry.rarity),
    )
    page, pages, start = page_bounds(len(eligible), page, PAGE_SIZE)
    visible = eligible[start : start + PAGE_SIZE]
    fields = [field("🔎", "Filtro", FILTER_LABELS[code])]
    if space is not None:
        fields.append(field("🗳️", "Espaço", f"{space[0]}/{capacity_label(space[1])}"))
    rows = [
        [
            _button(
                f"{_entry_icon(entry)} {_source_name(entry)}",
                f"{prefix}:pick:{KIND_CODES[entry.kind]}:{pack(entry.id)}:{entry.quantity}",
            )
        ]
        for entry in visible
    ]
    rows.append(page_nav(page, pages, lambda target: f"{prefix}:src:{code}:{target}"))
    filters = [
        _button(label, f"{prefix}:src:{key}:0") for key, label in FILTER_BUTTONS if key != code
    ]
    rows += [filters[index : index + 2] for index in range(0, len(filters), 2)]
    title = "📦 <b>Vender</b>" if prefix == "mkt" else "➕ <b>Adicionar à Troca</b>"
    text = SELL_TEXT if prefix == "mkt" else TRADE_PICK_TEXT
    return Screen(
        _html(
            title,
            narrative(text),
            field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None,
            "\n".join(fields),
            "\n\n".join(_source_line(entry, with_type=True) for entry in visible)
            or None,
            narrative(EMPTY_FILTER) if not visible else None,
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home(back)),
        "HTML",
    )


NEW_LISTING_TEXT = (
    "Defina quanto do item vai para a loja e quanto cobra por cada unidade. A quantidade "
    "escolhida fica reservada na Loja quando você confirmar."
)
LISTING_QUANTITY_PROMPT = (
    "<i>Defina quantas unidades deste item você deseja colocar à venda. Envie no chat a "
    "quantidade desejada, usando apenas números.</i>"
)
LISTING_PRICE_PROMPT = (
    "<i>O preço é cobrado por cada unidade vendida, então pense no valor de uma só. Envie no "
    "chat o preço por unidade, em Coroas, usando apenas números.</i>"
)
CONFIRM_LISTING_TEXT = (
    "Confira os termos antes de pôr o item à venda. Ao confirmar, a quantidade fica reservada "
    "na sua Loja até ser vendida ou removida."
)


def render_new_listing(
    kind: str,
    source_id: UUID,
    entry: NegotiableEntry,
    quantity: int | None = None,
    error: str | None = None,
) -> Screen:
    """Novo Anúncio (Fase C3 §5): quantidade e depois preço, digitados na mesma tela.

    v1.35: o pedido entra na descrição (o erro o substitui) e o item segue a ficha do Inventário.
    """
    prompt = LISTING_QUANTITY_PROMPT if quantity is None else LISTING_PRICE_PROMPT
    card = item_card(
        entry.kind, entry.title, entry.rarity, entry.snapshot, entry.contribution,
        entry.quantity if quantity is None else quantity,
        quantity_in_card=True,
        quantity_label="Disponível" if quantity is None else "Quantidade",
    )  # fmt: skip
    return Screen(
        _html(
            "📋 <b>Vender Item</b>",
            narrative(NEW_LISTING_TEXT),
            *card,
            _warning(error) or prompt,
        ),
        IMAGE_KEY,
        _keyboard(*back_home("mkt:add")),
        "HTML",
    )


def render_confirm_listing(
    kind: str, source_id: UUID, entry: NegotiableEntry, quantity: int, price: int
) -> Screen:
    """Confirmar Anúncio (Fase C3 §6): ficha do item, depois Quantidade e Preço."""
    card = item_card(
        entry.kind, entry.title, entry.rarity, entry.snapshot, entry.contribution, quantity,
        quantity_in_card=False,
    )  # fmt: skip
    data = f"mkt:lc:{KIND_CODES[kind]}:{pack(source_id)}:{quantity}:{price}"
    return Screen(
        _html(
            "📋 <b>Confirmar Venda</b>",
            narrative(CONFIRM_LISTING_TEXT),
            *card,
            "\n".join((quantity_field(quantity), field("🪙", "Preço", _unit(price)))),
        ),
        IMAGE_KEY,
        _keyboard(
            [_button("✅ Confirmar", data), _button("❌ Cancelar", "mkt:add")],
            *back_home("mkt:add"),
        ),
        "HTML",
    )


def render_confirm_mythic_listing(kind: str, source_id: UUID, quantity: int, price: int) -> Screen:
    """Confirmação extra para anunciar um item Mítico."""
    data = f"mkt:lm:{KIND_CODES[kind]}:{pack(source_id)}:{quantity}:{price}"
    return Screen(
        _html(
            "⚠️ <b>Item Mítico</b>",
            "\n".join(
                (field("📦", "Quantidade", f"{quantity}"), field("🪙", "Preço", _unit(price)))
            ),
            "⚠️ Esta é a confirmação final do anúncio de um item Mítico.",
        ),
        IMAGE_KEY,
        _keyboard(
            [_button("✅ Confirmar", data), _button("❌ Cancelar", "mkt:mine")],
            *back_home("mkt:add"),
        ),
        "HTML",
    )


# ----------------------------------------------------------------- Divulgar


def promotion_text(owner_name: str, blocks: Sequence[str], description: str | None = None) -> str:
    """Card no grupo: ``🏪 Loja de [Jogador]``, a descrição curta e os itens e serviços."""
    head = [f"🏪 {_b('Loja de ' + owner_name)}"]
    if description:
        head.append(narrative(description))
    return "\n\n".join((*head, *blocks))


def promotion_keyboard(link: str | None) -> InlineKeyboardMarkup | None:
    if link is None:
        return None
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🏪 Abrir Loja", url=link)]]
    )


# ------------------------------------------------------------- Negociação


TRADE_START_TEXT = (
    "A troca direta é feita de mão em mão: cada lado põe os seus itens na mesa e nada muda de "
    "dono até os dois confirmarem a mesma proposta. Coroas não entram na Negociação, só itens "
    "negociáveis. O convite fica aberto por 5 minutos e depois é encerrado sozinho."
)
TRADE_START_PROMPT = (
    "<i>Toda troca começa entre duas pessoas. Envie no chat o nome do jogador com quem você "
    "deseja negociar, escrito como ele aparece em Asterion.</i>"
)
TRADE_TEXT = (
    "Cada lado põe os seus itens na mesa. A troca só acontece quando os dois confirmarem a "
    "mesma proposta."
)
TRADE_EMPTY = "Vazio"


def _trade_side(character_class: str | None, tag: str | None, name: str) -> str:
    """``(EMOJI DA CLASSE) **[TAG] Nome**``; sem Guilda, só o nome."""
    from asterion.bot.world_ui import CLASS_EMOJI

    label = f"[{tag}] {name}" if tag else name
    emoji = CLASS_EMOJI.get(character_class or "")
    return f"{emoji} {_b(label)}" if emoji else _b(label)


def _trade_icon(item: TradeItemView) -> str:
    return item_icon(item.kind, item.title, item.rarity)


def _trade_lines(items: Sequence[TradeItemView]) -> str:
    if not items:
        return narrative(TRADE_EMPTY)
    return "\n".join(
        f"{_trade_icon(item)} {_b(item.title)} · <code>×{item.quantity}</code>" for item in items
    )


def render_trade_start(error: str | None = None) -> Screen:
    """Negociação, início (Fase C3 §12): o erro substitui aviso e pedido (um aviso só)."""
    # A validade do convite vai na descrição (TRADE_START_TEXT), não numa linha separada.
    tail = (_warning(error),) if error else (TRADE_START_PROMPT,)
    return Screen(
        _html("🤝 <b>Negociação</b>", narrative(TRADE_START_TEXT), *tail),
        IMAGE_KEY,
        _keyboard(*back_home("mkt:root")),
        "HTML",
    )


def render_trade(
    view: TradeView, notice: str | None = None, *, prompt: str | None = None
) -> Screen:
    """Mesa da troca (Fase C3 §12; alterações C: linha ``[item] [✏️] [🚫]``)."""
    token = pack(view.trade_id)
    warning = _warning(notice)
    if view.status == "invited" and not view.viewer_is_initiator:
        return Screen(
            _html(
                "🤝 <b>Negociação</b>",
                f"🤝 {_b(view.counterpart_name)} convidou você para uma Negociação.",
                warning,
            ),
            IMAGE_KEY,
            _keyboard(
                [
                    _button("✅ Aceitar", f"trd:yes:{token}"),
                    _button("❌ Recusar", f"trd:no:{token}"),
                ],
                *back_home("mkt:root"),
            ),
            "HTML",
        )
    if view.status == "invited":
        return Screen(
            _html(
                "🤝 <b>Negociação</b>",
                f"🤝 Aguardando {_b(view.counterpart_name)} aceitar a Negociação.",
                warning,
            ),
            IMAGE_KEY,
            _keyboard(
                [_button("❌ Cancelar", f"trd:x:{token}")],
                *back_home(f"trd:ret:{token}"),
            ),
            "HTML",
        )
    rows = []
    for item in view.my_items:
        item_token = pack(item.item_id)
        row = [_button(f"{_trade_icon(item)} {item.title}", f"trd:i:{item_token}")]
        # Equipamento é sempre 1 unidade: não há quantidade para mudar.
        if item.kind != "equipment":
            row.append(_button("✏️", f"trd:eq:{item_token}"))
        row.append(_button("🚫", f"trd:rm:{token}:{item_token}"))
        rows.append(row)
    rows.append([_button("➕ Adicionar", "trd:add")])
    # A confirmação em duas etapas (domínio) continua; o botão segue até a última etapa.
    confirm = [_button("✅ Confirmar", f"trd:c:{token}:{view.revision}")]
    if view.my_steps >= view.steps_required:
        confirm = []
    rows.append([*confirm, _button("❌ Cancelar", f"trd:x:{token}")])
    return Screen(
        _html(
            "🤝 <b>Negociação</b>",
            narrative(TRADE_TEXT),
            _trade_side(view.my_class, view.my_guild_tag, view.my_name)
            + "\n"
            + _trade_lines(view.my_items),
            _trade_side(view.counterpart_class, view.counterpart_guild_tag, view.counterpart_name)
            + "\n"
            + _trade_lines(view.their_items),
            warning or prompt,
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home(f"trd:ret:{token}")),
        "HTML",
    )


def render_trade_item(item: TradeItemView) -> Screen:
    """Detalhe de um item que você pôs na mesa (alterações C)."""
    return Screen(
        _html(
            f"{_trade_icon(item)} {_b(item.title)}",
            quantity_field(item.quantity),
        ),
        IMAGE_KEY,
        _keyboard(*back_home("trd:root")),
        "HTML",
    )


def render_trade_quantity(entry: NegotiableEntry, error: str | None = None) -> Screen:
    """Quantidade do item da troca, pedida na mesma tela (Fase C3 §12)."""
    return Screen(
        _html(
            "➕ <b>Adicionar à Troca</b>",
            narrative(TRADE_PICK_TEXT),
            *item_card(
                entry.kind, entry.title, entry.rarity, entry.snapshot, entry.contribution,
                entry.quantity, quantity_in_card=True, quantity_label="Disponível",
            ),  # fmt: skip
            _warning(error)
            or f"<i>Diga quanto deste item você deseja oferecer na troca. Envie no chat a "
            f"quantidade desejada, usando apenas números. Você tem {entry.quantity}.</i>",
        ),
        IMAGE_KEY,
        _keyboard(*back_home("trd:add")),
        "HTML",
    )


def trade_edit_prompt(total: int) -> str:
    return (
        "<i>Se mudou de ideia, ajuste a oferta antes de fechar a troca. Envie no chat a nova "
        f"quantidade, usando apenas números. Você tem {total}.</i>"
    )


def render_trade_closed(text: str) -> Screen:
    return Screen(
        _html("🤝 <b>Negociação</b>", escape(text)),
        IMAGE_KEY,
        _keyboard(*back_home("mkt:root")),
        "HTML",
    )
