"""Telas do Legado (4.5) e das Marcas de Legado (4.6); só visual (CA19 a CA21)."""

import html
import re
from datetime import UTC, datetime

import pytest

from asterion.application.legacy import LegacyReason, LegacyView
from asterion.application.legacy_marks import (
    LegacyMarkEntry,
    LegacyMarkRejected,
    LegacyMarksView,
)
from asterion.bot.legacy_marks_ui import (
    MARK_EMOJI,
    REJECTION_TEXT,
    render_legacy_mark_detail,
    render_legacy_mark_removal,
    render_legacy_marks,
)
from asterion.bot.legacy_ui import LEGACY_DESCRIPTIONS, render_legacy
from asterion.domain.legacy import (
    LEGACY_ASCENSION_COSTS,
    LEGACY_XP_FACTORS,
    legacy_ascension_cost,
)
from asterion.domain.legacy_marks import (
    INVENTORY_BONUS,
    LEGACY_MARKS,
    MAX_ACTIVE_MARKS,
    RESPEC_COST_CROWNS,
    LegacyMarkId,
)


def plain(text: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", text))


def _buttons(screen):
    return [button for row in screen.keyboard.inline_keyboard for button in row]


def _labels(screen):
    return [button.text for button in _buttons(screen)]


def _legacy(level=60, legacy=0, reasons=(), can_ascend=False, crowns=0):
    return LegacyView(
        "Hero",
        level,
        0,
        legacy,
        str(LEGACY_XP_FACTORS[legacy]),
        7,
        None,
        crowns,
        legacy_ascension_cost(legacy),
        can_ascend,
        tuple(reasons),
    )


# --- CA19: estados A a E -----------------------------------------------------------
def test_state_a_below_level_60_shows_a_single_level_warning():
    screen = render_legacy(
        _legacy(
            level=30,
            reasons=(LegacyReason.LEVEL_REQUIRED, LegacyReason.SAFE_LOCATION_REQUIRED),
        )
    )
    text = plain(screen.text)
    assert "🔒 Próximo · Legado I" in text
    assert "Requisito · Nv. 60" in text
    assert "Custo · Gratuito" in text
    assert "⚠️ Alcance o Nv.60 para preparar a sua primeira Ascensão." in text
    assert text.count("⚠️") == 1
    assert _labels(screen) == ["🎗️ Marcas de Legado", "↩️ Retornar", "🏠 Menu Principal"]
    assert screen.text.count("<i>") == 1


@pytest.mark.parametrize(
    ("reasons", "expected"),
    (
        ((LegacyReason.CROWNS_REQUIRED, LegacyReason.SAFE_LOCATION_REQUIRED), "Reúna"),
        (
            (LegacyReason.SAFE_LOCATION_REQUIRED, LegacyReason.ACTIVITY_LOCKED),
            "Descanse num Braseiro permanente para ascender.",
        ),
        (
            (LegacyReason.ACTIVITY_LOCKED,),
            "Encerre atividades e vínculos incompatíveis antes de ascender.",
        ),
    ),
)
def test_state_b_level_60_shows_only_the_first_pending_reason(reasons, expected):
    screen = render_legacy(_legacy(legacy=1, reasons=reasons))
    text = plain(screen.text)
    assert "🔓 Próximo · Legado II" in text
    assert expected in text
    assert text.count("⚠️") == 1
    assert "Preparar Ascensão" not in " ".join(_labels(screen))
    cost = LEGACY_ASCENSION_COSTS[2]
    assert f"Custo · {cost} Coroas" in text  # 125: sem separador de milhar
    if expected == "Reúna":
        assert f"Reúna {cost} Coroas para este Legado." in text


def test_state_c_eligible_shows_prepare_button_and_no_warning():
    screen = render_legacy(_legacy(legacy=1, can_ascend=True))
    text = plain(screen.text)
    assert "✅ Próximo · Legado II" in text
    assert "⚠️" not in text
    assert _labels(screen) == [
        "🔱 Preparar Ascensão",
        "🎗️ Marcas de Legado",
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]
    assert _buttons(screen)[0].callback_data == "legacy:prepare:7"


def test_state_d_confirmation_shows_cost_xp_change_and_irreversible_warning():
    screen = render_legacy(_legacy(legacy=1, can_ascend=True), confirmation_key="abc")
    text = plain(screen.text)
    assert "🔱 Ascensão ao Legado II" in text
    assert f"Custo · {LEGACY_ASCENSION_COSTS[2]} Coroas" in text
    assert "XP · ×1,75 → ×2,00" in text
    assert "Essa ação não pode ser desfeita." in text
    assert "⚠️ Essa ação" not in text
    assert [row[0].text for row in screen.keyboard.inline_keyboard[:1]] == ["✅ Confirmar"]
    first_row = screen.keyboard.inline_keyboard[0]
    assert [b.text for b in first_row] == ["✅ Confirmar", "❌ Cancelar"]
    assert first_row[0].callback_data == "legacy:confirm:abc"
    assert first_row[1].callback_data == "legacy:cancel:abc"
    assert _labels(screen)[-1] == "🏠 Menu Principal"


def test_state_e_maximum_legacy_has_no_next_step_and_no_warning():
    screen = render_legacy(
        _legacy(
            level=60,
            legacy=5,
            reasons=(LegacyReason.LEGACY_MAX_REACHED, LegacyReason.CROWNS_REQUIRED),
        )
    )
    text = plain(screen.text)
    assert "🏆 Próximo · Máximo Alcançado" in text
    assert "XP · ×2,75" in text
    assert "⚠️" not in text and "Requisito" not in text
    assert _labels(screen) == ["🎗️ Marcas de Legado", "↩️ Retornar", "🏠 Menu Principal"]


def test_each_legacy_rank_has_its_own_italic_description():
    assert set(LEGACY_DESCRIPTIONS) == {0, 1, 2, 3, 4, 5}
    seen = set()
    for legacy in range(6):
        reasons = (LegacyReason.LEGACY_MAX_REACHED,) if legacy == 5 else ()
        screen = render_legacy(_legacy(legacy=legacy, reasons=reasons))
        assert LEGACY_DESCRIPTIONS[legacy] in plain(screen.text)
        seen.add(LEGACY_DESCRIPTIONS[legacy])
    assert len(seen) == 6


def test_legacy_screen_uses_domain_numbers_for_costs_and_factors():
    for current in range(1, 5):
        screen = render_legacy(_legacy(legacy=current, reasons=(LegacyReason.CROWNS_REQUIRED,)))
        text = plain(screen.text)
        cost = f"{LEGACY_ASCENSION_COSTS[current + 1]:,}".replace(",", ".")
        assert f"Custo · {cost} Coroas" in text
        factor = f"×{LEGACY_XP_FACTORS[current]:.2f}".replace(".", ",")
        assert f"XP · {factor}" in text


def test_succeeded_screen_keeps_the_ascension_confirmation_text():
    view = _legacy(level=1, legacy=1, reasons=(LegacyReason.LEVEL_REQUIRED,))
    screen = render_legacy(view, succeeded=True)
    assert "Ascensão concluída" in screen.text


# --- Marcas de Legado (4.6; CA21) ---------------------------------------------------
NOW = datetime(2026, 12, 9, tzinfo=UTC)


def _marks(legacy=1, active=(), respec_at=None, crowns=12_430):
    entries = tuple(LegacyMarkEntry(mark, mark.id in active) for mark in LEGACY_MARKS)
    return LegacyMarksView(
        legacy_level=legacy,
        slots=min(legacy, MAX_ACTIVE_MARKS),
        active_count=len(active),
        crowns=crowns,
        location="Refúgio do Ocaso",
        respec_available_at=respec_at,
        entries=entries,
    )


def test_every_mark_has_the_spec_emoji():
    assert MARK_EMOJI == {
        LegacyMarkId.BOLSA_FUNDA: "🎒",
        LegacyMarkId.ARMAZEM_AMPLO: "📦",
        LegacyMarkId.ENTREGAS_GUARDADAS: "📮",
        LegacyMarkId.BANCA_EXTRA: "🏪",
        LegacyMarkId.PREGAO_CONSTANTE: "📣",
        LegacyMarkId.SEXTA_DOUTRINA: "🗂️",
        LegacyMarkId.CHAMADO_DO_BRASEIRO: "🔥",
        LegacyMarkId.VIGIA_DO_VIGOR: "⚡",
        LegacyMarkId.MENSAGEIRO: "🕊️",
        LegacyMarkId.LEMBRETE_DE_RECARGAS: "⏰",
    }


def test_list_has_five_marks_per_page_with_navigation_and_state_icons():
    view = _marks(legacy=1, active=(LegacyMarkId.BOLSA_FUNDA,))
    first = render_legacy_marks(view)
    text = plain(first.text)
    assert "Página · 1/2" in text and "Vagas · 1/1" in text
    assert "Marcas Ativas:" in text and "🎒 Bolsa Funda" in text
    labels = _labels(first)
    assert labels[:5] == [
        "🎒 Bolsa Funda",
        "📦 Armazém Amplo",
        "📮 Entregas Guardadas",
        "🏪 Banca Extra",
        "📣 Pregão Constante",
    ]
    assert labels[5:] == ["▶️ Próxima", "↩️ Retornar", "🏠 Menu Principal"]
    assert _buttons(first)[5].callback_data == "lmk:p:1"
    second = render_legacy_marks(view, page=1)
    second_labels = _labels(second)
    assert second_labels[:5] == [
        "🗂️ Sexta Doutrina",
        "⏳ Chamado do Braseiro",
        "⏳ Vigia do Vigor",
        "⏳ Mensageiro",
        "⏳ Lembrete de Recargas",
    ]
    assert second_labels[5:] == ["◀️ Anterior", "↩️ Retornar", "🏠 Menu Principal"]
    assert _buttons(second)[5].callback_data == "lmk:root"
    assert _buttons(first)[-2].callback_data == "legacy:root"


def test_list_without_legacy_shows_empty_slot_and_the_slot_warning():
    text = plain(render_legacy_marks(_marks(legacy=0)).text)
    assert "Vagas · 0/0" in text
    assert "🚫 Vazio" in text
    assert "Cada Ascensão de Legado concede uma vaga de Marca." in text
    assert "⚠️ Cada Ascensão" not in text


def test_list_with_one_free_slot_shows_the_mark_and_an_empty_slot():
    text = plain(render_legacy_marks(_marks(legacy=2, active=(LegacyMarkId.BOLSA_FUNDA,))).text)
    assert "🎒 Bolsa Funda\n🚫 Vazio" in text
    assert "Vagas · 1/2" in text


def test_refusal_notice_goes_on_top_with_the_existing_text():
    notice = REJECTION_TEXT[LegacyMarkRejected.INVENTORY_IN_USE]
    text = plain(render_legacy_marks(_marks(legacy=1), notice).text)
    assert text.startswith(f"⚠️ {notice}")


def test_detail_inactive_with_free_slot_offers_activation_for_free():
    screen = render_legacy_mark_detail(_marks(legacy=1), "banca_extra")
    text = plain(screen.text)
    assert text.startswith("🏪 Banca Extra")
    assert "Efeito · +2 Ofertas na Loja" in text
    assert "Tipo · Mercado" in text and "Custo · Grátis" in text
    assert "Status · Disponível" in text
    assert _labels(screen) == ["✅ Ativar Marca", "↩️ Retornar", "🏠 Menu Principal"]


def test_detail_active_shows_removal_rules_from_domain_constants():
    screen = render_legacy_mark_detail(
        _marks(legacy=1, active=(LegacyMarkId.BOLSA_FUNDA,)), "bolsa_funda"
    )
    text = plain(screen.text)
    assert f"Efeito · Inventário +{INVENTORY_BONUS}" in text
    assert "Recarga · 7 dias para trocar" in text
    assert f"Remover · {RESPEC_COST_CROWNS} Coroas" in text
    assert "Local · Braseiro permanente" in text
    assert "Status · Ativa" in text
    assert _labels(screen)[0] == "❌ Remover Marca"


def test_detail_in_cooldown_hides_remove_and_shows_availability():
    view = _marks(legacy=1, active=(LegacyMarkId.BOLSA_FUNDA,), respec_at=NOW)
    screen = render_legacy_mark_detail(view, "bolsa_funda")
    text = plain(screen.text)
    assert "Disponível em · 09/12 00:00 UTC" in text
    assert "❌ Remover Marca" not in _labels(screen)


def test_detail_without_free_slot_has_no_activate_button_and_one_warning():
    view = _marks(legacy=1, active=(LegacyMarkId.BOLSA_FUNDA,))
    screen = render_legacy_mark_detail(view, "banca_extra")
    text = plain(screen.text)
    assert "Status · Sem vaga" in text
    assert text.count("⚠️") == 0 and "Cada Ascensão de Legado concede uma vaga de Marca." in text
    assert "✅ Ativar Marca" not in _labels(screen)


def test_detail_not_yet_working_shows_coming_soon_without_cost():
    screen = render_legacy_mark_detail(_marks(legacy=2), "chamado_do_braseiro")
    text = plain(screen.text)
    assert "Status · Em breve" in text
    assert "Custo" not in text
    assert _labels(screen) == ["↩️ Retornar", "🏠 Menu Principal"]


def test_removal_confirmation_shows_cost_cooldown_place_and_crowns():
    view = _marks(legacy=1, active=(LegacyMarkId.BOLSA_FUNDA,))
    screen = render_legacy_mark_removal(view, "bolsa_funda")
    text = plain(screen.text)
    assert text.startswith("❌ Remover Bolsa Funda")
    assert f"Custo · {RESPEC_COST_CROWNS} Coroas" in text
    assert "Recarga · 7 dias" in text
    assert "Local · Refúgio do Ocaso" in text
    assert "Suas Coroas · 12.430" in text
    assert "⚠️ Essa ação não pode ser desfeita." in text
    first_row = screen.keyboard.inline_keyboard[0]
    assert [b.text for b in first_row] == ["✅ Confirmar", "❌ Cancelar"]
    assert first_row[0].callback_data == "lmk:offok:bolsa_funda"
    assert first_row[1].callback_data == "lmk:d:bolsa_funda"
