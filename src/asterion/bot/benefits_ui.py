"""Telegram screens for Benefícios and Comunidade (GDD v1.6.0 §32, §2.1)."""

from __future__ import annotations

import re
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.cosmetic_catalog import COSMETICS_BY_ID
from asterion.application.engagement import DailyGiftResult, DailyGiftView, Granted
from asterion.application.recruitment import RecruitmentView
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import back_home, column, home, rewards
from asterion.domain.engagement import (
    DAILY_GIFT,
    RECRUIT_LINK_WINDOW,
    RECRUIT_MILESTONE_ITEMS,
    RECRUIT_MILESTONES,
    RECRUIT_PRESTIGE,
    RECRUITER_MIN_LEVEL,
    RECRUITER_PAID_RECRUITS,
    Bundle,
    bundle_materials,
    material_name,
)
from asterion.domain.item_names import material_emoji

RECRUIT_MATERIAL_REGION = "Terras do Ocaso"
_REF = re.compile(r"\nRef: (bn:[\w-]+)$")

_ERRORS = {
    "no_character": "Crie um personagem para usar Benefícios.",
    "recruit_code_invalid": "Este código de Chamado não existe.",
    "recruit_self": "Você não pode usar o próprio código.",
    "recruit_already_linked": "Sua conta já tem um recrutador.",
    "recruit_window_closed": (
        "O prazo acabou: o vínculo vale até 72h após a criação e antes do Nv.10."
    ),
    "recruiter_ineligible": f"Quem convida precisa estar no Nv.{RECRUITER_MIN_LEVEL} ou acima.",
    "nothing_to_claim": "Ainda não há recompensa para resgatar.",
    "promo_invalid": "Código inválido.",
    "promo_expired": "Este Código expirou.",
    "promo_exhausted": "Outro aventureiro resgatou este Código antes de você.",
    "promo_already_redeemed": "Você já resgatou este Código.",
    "promo_rate_limited": "Muitas tentativas. Aguarde um pouco e tente de novo.",
}


def error_text(code: str) -> str:
    return _ERRORS.get(code, "Esta ação não está mais disponível.")


def parse_ref(text: str | None) -> str | None:
    match = _REF.search(text or "")
    return None if match is None else match.group(1)


def _button(text: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=data)


