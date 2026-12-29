"""Reusable, data-driven presentation for the initial character creation flow."""

import json
import re
from dataclasses import dataclass
from html import escape
from importlib.resources import files
from uuid import UUID

from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.domain.creation import CLASSES, PROLOGUE, RACES, Creation

CATALOG = json.loads(
    files("asterion.bot").joinpath("creation_catalog.json").read_text(encoding="utf-8")
)
SCREENS = CATALOG["screens"]
RACE_CONTENT = CATALOG["races"]
CLASS_CONTENT = CATALOG["classes"]
GENDER_LABELS = ("🚹 Masculino", "🚺 Feminino")


# Kept as a small compatibility surface for callers/tests that need the
# player-facing copy without knowing the catalog shape.
COPY = dict(SCREENS)
for _key, _data in RACE_CONTENT.items():
    COPY[f"race:{_key}"] = _data["detail"]
for _key, _data in CLASS_CONTENT.items():
    COPY[f"class:{_key}"] = _data["detail"]


def _entity(kind: str, key: str) -> dict:
    return (RACE_CONTENT if kind == "race" else CLASS_CONTENT)[key]


def _label(kind: str, key: str) -> str:
    entity = _entity(kind, key)
    return f"{entity['emoji']} {entity['name']}"


def _pairs(buttons: list) -> list[list]:
    return [buttons[i : i + 2] for i in range(0, len(buttons), 2)]


def _with_class_passive(character_class: str, detail: str) -> str:
    """Acrescenta a passiva de classe (``🪄 Trama``) ao texto da classe."""
    from asterion.bot.passives_ui import resource_passive_paragraphs
    from asterion.domain.class_resources import CLASS_RESOURCES

    info = CLASS_RESOURCES.get(character_class)
    if info is None:
        return detail
    paragraphs = "\n\n".join(
        f"_{text}_" for text in resource_passive_paragraphs(character_class, info)
    )
    return f"{detail}\n\n{info.emoji} **{info.name}**\n\n{paragraphs}"


def _format_markup(text: str) -> str:
    """Convert the catalog's readable Markdown into Telegram-safe HTML."""
    text = escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return re.sub(r"_(.+?)_", r"<i>\1</i>", text)


class CreationCallback(CallbackData, prefix="cc"):
    draft: str
    version: int
    action: str

    @property
    def draft_id(self) -> UUID:
        return UUID(hex=self.draft)


@dataclass(frozen=True)
class Screen:
    text: str
    image_key: str
    keyboard: InlineKeyboardMarkup | None
    parse_mode: str | None = None
    # Stable seed for art that belongs to one encounter/activity. Screens
    # without a seed keep the normal random variant behavior.
    media_seed: str | None = None
    # Posição da variante da arte (dá a volta no fim). Usada onde a imagem troca a cada turno.
    media_variant: int | None = None
    # "<context>:<activity hex>" of an open, timed combat turn: ``present`` starts
    # the live countdown for it (Bloco UI 1 §7). None everywhere else.
    timer: str | None = None
    # Arte usada quando ``image_key`` não tem imagem configurada (ex.: criatura sem arte).
    fallback_image_key: str | None = None
    # Moldura mostrada por cima do retrato do jogador nesta tela (pré-visualização de
    # molduras), no lugar da moldura equipada. None nas demais telas.
    frame_preview: str | None = None
    # Dono do retrato (telegram id) quando a tela vai a outro chat, como a História no grupo.
    portrait_owner: int | None = None


def render(state: Creation) -> Screen:
    def button(label: str, action: str) -> InlineKeyboardButton:
        return InlineKeyboardButton(
            text=label,
            callback_data=CreationCallback(
                draft=state.id.hex,
                version=state.version,
                action=action,
            ).pack(),
        )

    rows = []
    step = state.step
    if step == PROLOGUE:
        from asterion.bot.prologue_ui import render_scene

        return render_scene("cinzas", seed=state.id.hex)
    # Race/class detail steps ("race:<key>", "class:<key>") are built below
    # from the catalog, so they have no entry in SCREENS.
    text = SCREENS.get(step, "")
    if step == "intro":
        rows = [
            [button("⚔️ Começar Jornada", "begin")],
            [button("🌐 Comunidade", "community")],
        ]
    elif step == "name":
        # Same Nome screen in every case; only the instruction line changes.
        # Rejected names and internal reasons are never shown.
        if state.error == "format":
            text = SCREENS["format"]
        elif state.error == "unavailable":
            text = SCREENS["name_unavailable"]
        else:
            text = SCREENS["name"]
    elif step == "gender":
        rows = [
            [button(label, f"g{i}") for i, label in enumerate(GENDER_LABELS)],
            [button("↩️ Retornar", "backname")],
        ]
    elif step == "race":
        # Um botão por linha: são 5 raças (número ímpar), então pares deixariam um sobrando.
        rows = [[button(_label("race", race), f"r{i}")] for i, race in enumerate(RACES)]
        rows.append([button("↩️ Retornar", "backgender")])
    elif step == "class":
        rows = _pairs([button(_label("class", cls), f"c{i}") for i, cls in enumerate(CLASSES)])
        rows.append([button("↩️ Retornar", "races")])
    elif step.startswith(("race:", "class:")):
        race_page = step.startswith("race:")
        kind = "race" if race_page else "class"
        key = step.split(":", 1)[1]
        data = _entity(kind, key)
        text = data["detail"]
        if not race_page:
            text = _with_class_passive(key, text)
        rows = [
            [button("✅ Confirmar", "choose")],
            [button("↩️ Retornar", "races" if race_page else "classes")],
        ]
    elif step == "confirm":
        race = _entity("race", state.race or RACES[0])
        klass = _entity("class", state.character_class or CLASSES[0])
        text = (
            f"{text}\n\n"
            f"👤 **Nome** · `{state.name or ''}`\n"
            f"🎭 **Gênero** · `{(state.gender or '').capitalize()}`\n"
            f"{race['emoji']} **Raça** · `{race['name']}`\n"
            f"⚜️ **Classe** · `{klass['name']}`"
        )
        rows = [
            [button("✅ Confirmar", "confirm")],
            [button("↩️ Voltar", "classes")],
        ]
    image_key = step
    if state.gender and step.startswith("race:"):
        image_key = f"char.{step.split(':')[1]}.{state.gender}"
    elif state.gender and state.race and step.startswith("class:"):
        image_key = f"char.{state.race}.{state.gender}.{step.split(':')[1]}"
    return Screen(
        _format_markup(text),
        image_key,
        InlineKeyboardMarkup(inline_keyboard=rows) if rows else None,
        "HTML",
        # Sem arte própria (``cc.asterion``), a apresentação usa a da tela Nome.
        fallback_image_key="name" if step == "intro" else None,
    )
