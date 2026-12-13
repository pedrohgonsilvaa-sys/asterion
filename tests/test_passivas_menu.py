"""Menu Passivas, botões do Personagem e Urdidura (spec Recursos de Classe; CA10 a CA18)."""

import html
import re
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from aiogram.methods import EditMessageText, SendMessage
from aiogram.types import Chat, User
from aiogram.types import Message as TelegramMessage
from sqlalchemy import select

from asterion.application.character_surfaces import (
    CharacterSurfacesService,
    IdentityView,
    PassivesView,
)
from asterion.bot.character_progression_ui import _art_resource_line
from asterion.bot.character_surfaces_handlers import character_surfaces_router
from asterion.bot.character_ui import CHARACTER_BUTTONS, render_character
from asterion.bot.creation_ui import RACE_CONTENT
from asterion.bot.passives_ui import render_passives
from asterion.domain.arts import TECELAO_ART_IDS
from asterion.domain.class_resources import (
    BRECHA_BONUS_CARRASCO,
    BRECHA_DURATION,
    CLASS_RESOURCES,
    LUMINAR_BONUS_MAJOR,
    LUMINAR_BONUS_MINOR,
    MIRA_ATIRADOR_CRIT,
    MIRA_ATIRADOR_PER_PER_STACK,
    MIRA_DURATION,
    MIRA_MAX_ATIRADOR,
    MIRA_MAX_BASE,
    MIRA_MAX_RASTREADOR,
    MIRA_RASTREADOR_TARGETS,
    OPORTUNISMO_BONUS,
    PATH_PASSIVE_TEXTS,
    PRESSAGIO_BONUS_AGOUREIRO,
    PRESSAGIO_BONUS_BASE,
    PRESSAGIO_DURATION,
    RETALIATION_DURATION,
    TRAMA_BONUS_BASE,
    TRAMA_BONUS_MAJOR,
    TRAMA_BONUS_MINOR,
    TRAMA_DURATION,
    signed_percent,
    turns_label,
)
from asterion.domain.class_trials import (
    TECELAO_THREAD_KEY,
    TRIAL_LEVEL,
    tecelao_player_actions,
)
from asterion.domain.paths import PATH_DEFINITIONS
from asterion.infrastructure.db.models import Character
from tests.test_character_surfaces_telegram import _button, _last_screen
from tests.test_creation_ui import callback_update
from tests.test_road_integration import _seed_road

SRC = Path(__file__).resolve().parents[1] / "src" / "asterion"
CLASSES = ("sentinela", "errante", "vigia", "tecelao", "oraculo", "luminar")


