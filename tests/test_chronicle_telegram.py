"""Telegram screens of the Crônica, Trilha, vote and Salão da Vigília."""

from __future__ import annotations

from datetime import date, timedelta
from uuid import uuid4

from asterion.application.chronicle import (
    ChapterView,
    ChronicleView,
    ClaimResult,
    HallRow,
    HallView,
    ObjectiveView,
    TrackView,
    VoteView,
)
from asterion.application.engagement import Granted, GrantedItem
from asterion.application.road import RoadView
from asterion.bot.benefits_ui import render_benefits
from asterion.bot.chronicle_ui import (
    error_text,
    render_chapter,
    render_chronicle,
    render_hall,
    render_milestones,
    render_past,
    render_trail,
    render_vote,
)
from asterion.bot.creation_handlers import _caption_too_long
from asterion.bot.road_ui import render_road
from asterion.domain.chronicle import (
    CHAPTERS,
    VOTE_OPTIONS,
    VOTE_TEXTS,
    Layer,
    Outcome,
    Phase,
    calendar_for,
    objectives_of,
)

CAL = calendar_for(date(2026, 12, 1))


def _buttons(screen) -> list[str]:
    return [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]


def _chapter(number: int, done: set[str], *, level: int = 10) -> ChapterView:
    chapter = CHAPTERS[number - 1]
    objectives = tuple(
        ObjectiveView(item, item.objective_id in done, level < item.min_level)
        for item in objectives_of(number)
    )
    concluded = chapter.conclusion_id in done
    return ChapterView(
        number,
        chapter.title,
        chapter.summary,
        chapter.conclusion,
        objectives,
        concluded,
        not concluded and all(o.done for o in objectives if o.objective.required),
    )


def _view(phase=Phase.ACTIVE, chapters=(), vote=None, outcome=None, layers=frozenset()):
    return ChronicleView(
        phase, CAL, len(chapters), True, tuple(chapters), 500, 5, 2, vote, outcome, layers
    )


def test_unscheduled_and_scheduled_screens():
    unscheduled = ChronicleView(
        Phase.UNSCHEDULED, None, 0, False, (), 0, 0, 0, None, None, frozenset()
    )
    assert "ainda não começou" in render_chronicle(unscheduled).text
    scheduled = render_chronicle(_view(Phase.SCHEDULED)).text
    assert "ainda não começou" in scheduled


def test_chronicle_lists_open_chapters_and_trilha():
    screen = render_chronicle(_view(chapters=[_chapter(1, {"cap_01_conclusao"})]))
    assert "Convergência" in screen.text
    assert "🎁 <b>Para resgatar</b> · <code>2</code>" in screen.text
    assert {"cr:ch:1", "cr:trail", "wev:hub"} <= set(_buttons(screen))


def test_chapter_offers_conclusion_only_when_mandatory_objectives_are_done():
    required = {item.objective_id for item in objectives_of(1)}
    assert "cr:conclude:1" in _buttons(render_chapter(_view(), _chapter(1, required)))
    assert "cr:conclude:1" not in _buttons(render_chapter(_view(), _chapter(1, set())))
    closed = render_chapter(_view(), _chapter(4, set(), level=4))
    assert "não está aberta" in closed.text


def test_vote_screen_shows_cost_footer_and_c3_only_with_the_layer():
    vote = VoteView("main", True, 4, 1, Outcome.SELAR, VOTE_OPTIONS, CAL.vote_closes_at, False)
    base = render_vote(_view(vote=vote))
    assert "Nenhuma resposta cura o mundo" in base.text
    assert "seu voto" in base.text
    assert VOTE_TEXTS[Outcome.SELAR].c3 not in base.text
    assert len([b for b in _buttons(base) if b.startswith("cr:vote:")]) == 4
    deep = render_vote(_view(vote=vote, layers=frozenset({Layer.C3})))
    assert VOTE_TEXTS[Outcome.SELAR].c3 in deep.text
    ineligible = VoteView("main", False, 2, 0, None, VOTE_OPTIONS, CAL.vote_closes_at, False)
    screen = render_vote(_view(vote=ineligible))
    assert "(2/4)" in screen.text and not any(b.startswith("cr:vote:") for b in _buttons(screen))


def test_outcome_epilogue_after_t():
    screen = render_chronicle(_view(Phase.CLOSING, outcome=Outcome.EM_ESPERA))
    assert "A pergunta continua aberta" in screen.text


def _track(points=400, premium=False, claimed=(), claimable=()):
    return TrackView(
        Phase.ACTIVE, points, points // 100, premium, frozenset(claimed), claimable, 50, 150, True,
    )


