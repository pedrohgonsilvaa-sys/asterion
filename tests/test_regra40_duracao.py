"""Regra 4.0 (decisão 2026-12-10): linha ``⌛ Duração`` só com duração própria."""

from uuid import uuid4

from asterion.application.talents import TalentChoiceView, TalentView
from asterion.bot.character_progression_ui import (
    TALENT_DURATIONS,
    _art_duration,
    _art_mechanics_lines,
    duration_line,
    render_talent_detail,
)
from asterion.domain.arts import SENTINEL_ART_IDS, TECELAO_ART_IDS
from asterion.domain.class_trials import class_player_actions
from asterion.domain.talent_texts import TALENT_TEXTS
from asterion.domain.talents import TALENTS_BY_CLASS


def test_duration_line_format_and_singular():
    assert duration_line(2) == "⌛ Duração · 2 Turnos"
    assert duration_line(1) == "⌛ Duração · 1 Turno"
    assert duration_line(None) is None
    assert duration_line(0) is None
    assert "⏳" not in duration_line(3)


def test_art_with_own_duration_shows_the_line():
    art_id = SENTINEL_ART_IDS["firmeza"]  # Buff de DEF por 2T
    action = class_player_actions("sentinela", (art_id,))[art_id]
    duration = _art_duration(action)
    assert duration
    lines = _art_mechanics_lines(action)
    assert duration_line(duration) in lines
    assert lines.index(duration_line(duration)) < lines.index(
        next(line for line in lines if line.startswith("⏳ Recarga"))
    )


def test_art_without_duration_has_no_duration_line():
    art_id = TECELAO_ART_IDS["fio_cortante"]  # Dano Direto puro
    action = class_player_actions("tecelao", (art_id,))[art_id]
    assert _art_duration(action) is None
    assert not any(line.startswith("⌛") for line in _art_mechanics_lines(action))


def test_talent_duration_table_points_to_real_talents():
    assert set(TALENT_DURATIONS) <= set(TALENT_TEXTS)


def _view(character_class, talents):
    return TalentView(
        uuid4(), "Hero", character_class, 60, None, 3, 2, 1,
        (TalentChoiceView(1, talents[0].talent_id),), 0, None, False,
    )


def test_talent_detail_shows_duration_only_when_it_has_one():
    with_duration = without = None
    for character_class, talents in TALENTS_BY_CLASS.items():
        for talent in talents:
            if talent.talent_id in TALENT_DURATIONS and with_duration is None:
                with_duration = (character_class, talents, talent)
            if talent.talent_id not in TALENT_DURATIONS and without is None:
                without = (character_class, talents, talent)
    cls, talents, talent = with_duration
    text = render_talent_detail(_view(cls, talents), talent).text
    # v1.5: o cartão do Talento não tem mais a linha de duração; ela fica na descrição.
    assert duration_line(TALENT_DURATIONS[talent.talent_id]) and "⌛" not in text
    cls, talents, talent = without
    assert "⌛" not in render_talent_detail(_view(cls, talents), talent).text