def _keyboard(rows: list[list[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _html(*parts: str | None) -> str:
    return "\n\n".join(part for part in parts if part)


def _m(text: str) -> str:
    return f"<code>{escape(text)}</code>"


_PREPOSITIONS = {"de", "da", "do", "das", "dos", "e"}


def _plural_word(word: str) -> str:
    if word.endswith("ão"):
        return word[:-2] + "ões"
    if word.endswith("s") or not word[-1:].isalpha():
        return word
    if word.endswith(("al", "el", "ol", "ul")):
        return word[:-1] + "is"
    if word.endswith("m"):
        return word[:-1] + "ns"
    if word.endswith(("r", "z")):
        return word + "es"
    return word + "s"


def plural_name(name: str, quantity: int) -> str:
    """Plural quando a quantidade passa de 1: 'Ferro de Fuligem' -> 'Ferros de Fuligem'."""
    if quantity <= 1:
        return name
    words = name.split()
    for index, word in enumerate(words):
        if word.lower() in _PREPOSITIONS:
            break
        words[index] = _plural_word(word)
    return " ".join(words)


def _material_line(name: str, quantity: int) -> str:
    label = f"{quantity} {plural_name(name, quantity)}"
    return f"{material_emoji(name, '📦')} {_m(label)}"


def _n(value: int) -> str:
    return f"{value:,}".replace(",", ".")


BENEFITS_TEXT = (
    "O que Asterion dá de volta a quem volta todo dia, traz gente nova para a estrada ou "
    "guarda um código especial. Nada aqui é comprado com sangue: é só aparecer."
)
GIFT_TEXT = (
    "Todo dia o Refúgio separa alguma coisa para quem continua voltando. São sete dias "
    "seguidos; o sétimo é o melhor, e depois a roda começa de novo."
)
CALL_TEXT = (
    "Traga alguém novo para a estrada e o Refúgio paga pela companhia. O código precisa ser "
    "usado nas primeiras {hours} horas do personagem novo, antes do Nv. {level}, e quem convida "
    "precisa estar no Nv. {level} ou acima."
)
CALL_MILESTONES_TEXT = (
    "Quando um Recruta alcança um destes níveis, você e ele recebem a recompensa do marco. Você "
    "recebe pelos {paid} primeiros que chegarem ao Nv. {level}."
)
CALL_PRESTIGE_TEXT = (
    "Cosméticos para quem reúne mais gente. Contam todos os Recrutas que chegarem ao nível "
    "pedido."
)
RECRUIT_TEXT = (
    "Se alguém trouxe você até aqui, use o código dessa pessoa. Você ganha 2 Poções de Cura "
    "de boas-vindas, e ela recebe Coroas quando você alcançar os marcos."
)
CODES_TEXT = (
    "De vez em quando, Asterion espalha códigos em eventos, na Comunidade e em datas "
    "especiais. Cada código vale uma vez por personagem e pode ter prazo.\n\n"
    "Envie no chat o Código de Asterion e resgate as recompensas. Mas seja rápido: "
    "outro aventureiro pode resgatar no seu lugar."
)
COMMUNITY_TEXT = (
    "Asterion não acontece só na estrada. É na Comunidade que os aventureiros se encontram: "
    "montam Grupos, erguem Guildas, negociam no Mercado e contam o que viram pelo caminho. "
    "O jogo também acontece ali."
)
COMMUNITY_JOIN_TEXT = "Entre no grupo do Telegram e siga o Instagram pelos botões abaixo."
INSTAGRAM_PENDING_TEXT = "O Instagram de Asterion ainda não foi configurado."


def _warning(error: str | None) -> str | None:
    return f"<i>{escape(error)}</i>" if error else None


def render_benefits(*, shop_open: bool = False) -> Screen:
    """Benefícios: botões um abaixo do outro (Patrono só aparece com a loja aberta)."""
    buttons = [
        _button("🎁 Dádiva Diária", "bn:gift"),
        _button("📣 Chamado de Asterion", "bn:call"),
        _button("🎟️ Códigos de Asterion", "bn:code"),
        _button("📜 Trilha da Crônica", "cr:trail"),
    ]
    if shop_open:
        buttons.append(_button("👑 Patrono de Asterion", "pay:root"))
    return Screen(
        _html("🎁 <b>Benefícios</b>", f"<i>{escape(BENEFITS_TEXT)}</i>"),
        "menu.beneficios",
        _keyboard([*column(*buttons), home()]),
        "HTML",
    )


def bundle_lines(bundle: Bundle, region: str | None) -> list[str]:
    """Recompensas do dia com os nomes exatos dos materiais da Região atual (§26)."""
    lines = []
    if bundle.crowns:
        lines.append(f"🪙 {_m(f'{_n(bundle.crowns)} Coroas')}")
    for material_id, quantity in bundle_materials(bundle, region).items():
        name = material_name(material_id)
        lines.append(_material_line(name, quantity))
    return lines


def granted_html(granted: Granted) -> list[str]:
    """Recompensas em monoespaçado, com o emoji antes do valor (§32.5)."""
    lines = []
    if granted.crowns:
        lines.append(f"🪙 {_m(f'{_n(granted.crowns)} Coroas')}")
    lines.extend(_material_line(item.name, item.quantity) for item in granted.items)
    return lines


def render_gift(view: DailyGiftView, result: DailyGiftResult | None = None) -> Screen:
    """Dádiva Diária (Fase C3 §26): um dia por bloco; ✅ resgatado, ⬜️ ainda não."""
    days = []
    for index, bundle in enumerate(DAILY_GIFT, start=1):
        done = index <= len(view.claimed_dates)
        mark = "✅" if done else "⬜️"
        lines = [f"{mark} <b>Dia {index}</b>", *bundle_lines(bundle, view.region)]
        if done:
            lines.append(f"📆 Resgatado em {view.claimed_dates[index - 1]:%d/%m/%Y}")
        days.append("\n".join(lines))
    rows = []
    if not view.claimed_today:
        rows.append([_button("🎁 Resgatar", "bn:gift:claim")])
    rows.extend(back_home("bn:root"))
    return Screen(
        _html("🎁 <b>Dádiva Diária</b>", f"<i>{escape(GIFT_TEXT)}</i>", "\n\n".join(days)),
        "menu.dadiva",
        _keyboard(rows),
        "HTML",
    )


def _milestone_items(milestone: int) -> list[str]:
    """Materiais do marco, sempre os das Terras do Ocaso, com emoji (uma linha por material)."""
    bundle = RECRUIT_MILESTONE_ITEMS.get(milestone)
    if bundle is None:
        return []
    lines = []
    for material_id, quantity in bundle_materials(bundle, RECRUIT_MATERIAL_REGION).items():
        name = material_name(material_id)
        lines.append(_material_line(name, quantity))
    return lines


def render_call(view: RecruitmentView, link: str | None, notice: str | None = None) -> Screen:
    """Chamado de Asterion (Fase C3 §27)."""
    identity = [f"🎟️ <b>Código</b> · {_m(view.code)}"]
    if link:
        identity.append(f"🔗 <b>Link</b> · {_m(link)}")
    milestones = "\n\n".join(
        "\n".join(
            [
                f"📈 <b>Nv. {milestone}</b>",
                f"🪙 {_m(f'{_n(crowns)} Coroas')}",
                *_milestone_items(milestone),
            ]
        )
        for milestone, crowns in RECRUIT_MILESTONES.items()
    )
    prestige_lines = []
    for item in RECRUIT_PRESTIGE:
        cosmetic = COSMETICS_BY_ID[item.cosmetic_id]
        kind_emoji = {"title": "🎖️", "frame": "🖼️", "appearance": "👘"}[cosmetic.cosmetic_type]
        reached = view.recruits_at.get(item.milestone, 0) >= item.recruits
        noun = "Recruta" if item.recruits == 1 else "Recrutas"
        mark = "✅" if reached else "🔒"
        prestige_lines.append(
            f"{kind_emoji} <b>{escape(cosmetic.name)}</b>\n"
            f"{mark} {_m(f'{item.recruits} {noun} no Nv. {item.milestone}')}"
        )
    prestige = (
        "\n\n".join(
            ["🏅 <b>Prestígio</b>", f"<i>{escape(CALL_PRESTIGE_TEXT)}</i>", *prestige_lines]
        )
        if prestige_lines
        else None
    )
    claim = (
        f"🪙 <b>Disponível</b> · {_m(f'{_n(view.claimable_crowns)} Coroas')}"
        if view.claimable_crowns
        else None
    )
    rows = []
    if view.claimable_crowns:
        rows.append([_button("🪙 Resgatar", "bn:call:claim")])
    if view.can_link:
        rows.append([_button("🎟️ Usar Código", "bn:call:enter")])
    rows.extend(back_home("bn:root"))
    hours = int(RECRUIT_LINK_WINDOW.total_seconds() // 3600)
    text = CALL_TEXT.format(hours=hours, level=RECRUITER_MIN_LEVEL)
    milestones_text = CALL_MILESTONES_TEXT.format(
        paid=RECRUITER_PAID_RECRUITS, level=min(RECRUIT_MILESTONES)
    )
    return Screen(
        _html(
            "📣 <b>Chamado de Asterion</b>",
            f"<i>{escape(text)}</i>",
            "\n".join(identity),
            f"👥 <b>Recrutas</b> · {_m(str(view.recruits))}",
            f"<i>{escape(milestones_text)}</i>",
            milestones,
            prestige,
            claim,
            escape(notice) if notice else None,
        ),
        "menu.chamado",
        _keyboard(rows),
        "HTML",
    )


def render_code_prompt(error: str | None = None) -> Screen:
    """Códigos (Fase C3 §28): com erro, o aviso toma o lugar do pedido (seção A)."""
    return Screen(
        _html(
            "🎟️ <b>Códigos de Asterion</b>",
            f"<i>{escape(CODES_TEXT)}</i>",
            _warning(error),
        ),
        "menu.codigos",
        _keyboard(back_home("bn:root")),
        "HTML",
    )


def render_recruit_prompt(error: str | None = None) -> Screen:
    """Usar código de convite (Fase C3 §27.1)."""
    return Screen(
        _html(
            "🎟️ <b>Código de Convite</b>",
            f"<i>{escape(RECRUIT_TEXT)}</i>",
            _warning(error) or (
                "<i>Se alguém trouxe você a Asterion, o código dessa pessoa vale uma recompensa "
                "para os dois. Envie no chat o código de quem convidou você, exatamente "
                "como ele foi recebido.</i>"
            ),
        ),
        "menu.chamado",
        _keyboard(back_home("bn:call")),
        "HTML",
    )


def render_promo_result(code: str, granted: Granted) -> Screen:
    """Código resgatado (Fase C3 §28): recompensas no padrão ``reward_line``."""
    return Screen(
        _html(
            "✅ <b>Código Resgatado</b>",
            rewards(granted_html(granted)),
            "<i>Confira o que chegou no seu Inventário.</i>",
        ),
        "menu.codigos",
        _keyboard(back_home("bn:root")),
        "HTML",
    )


def community_invite_text() -> str:
    return (
        "🌘 Aventureiro, você ainda não está na Comunidade de Asterion. É lá que saem os "
        "Eventos, o Mercado, as Guildas e as novidades. Entre e venha jogar com a gente."
    )


def community_keyboard(url: str | None, *, with_menu: bool = True) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if url:
        rows.append([InlineKeyboardButton(text="🌐 Abrir Comunidade", url=url)])
    if with_menu:
        rows.append([_button("← Menu", "menu:back")])
    return _keyboard(rows)


def render_community(
    url: str | None,
    *,
    instagram: str | None = None,
    back: list[InlineKeyboardButton] | None = None,
) -> Screen:
    """Comunidade: Telegram e Instagram; sem link, o Instagram só avisa que falta configurar."""
    rows = [[InlineKeyboardButton(text="💬 Telegram", url=url)]] if url else []
    rows.append(
        [InlineKeyboardButton(text="📸 Instagram", url=instagram)]
        if instagram
        else [_button("📸 Instagram", "community:instagram")]
    )
    rows.append(back or home())
    return Screen(
        _html(
            "🌐 <b>Comunidade</b>", f"<i>{escape(COMMUNITY_TEXT + ' ' + COMMUNITY_JOIN_TEXT)}</i>"
        ),
        "menu.comunidade",
        _keyboard(rows),
        "HTML",
    )
