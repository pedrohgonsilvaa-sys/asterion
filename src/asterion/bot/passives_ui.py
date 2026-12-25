"""Tela Passivas do Personagem (spec Recursos de Classe e Menu Passivas, Partes 3 e 4.2).

Só leitura: raça, Recurso de Classe e passiva do Caminho. Os números dos recursos vêm de
``domain.class_resources`` (as mesmas constantes do combate) e os da passiva do Caminho
vêm de ``domain.paths``; a descrição da raça é o texto do ``creation_catalog.json``.
"""

from __future__ import annotations

import re
from html import escape

from asterion.application.character_surfaces import PassivesView
from asterion.bot.creation_ui import RACE_CONTENT, Screen, _format_markup
from asterion.bot.ui_format import back_home, blocks, field, keyboard, page_bounds, page_nav
from asterion.domain.class_resources import (
    CLASS_RESOURCES,
    PATH_PASSIVE_TEXTS,
    TRAMA_BONUS_BASE,
    TRAMA_DURATION,
    signed_percent,
)
from asterion.domain.class_trials import TRIAL_LEVEL
from asterion.domain.paths import PATH_DEFINITIONS

PASSIVES_TITLE = "📜 <b>Passivas</b>"
PASSIVES_TEXT = (
    "Tudo o que age em você sem exigir um comando: o sangue da sua raça, o instinto moldado "
    "pela sua classe e a marca deixada pelo seu Caminho. São forças que caminham com você, "
    "silenciosas e constantes, definindo aquilo que você é mesmo quando não está lutando."
)
# Molde: cada passiva é um título ``nome · categoria`` seguido de um texto em itálico.
TRAMA_TEXT = (
    "Toda Arte do Tecelão deixa no campo um fio de energia suspenso — seja de **Dano, Cura ou "
    "Barreira**. Ao conjurar uma Arte diferente, o Tecelão pode puxar esse fio, consumindo-o "
    "para fortalecer a nova manifestação e conceder **{bonus} de poder por {turns} turnos**. "
    "Mas fios não suportam a repetição: ao conjurar a mesma Arte novamente, o fio se desfaz, "
    "perdendo sua força antes que possa ser aproveitado."
)
NO_PATH_TEXT = (
    "Seu Caminho ainda permanece oculto, aguardando o momento certo para se revelar. No "
    "**Nível {level}**, ele desperta e passa a moldar a forma como {possessive} **{resource}** "
    "se manifesta, alterando aquilo que você é capaz de fazer com {pronoun}."
)


# Texto narrativo das passivas raciais. Hemário segue o molde aprovado; os números são os
# do ``creation_catalog.json``. Os outros são TEXTO PROVISÓRIO DO NARRATIVE-DESIGNER, a revisar.
RACE_PASSIVE_NARRATIVE = {
    "hemario": (
        "O sangue Hemário desperta quando o corpo se aproxima do fim. À beira da morte, cada "
        "golpe se torna uma oportunidade de arrancar vida do inimigo. Enquanto estiver com "
        "**40% de HP ou menos**, seu **Vampirismo recebe +10%**, permitindo recuperar mais "
        "vitalidade a cada ataque, limitado a **2,5% do seu HP Máximo por ação**."
    ),
    "velado": (
        "O Véu ainda ecoa em quem nasceu do lado de lá. O que te fortalece demora a se "
        "apagar, e o que tenta te enfraquecer custa a se firmar. Alguns golpes atravessam só a "
        "sua sombra: **+2% de Esquiva**. **Buffs elegíveis com 2 "
        "turnos ou mais duram mais** em você, e **Debuffs elegíveis têm mais dificuldade de "
        "se fixar**."
    ),
    # texto provisório do narrative-designer
    "remanescente": (
        "Quem sobreviveu às rupturas aprendeu a ceder sem quebrar. Seu corpo se ajusta ao "
        "que a estrada pede: **+1% de HP Máximo, ATQ, DEF e AGI**. PER, Crítico, Esquiva e "
        "Bloqueio ficam como estão."
    ),
    # texto provisório do narrative-designer
    "cinereo": (
        "O vento e a cinza ensinaram o seu povo a esperar o golpe de pé: **+3% de DEF**. Ao "
        "Defender, você "
        "absorve mais do impacto: a redução de dano vai de **45% para 52%**, e de **30% para 37%** "
        "durante a Ruptura Final."
    ),
    # texto provisório do narrative-designer
    "alvorano": (
        "A luz chega primeiro aos Alvoranos, e eles chegam logo depois. Você se move antes "
        "do perigo: **+5% de AGI**, e Debuffs Numéricos removíveis perdem **12% de magnitude**. "
        "A duração dos efeitos não muda."
    ),
}