def test_trail_screen_and_claim_result():
    view = _track(claimable=(("free", 2), ("free", 4)))
    screen = render_trail(view)
    assert "<code>400/4.000</code>\n🟦" + "⬜️" * 9 in screen.text
    assert "Repetíveis</b>" not in screen.text
    assert "🔴 <b>Trilha da Crônica</b> · <code>Inativo</code>" in screen.text
    assert "Títulos</code>" in screen.text and "Molduras</code>" in screen.text
    assert "👘 <b>Marco 40</b>\n🔴 <code>Manto da Última Leitura</code>" in screen.text
    assert _buttons(screen) == [
        "cr:trail:claim", "cr:trail:free:0", "cr:trail:premium:0", "pay:t:chronicle_pass",
        "pay:orders:pass", "cr:root", "bn:root", "menu:back",
    ]  # fmt: skip
    assert not _caption_too_long(screen)
    result = ClaimResult(
        (("free", 2),), Granted(250, (GrantedItem("Ferro", 3),)), ("Contador de Pulsos",)
    )
    claimed = render_trail(view, result)
    assert "🪙 <code>250 Coroas</code>" in claimed.text
    assert "🎖️ <code>Contador de Pulsos</code>" in claimed.text
    active = render_trail(_track(premium=True))
    assert "🟢 <b>Trilha da Crônica</b> · <code>Ativo</code>" in active.text
    assert "pay:t:chronicle_pass" not in _buttons(active)


def test_free_milestones_show_state_pages_and_rewards():
    view = _track(claimed=[("free", 2)], claimable=(("free", 4),))
    screen = render_milestones(view, "free")
    assert "📄 <b>Página</b> · <code>1/8</code>\n\n🚩 <b>Marco</b>" in screen.text
    assert "✅ <b>Marco 2</b>" in screen.text and "<b>Marco 1</b>" in screen.text
    assert "🟨 <b>Marco 4</b> · <code>400/4.000</code>\n🧲 <code>1 Ferro de" in screen.text
    assert "Materiais Básicos" not in screen.text and "Não alcançado" not in screen.text
    assert "⬜️ <b>Marco 5</b> · <code>500/4.000</code>\n🧪 <code>1 Poção" in screen.text
    assert "pts" not in screen.text
    assert _buttons(screen) == ["cr:trail:free:1", "cr:trail", "menu:back"]
    # Página antiga ou inexistente cai na última.
    assert "<code>8/8</code>" in render_milestones(view, "free", 99).text


def test_premium_milestones_are_locked_without_the_premium_trail():
    screen = render_milestones(_track(), "premium")
    assert "🔒 <b>Marco 4</b> · <code>400/4.000</code>\n🎖️ <code>Contador" in screen.text
    assert "<b>Marco 2</b>" in screen.text
    assert "Exige" not in screen.text and "Resgatado ·" not in screen.text
    assert "pay:t:chronicle_pass" in _buttons(screen)
    owned = render_milestones(_track(premium=True, claimable=(("premium", 4),)), "premium")
    assert "🟨 <b>Marco 4</b>" in owned.text and "🔒" not in owned.text
    assert "pay:t:chronicle_pass" not in _buttons(owned)


def test_every_milestone_page_fits_a_photo_caption():
    for track, pages in (("free", 8), ("premium", 4)):
        for premium in (False, True):
            for page in range(pages):
                screen = render_milestones(_track(4000, premium), track, page)
                assert not _caption_too_long(screen), (track, premium, page)


def test_hall_screen():
    assert "Nenhuma Crônica" in render_hall(HallView(None, (), (), None)).text
    row = HallRow(1, "Ana", 2600, "Arauto II", 25, 0, True, "Arauto II")
    guild = HallRow(1, "Cinzas", 1620, None, 11, 22, True, None)
    screen = render_hall(HallView("cr01", (row,), (guild,), row))
    assert "1. Ana · Arauto II · 2600 Renome · 🎁 Arauto II" in screen.text
    assert "1. Cinzas · 22 pts · 11 batalhas · 🎁 Elegível" in screen.text


def test_benefits_opens_the_trilha_and_errors_are_translated():
    assert "cr:trail" in _buttons(render_benefits())
    assert "não está disponível" in error_text("chronicle_gate")
    assert error_text("whatever") == "Esta ação não está mais disponível."
    assert CAL.end_at - CAL.starts_at < timedelta(days=56)


def test_past_chronicles_lists_only_what_has_ended():
    running = render_past(_view())
    assert "Nenhuma Crônica terminou" in running.text and "cr:root" in _buttons(running)
    ended = render_past(_view(Phase.ARCHIVED))
    assert any("Ecos da Convergência" in b.text for r in ended.keyboard.inline_keyboard for b in r)


def test_discovery_result_offers_the_three_choices():
    view = RoadView(
        "exploration", uuid4(), "Estrada das Cinzas",
        exploration_category="narrative", result_id="dsc_cr01_c01_pulso",
        result_text="A pedra estremece.", attempt_id=uuid4(),
    )  # fmt: skip
    screen = render_road(view)
    assert "A Pedra que Fala" in screen.text
    assert _buttons(screen)[:3] == ["cr:choose:1:0", "cr:choose:1:1", "cr:choose:1:2"]