def plain(text: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", text))


def _view(race="remanescente", character_class="tecelao", path=None, level=5):
    return PassivesView(
        race=race, character_class=character_class, selected_path=path, level=level
    )


# --- CA10 e CA17: textos antigos fora de src/ --------------------------------------
def test_src_has_no_trama_encadeada_nor_old_window_phrase():
    offenders = []
    for path in SRC.rglob("*"):
        if path.suffix not in {".py", ".json", ".md", ".txt"}:
            continue
        content = path.read_text(encoding="utf-8", errors="ignore")
        for phrase in ("Trama Encadeada", "prepara ou consome a janela"):
            if phrase in content:
                offenders.append((str(path), phrase))
    assert offenders == []


# --- CA11 --------------------------------------------------------------------------
def test_trial_chain_is_shown_as_urdidura_and_internal_key_is_unchanged():
    assert TECELAO_THREAD_KEY == "trama_encadeada"
    actions = tecelao_player_actions((TECELAO_ART_IDS["fio_cortante"],))
    action = actions[TECELAO_ART_IDS["fio_cortante"]]
    line = _art_resource_line(action, "tecelao", None)
    assert line is not None and "Urdidura" in line and "Trama Encadeada" not in line


# --- CA13 --------------------------------------------------------------------------
@pytest.mark.parametrize("race", tuple(RACE_CONTENT))
def test_race_passive_text_is_narrative_with_the_catalog_numbers(race):
    # Decisão 2026-12-10: texto narrativo; os números continuam os do catálogo.
    content = RACE_CONTENT[race]
    text = plain(render_passives(_view(race=race)).text)
    description = html.unescape(content["passive"]["description"].replace("**", ""))
    numbers = re.findall(r"\d+(?:,\d+)?%|\d+ turnos", description)
    assert content["passive"]["name"] in text
    assert numbers
    assert all(number in text for number in numbers)
    assert description.strip("_") not in text


# --- CA14 --------------------------------------------------------------------------
@pytest.mark.parametrize("character_class", CLASSES)
def test_every_class_shows_the_five_fields_with_code_constants(character_class):
    info = CLASS_RESOURCES[character_class]
    text = plain(render_passives(_view(character_class=character_class)).text)
    assert info.name in text
    if character_class == "tecelao":
        # Molde: a Trama usa o texto aprovado, com o bônus e a duração reais da constante.
        assert "conceder +10% de poder por 2 turnos" in text
    else:
        for description in info.descriptions:
            assert description in text
    for label in ("Bônus", "Duração", "Gera", "Consome"):
        assert f"{label} · " in text
    assert f"Duração · {turns_label(info.duration)}" in text
    assert f"Bônus · {info.base_bonus}" in text
    assert info.generates in text and info.consumes in text


def test_resource_numbers_match_the_constants_used_by_combat():
    expected = {
        "sentinela": (RETALIATION_DURATION, "Libera efeitos de Artes e Talentos"),
        "vigia": (MIRA_DURATION, f"Até {MIRA_MAX_BASE} Miras no alvo"),
        "tecelao": (TRAMA_DURATION, signed_percent(TRAMA_BONUS_BASE)),
        "oraculo": (PRESSAGIO_DURATION, signed_percent(PRESSAGIO_BONUS_BASE)),
        "luminar": (2, "+10%"),
        "errante": (BRECHA_DURATION, "+10%"),
    }
    for character_class, (duration, bonus) in expected.items():
        info = CLASS_RESOURCES[character_class]
        assert info.duration == duration
        assert info.base_bonus == bonus


@pytest.mark.parametrize(
    ("character_class", "path", "needles"),
    (
        ("errante", "carrasco", (signed_percent(BRECHA_BONUS_CARRASCO), "Carrasco")),
        ("tecelao", "conjurador", (signed_percent(TRAMA_BONUS_MAJOR), "Conjurador")),
        ("tecelao", "runico", (signed_percent(TRAMA_BONUS_MINOR), "Rúnico")),
        ("oraculo", "agoureiro", (signed_percent(PRESSAGIO_BONUS_AGOUREIRO), "Agoureiro")),
        ("luminar", "guardiao", (signed_percent(LUMINAR_BONUS_MAJOR), "Guardião")),
        ("luminar", "inquisidor", (signed_percent(LUMINAR_BONUS_MINOR), "Inquisidor")),
        (
            "vigia",
            "atirador",
            (
                f"+{MIRA_ATIRADOR_PER_PER_STACK} p.p. PER",
                f"+{MIRA_ATIRADOR_CRIT} p.p. CRIT",
                f"{MIRA_MAX_ATIRADOR} Miras",
            ),
        ),
        ("vigia", "rastreador", (f"{MIRA_MAX_RASTREADOR} Miras", str(MIRA_RASTREADOR_TARGETS))),
    ),
)
def test_path_bonus_is_shown_for_the_current_path(character_class, path, needles):
    text = plain(render_passives(_view(character_class=character_class, path=path)).text)
    for needle in needles:
        assert needle in text


def test_retaliacao_bonus_lists_path_effects_from_the_combat_constants():
    bastiao = html.unescape(
        render_passives(_view(character_class="sentinela", path="bastiao")).text
    )
    assert "Contra-Golpe: -10% ATQ do alvo" in bastiao
    devastador = html.unescape(
        render_passives(_view(character_class="sentinela", path="devastador")).text
    )
    assert "Golpe de Ruptura: 125% → 150%" in devastador
    base = render_passives(_view(character_class="sentinela")).text
    assert "Libera efeitos de Artes e Talentos" in base


def test_errante_screen_shows_target_and_oportunismo_lines():
    text = plain(render_passives(_view(character_class="errante", path="carrasco")).text)
    assert "Alvo · 1 Inimigo" in text
    assert f"Oportunismo · {signed_percent(OPORTUNISMO_BONUS)} em alvo com DoT/Debuff" in text


def test_oraculo_screen_shows_both_omen_texts_on_separate_lines():
    info = CLASS_RESOURCES["oraculo"]
    assert len(info.descriptions) == 3
    text = plain(render_passives(_view(character_class="oraculo")).text)
    first, second = info.descriptions[:2]
    assert first in text and second in text
    assert text.index(first) < text.index(second)
    assert "\n" in text[text.index(first) + len(first) : text.index(second)]


def test_field_order_follows_the_rule_bonus_then_duration_then_the_rest():
    text = plain(render_passives(_view(character_class="errante")).text)
    labels = ("Bônus · ", "Duração · ", "Gera · ", "Consome · ")
    positions = [text.index(label) for label in labels]
    assert positions == sorted(positions)


# --- CA15 --------------------------------------------------------------------------
@pytest.mark.parametrize("character_class", CLASSES)
def test_character_without_path_sees_the_unlock_notice(character_class):
    screen = render_passives(_view(character_class=character_class, path=None))
    text = plain(screen.text)
    assert "🎭 Caminho" in text
    assert f"Nível {TRIAL_LEVEL}" in text
    assert TRIAL_LEVEL == 10


@pytest.mark.parametrize("path_id", tuple(PATH_DEFINITIONS))
def test_every_path_shows_its_passive_text_and_summary_from_paths_py(path_id):
    path = PATH_DEFINITIONS[path_id]
    screen = render_passives(_view(character_class=path.character_class, path=path_id))
    text = plain(screen.text)
    assert path.passive_name in text and path.name in text
    assert PATH_PASSIVE_TEXTS[path_id] in text
    assert path.passive_summary in text


def test_screen_is_read_only_navigation_with_back_to_character():
    screen = render_passives(_view())
    callbacks = [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]
    assert callbacks == ["character:root", "menu:back"]
    assert screen.parse_mode == "HTML"


# --- CA18 --------------------------------------------------------------------------
def _identity(**overrides):
    data = dict(
        name="Oppan",
        character_class="vigia",
        level=1,
        legacy_level=0,
        selected_title=None,
        guild_tag=None,
    )
    data.update(overrides)
    return IdentityView(**data)


def test_character_buttons_follow_the_fixed_order_and_legado_is_always_shown():
    screen = render_character(_identity(level=1, legacy_level=0))
    rows = [[b.text for b in row] for row in screen.keyboard.inline_keyboard]
    assert rows == [
        ["⚔️ Equipamentos", "💼 Inventário"],
        ["🧿 Artes", "🌳 Talentos"],
        ["🏛️ Legado", "🗂️ Doutrinas"],
        ["📜 Passivas", "🎨 Cosméticos"],
        ["📖 História", "🏆 Feitos"],
        ["🏠 Menu Principal"],
    ]
    assert ("📜 Passivas", "character:passives") in CHARACTER_BUTTONS
    assert ("🏛️ Legado", "legacy:root") in CHARACTER_BUTTONS
    for level, legacy in ((1, 0), (59, 0), (60, 0), (10, 2)):
        keyboard = render_character(_identity(level=level, legacy_level=legacy)).keyboard
        labels = [b.text for row in keyboard.inline_keyboard for b in row]
        assert "🏛️ Legado" in labels


# --- CA12 e CA16: fluxo real pelo despachante --------------------------------------
@pytest.mark.asyncio
async def test_passivas_button_opens_screen_and_back_returns_without_changing_character(database):
    actor = 891401
    await _seed_road(database, actor=actor)
    sessions = database[1]

    async def snapshot():
        async with sessions() as session:
            row = await session.scalar(select(Character).where(Character.telegram_id == actor))
            return (
                row.level,
                row.xp,
                row.hp,
                row.vigor,
                row.crowns,
                row.selected_path,
                row.combat_configuration_version,
            )

    before = await snapshot()
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(
        character_surfaces_router(CharacterSurfacesService(sessions, "ocaso"), {})
    )
    bot = Bot("123456:local-test-token")

    async def telegram_response(_bot, method, **_kwargs):
        if isinstance(method, (SendMessage, EditMessageText)):
            return TelegramMessage(
                message_id=getattr(method, "message_id", None) or 900,
                date=1,
                chat=Chat(id=actor, type="private"),
                from_user=User(id=123456, is_bot=True, first_name="Asterion"),
                text=method.text,
            )
        return True

    bot.session.make_request = AsyncMock(side_effect=telegram_response)
    await dispatcher.feed_raw_update(
        bot, callback_update("character:root", actor=actor, update_id=1)
    )
    screen = _last_screen(bot)
    passives = _button(screen, "📜 Passivas")
    assert passives.callback_data == "character:passives"
    await dispatcher.feed_raw_update(
        bot, callback_update(passives.callback_data, actor=actor, update_id=2)
    )
    screen = _last_screen(bot)
    assert "Passivas" in screen.text
    back = _button(screen, "↩️ Retornar")
    assert back.callback_data == "character:root"
    await dispatcher.feed_raw_update(
        bot, callback_update(back.callback_data, actor=actor, update_id=3)
    )
    assert "Personagem" in _last_screen(bot).text
    assert await snapshot() == before
    await bot.session.close()