def _titled(emoji: str, name: str) -> str:
    """``🦇 **Fome Hemária**``, o título de cada passiva (sem subtipo, pedido do Pedro)."""
    return f"{emoji} <b>{escape(name)}</b>"


def _race_section(race: str | None) -> str | None:
    content = RACE_CONTENT.get(race or "")
    if content is None:
        return None
    passive = content["passive"]
    heading = _titled(passive["emoji"], passive["name"])
    narrative = RACE_PASSIVE_NARRATIVE.get(race or "")
    if narrative is not None:
        return blocks(heading, f"<i>{_format_markup(narrative)}</i>")
    return blocks(heading, _format_markup(passive["description"]))


def resource_passive_paragraphs(character_class: str, info) -> list[str]:
    """Parágrafos da passiva de classe, em Markdown simples (``**negrito**``)."""
    if character_class == "tecelao":
        # Números reais do sistema (bônus e duração da Trama), não valores fixos no texto.
        return [TRAMA_TEXT.format(bonus=signed_percent(TRAMA_BONUS_BASE), turns=TRAMA_DURATION)]
    return list(info.descriptions)


def _resource_text(character_class: str, info) -> str:
    paragraphs = resource_passive_paragraphs(character_class, info)
    return "\n\n".join(f"<i>{_format_markup(text)}</i>" for text in paragraphs)


def _resource_section(character_class: str, selected_path: str | None) -> str | None:
    info = CLASS_RESOURCES.get(character_class)
    if info is None:
        return None
    heading = _titled(info.emoji, info.name)
    # Bônus, Duração, Gera e Consome saíram desta tela (pedido do Pedro): quem precisa deles
    # os lê na criação de personagem. Só os campos extras da classe continuam aqui.
    fields = [field(emoji, label, value) for emoji, label, value in info.extras]
    return blocks(heading, _resource_text(character_class, info), "\n".join(fields))


def _path_text(text: str) -> str:
    """Itálico, com a última frase (o efeito do Caminho) em negrito."""
    *flavor, effect = re.split(r"(?<=[.!?]) ", text)
    bold = f"<b>{escape(effect)}</b>"
    return f"<i>{escape(' '.join(flavor))} {bold}</i>" if flavor else f"<i>{bold}</i>"


def _path_section(character_class: str, selected_path: str | None) -> str:
    path = PATH_DEFINITIONS.get(selected_path or "")
    if path is None:
        info = CLASS_RESOURCES.get(character_class)
        resource = info.name if info else "Recurso de Classe"
        possessive = info.possessive if info else "o seu"
        feminine = possessive == "a sua"
        notice = NO_PATH_TEXT.format(
            level=TRIAL_LEVEL,
            possessive="sua" if feminine else "seu",
            resource=resource,
            pronoun="ela" if feminine else "ele",
        )
        return blocks("🎭 <b>Caminho</b>", f"<i>{_format_markup(notice)}</i>")
    # Com caminho escolhido, o título é o nome da passiva e a palavra "Caminho" fica ao lado.
    heading = f"{path.emoji} <b>{escape(path.passive_name)}</b> · <code>Caminho</code>"
    return blocks(
        heading,
        _path_text(PATH_PASSIVE_TEXTS[path.path_id]),
        field("⚔️", "Efeito", path.passive_summary),
    )


PASSIVES_PAGES = 3
PASSIVES_PAGE_CALLBACK = "character:passives:{page}"


def render_passives(view: PassivesView, page: int = 0) -> Screen:
    """Tela Passivas em 3 páginas (Raça, Classe e Caminho).

    Cada página cabe na legenda da imagem do Telegram (até 1024 letras), então a mensagem
    é editada na própria tela e a imagem continua aparecendo.
    """
    page, pages, _ = page_bounds(PASSIVES_PAGES, page, 1)
    # Cada página abre com o título e a descrição geral, como no modelo aprovado pelo Pedro.
    intro = blocks(PASSIVES_TITLE, f"<i>{escape(PASSIVES_TEXT)}</i>")
    parts = [
        blocks(intro, _race_section(view.race)),
        blocks(intro, _resource_section(view.character_class, view.selected_path)),
        blocks(intro, _path_section(view.character_class, view.selected_path)),
    ]
    text = parts[page]
    navigation = page_nav(page, pages, lambda target: PASSIVES_PAGE_CALLBACK.format(page=target))
    rows = [navigation, *back_home("character:root")]
    return Screen(text, "character", keyboard(*rows), "HTML")
