"""Tela do Legado (spec Recursos de Classe e Menu Passivas, 4.5).

Só o visual mudou: nenhuma regra de Ascensão vive aqui. Níveis, custos e multiplicadores
de XP vêm de ``domain.legacy`` (via ``LegacyView``) e as recusas seguem os motivos já
calculados por ``LegacyService``.
"""

from __future__ import annotations

from decimal import Decimal
from html import escape

from aiogram.types import InlineKeyboardButton

from asterion.application.legacy import LegacyReason, LegacyView
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import back_home, blocks, field, home, keyboard, number, roman
from asterion.domain.legacy import (
    LEGACY_ASCENSION_LEVEL,
    LEGACY_XP_FACTORS,
    MAX_LEGACY_LEVEL,
)

# Descrição por Legado atual (D-PEND-01; variante recomendada dos textos v0.1.0).
LEGACY_DESCRIPTIONS = {
    0: (
        "Toda jornada tem um limite, e quem o alcança descobre que ainda há caminho além "
        "dele. A Ascensão devolve você ao primeiro passo, mas carrega tudo o que foi "
        "conquistado. Nenhum Legado foi deixado ainda."
    ),
    1: (
        "Você já caiu uma vez até o início e se levantou mais forte. O primeiro Legado é "
        "uma cicatriz que não dói: lembra que o fim de uma jornada pode ser só a véspera "
        "de outra."
    ),
    2: (
        "Duas vidas inteiras cabem agora no mesmo corpo. O mundo ainda não sabe quem você "
        "é, mas as cinzas por onde você passa começam a reconhecer seus passos."
    ),
    3: (
        "Três vezes você chegou ao topo e escolheu descer. Os veteranos param de rir "
        "quando ouvem o seu nome, porque ninguém recomeça tanto sem saber exatamente o "
        "que está buscando."
    ),
    4: (
        "Poucos chegaram tão longe, e menos ainda tiveram coragem de voltar ao início "
        "tantas vezes. Falta um último passo para que a sua história deixe de ser sua e "
        "se torne parte de Asterion."
    ),
    5: (
        "Não há mais Ascensão a buscar. Cinco vidas, cinco recomeços, e um nome que agora "
        "pertence às crônicas. Daqui em diante, cada passo seu é a herança que outros "
        "tentarão alcançar."
    ),
}
CONFIRM_TEXT = (
    "Você volta ao Nv. 1. A campanha, as conquistas e os itens ficam com você; o XP que "
    f"sobrou no Nv. {LEGACY_ASCENSION_LEVEL} se perde, e equipamentos incompatíveis voltam "
    "para o Inventário. Uma nova vaga de Marca de Legado é liberada. "
    "Essa ação não pode ser desfeita."
)
SUCCESS_TEXT = (
    "Ascensão concluída. Sua campanha e conquistas permanecem; sua progressão foi "
    "reiniciada no Nv. 1. Equipamentos incompatíveis continuam no Inventário. "
    "Uma nova vaga de Marca de Legado foi liberada."
)


def legacy_label(level: int) -> str:
    return "Sem Legado" if level <= 0 else f"Legado {roman(level)}"


def xp_label(factor: Decimal | str) -> str:
    return f"×{Decimal(factor):.2f}".replace(".", ",")


def cost_label(cost: int) -> str:
    return "Gratuito" if cost == 0 else f"{number(cost)} Coroas"


def _reason_warning(reason: LegacyReason, cost: int) -> str | None:
    return {
        LegacyReason.CROWNS_REQUIRED: f"Reúna {number(cost)} Coroas para este Legado.",
        LegacyReason.SAFE_LOCATION_REQUIRED: "Descanse num Braseiro permanente para ascender.",
        LegacyReason.ACTIVITY_LOCKED: (
            "Encerre atividades e vínculos incompatíveis antes de ascender."
        ),
    }.get(reason)


def render_legacy(
    view: LegacyView,
    *,
    confirmation_key: str | None = None,
    succeeded: bool = False,
) -> Screen:
    if confirmation_key is not None and view.legacy_level < MAX_LEGACY_LEVEL:
        next_level = view.legacy_level + 1
        text = blocks(
            f"🔱 <b>Ascensão ao {escape(legacy_label(next_level))}</b>",
            f"<i>{escape(CONFIRM_TEXT)}</i>",
            "\n".join(
                (
                    field("🪙", "Custo", cost_label(view.ascension_cost)),
                    field(
                        "✨",
                        "XP",
                        f"{xp_label(view.xp_factor)} → "
                        f"{xp_label(LEGACY_XP_FACTORS[next_level])}",
                    ),
                )
            ),
        )
        rows = [
            [
                InlineKeyboardButton(
                    text="✅ Confirmar", callback_data=f"legacy:confirm:{confirmation_key}"
                ),
                InlineKeyboardButton(
                    text="❌ Cancelar", callback_data=f"legacy:cancel:{confirmation_key}"
                ),
            ],
            home(),
        ]
        return Screen(text, "character", keyboard(*rows), "HTML")

    maximum = (
        view.legacy_level >= MAX_LEGACY_LEVEL
        or LegacyReason.LEGACY_MAX_REACHED in view.reasons
    )
    lines = [
        field("🏛️", "Legado", legacy_label(view.legacy_level)),
        field("✨", "XP", xp_label(view.xp_factor)),
    ]
    notice: str | None = None
    if maximum:
        state = field("🏆", "Próximo", "Máximo Alcançado")
    else:
        next_label = legacy_label(view.legacy_level + 1)
        if LegacyReason.LEVEL_REQUIRED in view.reasons:
            emoji = "🔒"
            ordinal = "primeira" if view.legacy_level == 0 else "próxima"
            notice = (
                f"⚠️ Alcance o Nv.{LEGACY_ASCENSION_LEVEL} para preparar a sua {ordinal} "
                "Ascensão."
            )
        elif view.can_ascend:
            emoji = "✅"
        else:
            emoji = "🔓"
            for reason in view.reasons:
                warning = _reason_warning(reason, view.ascension_cost)
                if warning:
                    notice = f"⚠️ {warning}"
                    break
        state = "\n".join(
            (
                field(emoji, "Próximo", next_label),
                field("⭐", "Requisito", f"Nv. {LEGACY_ASCENSION_LEVEL}"),
                field("🪙", "Custo", cost_label(view.ascension_cost)),
            )
        )
    notice_html: str | None = None
    if succeeded:
        # Aviso de sucesso: itálico, com o nome do Legado em negrito.
        notice_html = f"<i>🏛️ <b>{escape(legacy_label(view.legacy_level))}</b></i>"
    description_level = min(max(view.legacy_level, 0), MAX_LEGACY_LEVEL)
    text = blocks(
        "🏛️ <b>Legado</b>",
        f"<i>{escape(LEGACY_DESCRIPTIONS[description_level])}</i>",
        "\n".join(lines),
        state,
        notice_html or (escape(notice) if notice else None),
    )
    rows: list[list[InlineKeyboardButton]] = []
    if view.can_ascend and not succeeded:
        rows.append(
            [
                InlineKeyboardButton(
                    text="🔱 Preparar Ascensão",
                    callback_data=f"legacy:prepare:{view.configuration_version}",
                )
            ]
        )
    rows.append([InlineKeyboardButton(text="🎗️ Marcas de Legado", callback_data="lmk:root")])
    rows.extend(back_home("character:root"))
    return Screen(text, "character", keyboard(*rows), "HTML")
