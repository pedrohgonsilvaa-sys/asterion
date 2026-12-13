"""Tela Passivas do Personagem (spec Recursos de Classe e Menu Passivas, Partes 3 e 4.2).

Só leitura: raça, Recurso de Classe e passiva do Caminho. Os números dos recursos vêm de
``domain.class_resources`` (as mesmas constantes do combate) e os da passiva do Caminho
vêm de ``domain.paths``; a descrição da raça é o texto do ``creation_catalog.json``.
"""

from __future__ import annotations

from html import escape

from asterion.application.character_surfaces import PassivesView
from asterion.bot.creation_ui import RACE_CONTENT, Screen, _format_markup
from asterion.bot.ui_format import back_home, blocks, field, keyboard
from asterion.domain.class_resources import (
    CLASS_RESOURCES,
    NO_PATH_NOTICE,
    PATH_PASSIVE_TEXTS,
    turns_label,
)
from asterion.domain.class_trials import TRIAL_LEVEL
from asterion.domain.paths import PATH_DEFINITIONS

PASSIVES_TITLE = "📜 <b>Passivas</b>"
PASSIVES_TEXT = (
    "Tudo o que age em você sem exigir um comando: o sangue da sua raça, o instinto moldado "
    "pela sua classe e a marca deixada pelo seu Caminho. São forças que caminham com você, "
    "silenciosas e constantes, definindo aquilo que você é mesmo quando não está lutando."
)
CLASS_LABELS = {
    "sentinela": "Sentinela",
    "errante": "Errante",
    "vigia": "Vigia",
    "tecelao": "Tecelão",
    "oraculo": "Oráculo",
    "luminar": "Luminar",
}


# Texto narrativo das passivas raciais (decisão 2026-12-10). Os números são os de
# ``creation_catalog.json``. Hemário e Velado vêm da spec v0.2.0 §4.2/4.3 (aprovados);
# os outros três são TEXTO PROVISÓRIO DO NARRATIVE-DESIGNER, a revisar.
RACE_PASSIVE_NARRATIVE = {
    "hemario": (
        "O sangue Hemário desperta quando o corpo se aproxima do fim. Ferido, você arranca "
        "vida de cada golpe com mais avidez. Com 40% de HP ou menos, o Vampirismo recebe "
        "+12%, limitado a 3% do seu HP Máximo por ação."
    ),
    "velado": (
        "O Véu ainda ecoa em quem nasceu do lado de lá. O que te fortalece demora a se "
        "apagar, e o que tenta te enfraquecer custa a se firmar. Buffs elegíveis com 2 "
        "turnos ou mais duram mais em você, e Debuffs elegíveis têm mais dificuldade de "
        "se fixar."
    ),
    # texto provisório do narrative-designer
    "remanescente": (
        "Quem sobreviveu às rupturas aprendeu a ceder sem quebrar. Seu corpo se ajusta ao "
        "que a estrada pede: +1,5% de HP Máximo, ATQ, DEF e AGI. PER, Crítico, Esquiva e "
        "Bloqueio ficam como estão."
    ),
    # texto provisório do narrative-designer
    "cinereo": (
        "O vento e a cinza ensinaram o seu povo a esperar o golpe de pé. Ao Defender, você "
        "absorve mais do impacto: a redução de dano vai de 45% para 52%, e de 30% para 37% "
        "durante a Ruptura Final."
    ),
    # texto provisório do narrative-designer
    "alvorano": (
        "A luz chega primeiro aos Alvoranos, e eles chegam logo depois. Você se move antes "
        "do perigo: +5% de AGI, e Debuffs Numéricos removíveis perdem 12% de magnitude. "
        "A duração dos efeitos não muda."
    ),
}


def _race_section(race: str | None) -> str | None:
    content = RACE_CONTENT.get(race or "")
    if content is None:
        return None
    passive = content["passive"]
    heading = f"{passive['emoji']} <b>{escape(passive['name'])} · {escape(content['name'])}</b>"
    narrative = RACE_PASSIVE_NARRATIVE.get(race or "")
    if narrative is not None:
        return blocks(heading, f"<i>{escape(narrative)}</i>")
    return blocks(heading, _format_markup(passive["description"]))


def _resource_section(character_class: str, selected_path: str | None) -> str | None:
    info = CLASS_RESOURCES.get(character_class)
    if info is None:
        return None
    heading = (
        f"{info.emoji} <b>{escape(info.name)} · "
        f"{escape(CLASS_LABELS.get(character_class, character_class.title()))}</b>"
    )
    # Ordem da spec 4.0: Bônus, Duração e, depois, o restante.
    fields = [
        field("⚔️", "Bônus", info.bonus_for(selected_path)),
        field("⏳", "Duração", turns_label(info.duration)),
        field("✨", "Gera", info.generates),
        field("💥", "Consome", info.consumes),
        *(field(emoji, label, value) for emoji, label, value in info.extras),
    ]
    descriptions = "\n\n".join(f"<i>{escape(text)}</i>" for text in info.descriptions)
    return blocks(heading, descriptions, "\n".join(fields))


def _path_section(character_class: str, selected_path: str | None) -> str:
    path = PATH_DEFINITIONS.get(selected_path or "")
    if path is None:
        info = CLASS_RESOURCES.get(character_class)
        notice = NO_PATH_NOTICE.format(
            level=TRIAL_LEVEL,
            possessive=info.possessive if info else "o seu",
            resource=info.name if info else "recurso de classe",
        )
        return blocks("🎭 <b>Caminho</b>", f"<i>{escape(notice)}</i>")
    heading = f"{path.emoji} <b>{escape(path.passive_name)} · {escape(path.name)}</b>"
    return blocks(
        heading,
        f"<i>{escape(PATH_PASSIVE_TEXTS[path.path_id])}</i>",
        field("⚔️", "Efeito", path.passive_summary),
    )


def render_passives(view: PassivesView) -> Screen:
    text = blocks(
        PASSIVES_TITLE,
        f"<i>{escape(PASSIVES_TEXT)}</i>",
        _race_section(view.race),
        _resource_section(view.character_class, view.selected_path),
        _path_section(view.character_class, view.selected_path),
    )
    return Screen(text, "character", keyboard(*back_home("character:root")), "HTML")
