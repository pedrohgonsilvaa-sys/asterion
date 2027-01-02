"""Telegram presentation for character status and acquired knowledge."""

from __future__ import annotations

from decimal import Decimal

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.character_surfaces import (
    AchievementView,
    AttributesView,
    BestiaryRecordView,
    CodexEntryView,
    KnowledgeView,
    ProfileView,
)
from asterion.application.knowledge_catalog import (
    ACHIEVEMENT_CATEGORIES,
    ACHIEVEMENT_CATEGORY_DESCRIPTIONS,
    ACHIEVEMENTS,
    ALTOS_REGION_ID,
    ALTOS_REGION_LABEL,
    CODEX_CATEGORY_ORDER,
    CODEX_ENTRIES,
    CONFINS_REGION_ID,
    CONFINS_REGION_LABEL,
    CR01_BESTIARY_GROUP,
    CR01_BESTIARY_LABEL,
    CREATURE_PRESENTATION,
    LOCATION_LABELS,
    NARETH_REGION_ID,
    NARETH_REGION_LABEL,
    TDO_REGION_ID,
    TDO_REGION_LABEL,
    VARZEAS_REGION_ID,
    VARZEAS_REGION_LABEL,
    VDE_REGION_ID,
    VDE_REGION_LABEL,
    VEU_BESTIARY_GROUP,
    VEU_BESTIARY_LABEL,
)
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import (
    BACK_LABEL,
    back_home,
    home,
    legacy_line,
    number,
    options,
    page_bounds,
    page_nav,
    rewards,
)
from asterion.bot.world_ui import CLASS_EMOJI
from asterion.domain.achievement_rewards import ACHIEVEMENT_REWARDS, reward_materials
from asterion.domain.achievement_texts import ACHIEVEMENT_DESCRIPTIONS
from asterion.domain.item_names import display_name, material_emoji
from asterion.domain.paths import PATH_DEFINITIONS
from asterion.domain.professions import MATERIAL_NAMES

CLASS_NAMES = {
    "sentinela": "Sentinela",
    "errante": "Errante",
    "vigia": "Vigia",
    "tecelao": "Tecelão",
    "oraculo": "Oráculo",
    "luminar": "Luminar",
}
PATH_LABELS = {path_id: definition.name for path_id, definition in PATH_DEFINITIONS.items()}
CODEX_CATEGORY_KEYS = {
    "world": "w",
    "regions": "r",
    "peoples": "p",
    "figures": "f",
    "history": "h",
    "mysteries": "m",
    "chronicles": "c",
}
CODEX_CATEGORY_BY_KEY = {value: key for key, value in CODEX_CATEGORY_KEYS.items()}


def _slug(value: str) -> str:
    return value.replace("-", "_")


def _entry_keys() -> dict[str, str]:
    """Short callback keys: the last id segment, or the last two when that one repeats."""
    last = [entry.entry_id.rsplit(".", 1)[-1] for entry in CODEX_ENTRIES]
    keys = {}
    for entry, tail in zip(CODEX_ENTRIES, last, strict=True):
        if last.count(tail) > 1:
            tail = "_".join(entry.entry_id.rsplit(".", 2)[-2:])
        keys[entry.entry_id] = _slug(tail)
    return keys


CODEX_ENTRY_KEYS = _entry_keys()
CODEX_ENTRY_BY_KEY = {value: key for key, value in CODEX_ENTRY_KEYS.items()}
ACHIEVEMENT_CATEGORY_KEYS = {
    key: str(index) for index, (key, _) in enumerate(ACHIEVEMENT_CATEGORIES)
}
ACHIEVEMENT_CATEGORY_BY_KEY = {value: key for key, value in ACHIEVEMENT_CATEGORY_KEYS.items()}


def _button(label: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=label, callback_data=callback)


def _keyboard(rows: list[list[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _format_number(value: int | Decimal) -> str:
    number = Decimal(value)
    if number == number.to_integral_value():
        return f"{int(number):,}".replace(",", ".")
    rendered = format(number.normalize(), "f")
    whole, dot, fractional = rendered.partition(".")
    whole = f"{int(whole):,}".replace(",", ".")
    return f"{whole},{fractional}" if dot else whole


def _identity(name: str, level: int, character_class: str, selected_path: str | None) -> list[str]:
    class_name = CLASS_NAMES.get(character_class, character_class)
    path_name = PATH_LABELS.get(selected_path or "")
    class_line = class_name + (f" · {path_name}" if path_name else "")
    return [f"{name} · Nv. {level}", class_line]


def render_attributes(view: AttributesView) -> Screen:
    lines = [
        "📈 Atributos",
        "",
        "Força, resistência e instinto são moldados por tudo aquilo que seu personagem aprende, "
        "veste e aperfeiçoa.",
        "",
        *_identity(view.name, view.level, view.character_class, view.selected_path),
        "",
        f"❤️ HP · {_format_number(view.hp)}/{_format_number(view.max_hp)}",
        f"⚡ Vigor · {view.vigor}/{view.max_vigor}",
        "",
        f"⚔️ ATQ · {_format_number(view.attack)}",
        f"🛡️ DEF · {_format_number(view.defense)}",
        f"💨 AGI · {_format_number(view.agility)}",
        f"🗡️ PRE · {_format_number(view.perception)}",
        "",
        f"💥 Crítico · {_format_number(view.critical)}%",
        f"💨 Esquiva · {_format_number(view.evasion)}%",
        f"🛡️ Bloqueio · {_format_number(view.block)}%",
    ]
    keyboard = _keyboard([[_button("← Personagem", "character:root")]])
    return Screen("\n".join(lines), "character", keyboard, parse_mode="HTML")


# Especificação consolidada 2026-11-26, Parte IV §1: não existe mais tela Perfil;
# História é a tela acessível direto pelo Personagem.
HISTORY_TITLE = "📖 História"
HISTORY_TEXT = (
    "Toda estrada tem quem a lembre. Escreva quem você era antes das cinzas, o que perdeu "
    "no caminho e o que ainda procura em Asterion."
)
HISTORY_EMPTY = "⚠️ Nenhuma história escrita ainda."
HISTORY_WRITE = "✍️ Escrever História"
HISTORY_REWRITE = "✍️ Reescrever História"
HISTORY_SHARE = "📣 Divulgar História"
HISTORY_WRITE_TITLE = "✍️ Escrever História"
HISTORY_TITLE_TEXT = (
    "Toda história começa por um nome. Escolha o título que vai abrir o relato do seu "
    "personagem."
)
HISTORY_TITLE_INPUT = (
    "O título é o que aparece primeiro quando alguém abre o seu relato, então escolha "
    "palavras que resumam quem você foi. Envie no chat o título da sua história, com "
    "5 a 16 caracteres."
)
HISTORY_STORY_TEXT = (
    "Agora conte o resto: de onde você veio, o que as cinzas levaram e o que ainda mantém "
    "você de pé."
)
HISTORY_STORY_INPUT = (
    "Escreva como se cada linha fosse ser lembrada por quem a ler. Envie no chat a sua "
    "história, com até 1.200 caracteres e sem links ou menções."
)
HISTORY_SHARED = "📣 História divulgada no Chat Global."
HISTORY_SHARE_DAILY = "⚠️ Você já divulgou sua história hoje. Tente de novo amanhã."
HISTORY_COPY_TEXT = "Copie o texto abaixo e publique no Chat Global da Comunidade:"


def _italic_notice(notice: str) -> str:
    """Aviso em parágrafo itálico, sem o emoji ⚠️ (o texto já diz o que houve)."""
    from html import escape

    return f"<i>{escape(notice.removeprefix('⚠️ '))}</i>"


def render_history(
    view: ProfileView, *, writing: bool = False, notice: str | None = None
) -> Screen:
    """História do personagem; ``writing`` é o fluxo de escrita: primeiro o título, depois
    a História, cada um em sua própria mensagem. ``notice`` é um aviso só."""
    from html import escape

    if writing:
        title_step = view.history_step == "title"
        parts = [
            f"<b>{escape(HISTORY_WRITE_TITLE)}</b>",
            f"<i>{escape(HISTORY_TITLE_TEXT if title_step else HISTORY_STORY_TEXT)}</i>",
        ]
        if notice:
            parts.append(_italic_notice(notice))
        parts.append(f"<i>{escape(HISTORY_TITLE_INPUT if title_step else HISTORY_STORY_INPUT)}</i>")
        rows = back_home("character:profile")
        return Screen("\n\n".join(parts), "character", _keyboard(rows), parse_mode="HTML")
    parts = [f"<b>{escape(HISTORY_TITLE)}</b>", f"<i>{escape(HISTORY_TEXT)}</i>"]
    if view.history:
        story = f"<blockquote>{escape(view.history)}</blockquote>"
        if view.history_title:
            story = f"📜 <b>{escape(view.history_title)}</b>\n\n{story}"
        parts.append(story)
    else:
        parts.append(_italic_notice(HISTORY_EMPTY))
    if notice:
        parts.append(_italic_notice(notice))
    rows = [
        [
            _button(
                HISTORY_REWRITE if view.history else HISTORY_WRITE,
                f"profile:edit:{_base36(view.revision)}",
            )
        ]
    ]
    if view.history:
        rows.append([_button(HISTORY_SHARE, "profile:share")])
    rows.extend(back_home("character:root"))
    return Screen("\n\n".join(parts), "character", _keyboard(rows), parse_mode="HTML")


def history_post_text(view: ProfileView, *, max_visible: int | None = None) -> str:
    """Mensagem publicada no grupo: título, corpo da História e a assinatura do autor.

    Com ``max_visible``, a História é cortada (com "…") até o texto visível caber nesse
    limite, como a legenda de uma foto.
    """
    import re
    from html import escape, unescape

    tag = f"<code>[{escape(view.guild_tag)}]</code> " if view.guild_tag else ""
    rank = (
        legacy_line(view.legacy_level, view.level)
        if view.legacy_level > 0
        else f"✨ <code>Nv. {view.level}</code>"
    )
    emoji = CLASS_EMOJI.get(view.character_class, "👤")
    signature = f"{emoji} {tag}<b>{escape(view.name)}</b>\n{rank}"

    def build(text: str) -> str:
        head = f"📜 <b>{escape(view.history_title)}</b>\n\n" if view.history_title else ""
        return f"{head}<blockquote>{escape(text)}</blockquote>\n\n{signature}"

    def visible(text: str) -> int:
        return len(unescape(re.sub(r"<[^>]+>", "", text)))

    history = view.history or ""
    post = build(history)
    if max_visible is None:
        return post
    while visible(post) > max_visible and history:
        overflow = visible(post) - max_visible
        history = history[: max(0, len(history) - overflow - 1)].rstrip() + "…"
        post = build(history)
        if history == "…":
            break
    return post


def render_history_copy(view: ProfileView) -> Screen:
    """Sem Chat Global configurado: o texto para copiar, como o Divulgar do Mercado."""
    return Screen(
        f"{HISTORY_COPY_TEXT}\n\n{history_post_text(view)}",
        "character",
        _keyboard(back_home("character:profile")),
        parse_mode="HTML",
    )


def render_profile(view: ProfileView) -> Screen:
    """Compatibilidade com ``/perfil``: abre a tela de História."""
    return render_history(view)


# Contrato Mestre de Telas UI v1.0.0 §20 e auditoria visual, Fase C3 §23: Códice.
CODEX_TEXT = (
    "Tudo o que você aprende pelo caminho fica escrito aqui, com a sua letra. O Códice não "
    "guarda o que você não viu: cada página nasce de um lugar pisado, de uma conversa ouvida "
    "ou de uma criatura que você enfrentou e sobreviveu para contar."
)
CODEX_IMAGE = "menu.codice"
# category_id → (botão, título, descrição)
CODEX_CATEGORY_SCREENS = {
    "world": (
        "🌌 Mundo",
        "🌌 Mundo e Cosmologia",
        "O que se sabe sobre Asterion, o Véu e as leis que mantêm o mundo de pé, ou que um "
        "dia mantiveram.",
    ),
    "regions": (
        "🗺️ Regiões",
        "🗺️ Regiões e Locais",
        "As terras que você atravessou, com os lugares que encontrou e o que aprendeu em cada "
        "um deles.",
    ),
    "peoples": (
        "👥 Povos",
        "👥 Povos e Facções",
        "Gente que vive, resiste ou conspira em Asterion: os povos, as ordens e as facções "
        "que cruzaram o seu caminho.",
    ),
    "figures": (
        "👤 Figuras",
        "👤 Figuras",
        "Nomes que pesam. Pessoas cuja história você ouviu, ou ajudou a escrever.",
    ),
    "history": (
        "📜 História",
        "📜 História e Acontecimentos",
        "O que aconteceu antes de você chegar e o que acontece agora, com as causas e o "
        "preço de cada coisa.",
    ),
    "mysteries": (
        "🌀 Mistérios",
        "🌀 Mistérios e Fenômenos",
        "O que não tem explicação simples: fenômenos, sinais e verdades que você descobriu "
        "por conta própria.",
    ),
    "chronicles": (
        "📖 Crônicas",
        "📖 Crônicas",
        "O que ficou das Crônicas que você viveu: os acontecimentos que agora fazem parte da "
        "sua história.",
    ),
}
CODEX_BACK = BACK_LABEL
CODEX_BESTIARY = "🐾 Bestiário"


# Códice category -> key of its button art in assets/menu (see asset_catalog._MENU_ART).
CODEX_CATEGORY_ART = {
    "world": "menu.codice.mundo",
    "regions": "menu.codice.locais",
    "peoples": "menu.codice.povos",
    "figures": "menu.codice.figuras",
    "history": "menu.codice.historia",
    "mysteries": "menu.codice.misterios",
    "chronicles": "menu.codice.cronicas",
}


def _codex_screen(
    title: str, description: str | None, rows, image: str = CODEX_IMAGE
) -> Screen:
    from html import escape

    parts = [f"<b>{escape(title)}</b>"]
    if description:
        parts.append(f"<i>{escape(description)}</i>")
    return Screen("\n\n".join(parts), image, _keyboard(rows), parse_mode="HTML")


def render_codex_root(view: KnowledgeView) -> Screen:
    """Raiz do Códice: as sete categorias e o Bestiário, em pares (Fase C3 §23)."""
    buttons = [
        _button(CODEX_CATEGORY_SCREENS[category_id][0], f"kb:c:{CODEX_CATEGORY_KEYS[category_id]}")
        for category_id, _label in CODEX_CATEGORY_ORDER
    ]
    # Bestiário é sistema próprio, não categoria do Códice: fecha o último par.
    buttons.append(_button(CODEX_BESTIARY, "kb:b"))
    rows = [*options(buttons), home()]
    return _codex_screen("📖 Códice de Asterion", CODEX_TEXT, rows)


def render_codex_category(view: KnowledgeView, category: str) -> Screen:
    """Categoria: descrição e só o que foi descoberto; vazia, só descrição e os retornos."""
    if category not in CODEX_CATEGORY_SCREENS:
        return render_codex_root(view)
    _button_label, title, description = CODEX_CATEGORY_SCREENS[category]
    rows: list[list[InlineKeyboardButton]] = []
    regions = _known_codex_regions(view) if category == "regions" else []
    # Entries without a Local (the Crônica's) are listed after the Regions.
    entries = [
        entry
        for entry in view.codex_entries
        if entry.category == category and entry.location_id is None
    ]
    for region_id, region_label in regions:
        rows.append([_button(_short_label(region_label), f"kb:r:{region_id}")])
    for entry in entries:
        rows.append([_button(entry.title, f"kb:e:{CODEX_ENTRY_KEYS[entry.entry_id]}")])
    rows.extend(back_home("kb:cd"))
    return _codex_screen(title, description, rows, CODEX_CATEGORY_ART.get(category, CODEX_IMAGE))


# Dados reais da Região, da Fonte Regional vigente (Terras do Ocaso v1.0.18 FINAL, §1).
# Sem a Região Chefe, que é spoiler e fica para decisão do autor.
REGION_SUMMARY = {
    TDO_REGION_ID: (
        "Faixa recomendada: Nv.1–10 · Saída: Nv.11 para os Vales dos Enforcados · "
        "Campanha: As Cinzas da Ruptura"
    ),
}


def render_codex_region(view: KnowledgeView, region_id: str) -> Screen:
    region_labels = _region_labels()
    if region_id not in region_labels:
        return render_codex_category(view, "regions")
    locations = _locations_in_region(view, region_id)
    if not locations:
        return render_codex_category(view, "regions")
    rows = [
        [_button(entry.title, f"kb:l:{CODEX_ENTRY_KEYS[entry.entry_id]}")]
        for entry in locations
    ]
    rows.extend(back_home("kb:c:r"))
    return _codex_screen(
        _short_label(region_labels[region_id]),
        REGION_SUMMARY.get(region_id),
        rows,
        CODEX_CATEGORY_ART["regions"],
    )


def render_codex_detail(view: KnowledgeView, entry: CodexEntryView) -> Screen:
    from html import escape

    if entry not in view.codex_entries:
        return render_codex_root(view)
    parts = [f"📖 <b>{escape(entry.title)}</b>"]
    if entry.location_id and LOCATION_LABELS.get(entry.location_id):
        parts.append(f"<i>{escape(LOCATION_LABELS[entry.location_id])}</i>")
    for fragment in entry.fragments:
        parts.append(f"📜 <b>{escape(fragment.title)}</b>\n{escape(fragment.text)}")
    region_id = _codex_region_id(entry.location_id) if entry.location_id else None
    parent = (
        f"kb:r:{region_id}"
        if region_id in _region_labels()
        else f"kb:c:{CODEX_CATEGORY_KEYS[entry.category]}"
    )
    return Screen("\n\n".join(parts), CODEX_IMAGE, _keyboard(back_home(parent)), parse_mode="HTML")


# Auditoria visual, Fase C3 (seção N e 2ª revisão §6 e §10.3): Bestiário.
BESTIARY_TITLE = "🐾 Bestiário"
BESTIARY_TEXT = (
    "Cada criatura que cruzou o seu caminho deixou alguma coisa para trás: um rastro, uma "
    "cicatriz, uma lição. Aqui fica o que você aprendeu sobre elas, Região por Região. "
    "Quanto mais você as enfrenta, mais as páginas se enchem: primeiro um vulto, depois o "
    "nome, os hábitos e, por fim, cada golpe que elas sabem dar."
)
BESTIARY_EMPTY = "🚫 Nenhuma criatura registrada ainda."
BESTIARY_IMAGE = "menu.codice.bestiario"
BESTIARY_PER_PAGE = 5
BESTIARY_STAGE_EMOJI = {
    "observed": "👁️",
    "known": "📘",
    "studied": "🔬",
    "dominated": "👑",
}
# 2ª revisão §6.2: cada Região tem a sua descrição; as outras usam a frase da seção N.1.
BESTIARY_REGION_TEXT = {
    TDO_REGION_ID: (
        "Nas Terras do Ocaso, a fuligem cobre tudo, e o que vive ali aprendeu a caçar no "
        "escuro. Estas são as criaturas que você já encontrou entre as cinzas: algumas não "
        "passaram de vultos na fumaça, outras você já reconhece pelo cheiro antes mesmo de "
        "vê-las."
    ),
    VDE_REGION_ID: (
        "Nos Vales dos Enforcados, o vento ainda balança cordas que ninguém lembra de ter "
        "atado. As criaturas daqui se acostumaram com os mortos e não têm pressa: esperam, "
        "observam e só se mostram quando a presa já está cansada."
    ),
}


def _creature_emoji(creature_id: str) -> str:
    from asterion.bot.road_combat_text import ROAD_CREATURE_TEXT

    text = ROAD_CREATURE_TEXT.get(creature_id)
    return text.emoji if text else "🐾"


def render_bestiary_root(view: KnowledgeView) -> Screen:
    from html import escape

    parts = [f"<b>{escape(BESTIARY_TITLE)}</b>", f"<i>{escape(BESTIARY_TEXT)}</i>"]
    regions = _known_bestiary_regions(view)
    rows = []
    if not regions:
        parts.append(BESTIARY_EMPTY)
    else:
        parts.append(
            "\n".join(
                _bold_label(label)
                + f" · <code>{count} {'Criatura' if count == 1 else 'Criaturas'}</code>"
                for _region_id, label, count in regions
            )
        )
        rows = [[_button(label, f"kb:br:{region_id}")] for region_id, label, _count in regions]
    rows.extend(back_home("kb:cd"))
    return Screen("\n\n".join(parts), BESTIARY_IMAGE, _keyboard(rows), parse_mode="HTML")


def render_bestiary_region(view: KnowledgeView, region_id: str, page: int = 0) -> Screen:
    from html import escape

    region_labels = _bestiary_labels()
    if region_id not in region_labels:
        return render_bestiary_root(view)
    records = _bestiary_in_region(view, region_id)
    if not records:
        return render_bestiary_root(view)
    page, pages, start = page_bounds(len(records), page, BESTIARY_PER_PAGE)
    shown = records[start : start + BESTIARY_PER_PAGE]
    label = _short_label(region_labels[region_id])
    description = BESTIARY_REGION_TEXT.get(
        region_id, f"As criaturas que você conheceu em {_plain_label(label)}."
    )
    parts = [_bold_label(label), f"<i>{escape(description)}</i>"]
    if pages > 1:
        parts.append(f"📄 <b>Página</b> · <code>{page + 1}/{pages}</code>")
    parts.append(
        "\n\n".join(
            f"{_creature_emoji(record.creature_id)} <b>{escape(record.name)}</b>\n"
            f"{BESTIARY_STAGE_EMOJI.get(record.stage, '👁️')} "
            f"<code>{escape(record.stage_label)}</code>"
            for record in shown
        )
    )
    rows = [
        [
            _button(
                f"{_creature_emoji(record.creature_id)} {record.name}",
                f"kb:be:{_slug(record.creature_id)}",
            )
        ]
        for record in shown
    ]
    navigation = page_nav(page, pages, lambda target: f"kb:br:{region_id}:{target}")
    if navigation:
        rows.append(navigation)
    rows.extend(back_home("kb:b"))
    return Screen("\n\n".join(parts), BESTIARY_IMAGE, _keyboard(rows), parse_mode="HTML")


def render_bestiary_detail(view: KnowledgeView, record: BestiaryRecordView) -> Screen:
    from html import escape

    if record not in view.bestiary:
        return render_bestiary_root(view)
    presentation = CREATURE_PRESENTATION.get(record.creature_id)
    region_labels = _bestiary_labels()
    region_id = presentation.region_id if presentation else TDO_REGION_ID
    region = _plain_label(_short_label(region_labels.get(region_id, TDO_REGION_LABEL)))
    parts = [f"{_creature_emoji(record.creature_id)} <b>{escape(record.name)}</b>"]
    if record.note:
        parts.append(f"<i>{escape(record.note)}</i>")
    parts.append(
        f"📖 <b>Registro</b> · <code>{escape(record.stage_label)}</code>\n"
        f"🗺️ <b>Região</b> · <code>{escape(region)}</code>"
    )

    def section(heading: str, lines: list[str]) -> None:
        if lines:
            parts.append(f"{heading}\n\n" + "\n".join(lines))

    section(
        "🏞️ <b>Habitat:</b>",
        [
            f"📍 <code>{escape(LOCATION_LABELS[location_id])}</code>"
            for location_id in record.habitats
            if location_id in LOCATION_LABELS
        ],
    )
    if record.stage in {"known", "studied", "dominated"}:
        section(
            "🧱 <b>Materiais:</b>",
            [
                f"{material_emoji(material)} <code>{escape(material)}</code>"
                for material in record.materials
            ],
        )
    if record.stage in {"studied", "dominated"}:
        heading = "Notas de Campo" if record.stage == "dominated" else "Artes Observadas"
        section(
            f"📓 <b>{heading}:</b>",
            [f"📝 <code>{escape(name)}</code>" for name in record.observed_actions],
        )
    section(
        "🔀 <b>Variantes:</b>",
        [f"🧬 <code>{escape(variant)}</code>" for variant in record.variants],
    )
    records = _bestiary_in_region(view, region_id)
    page = records.index(record) // BESTIARY_PER_PAGE if record in records else 0
    parent = f"kb:br:{region_id}:{page}" if page else f"kb:br:{region_id}"
    return Screen(
        "\n\n".join(parts),
        f"creature:{record.creature_id}",
        _keyboard(back_home(parent)),
        parse_mode="HTML",
    )


def _short_label(label: str) -> str:
    """Rótulo da Região sem o nível: ``🪢 Vales dos Enforcados · Nv. 11–20`` → sem `` · Nv.``."""
    head, separator, tail = label.partition(" · ")
    return head if separator and tail.startswith("Nv.") else label


def _plain_label(label: str) -> str:
    """Sem o emoji do começo: ``🌘 Terras do Ocaso`` → ``Terras do Ocaso``."""
    head, _, rest = label.partition(" ")
    return rest if rest and not head[:1].isalnum() else label


def _bold_label(label: str) -> str:
    """``🌘 Terras do Ocaso`` → ``🌘 <b>Terras do Ocaso</b>``."""
    from html import escape

    plain = _plain_label(label)
    if plain == label:
        return f"<b>{escape(label)}</b>"
    return f"{escape(label[: len(label) - len(plain)])}<b>{escape(plain)}</b>"


# MD Feitos: raiz → categoria → lista numerada → detalhe.
ACHIEVEMENTS_TITLE = "🏆 Feitos"
ACHIEVEMENTS_TEXT = (
    "Algumas coisas a estrada não deixa esquecer. Aqui ficam registrados os passos que "
    "mudaram a sua jornada: os lugares que você alcançou, o que derrotou e o que descobriu "
    "quando ninguém olhava."
)
ACHIEVEMENTS_EMPTY = "Nenhum Feito conhecido nesta categoria."
ACHIEVEMENTS_PER_PAGE = 5
ACHIEVEMENT_INDEX = {entry.achievement_id: index for index, entry in enumerate(ACHIEVEMENTS)}
REWARD_TYPE_EMOJI = {"Título": "🎖️", "Aparência": "👘", "Moldura": "🖼️"}


def _achievement_screen(*parts: str | None, rows) -> Screen:
    return Screen(
        "\n\n".join(part for part in parts if part),
        "achievements",
        _keyboard(rows),
        parse_mode="HTML",
    )


def _category_parts(category: str) -> tuple[str, str]:
    """(emoji, nome) da categoria: ``🧭 Exploração`` → ``("🧭", "Exploração")``."""
    emoji, name = dict(ACHIEVEMENT_CATEGORIES)[category].split(" ", 1)
    return emoji, name


def _achievement_emoji(entry: AchievementView) -> str:
    return _category_parts(entry.category)[0]


def render_achievement_root(view: KnowledgeView) -> Screen:
    from html import escape

    buttons = [
        _button(label, f"kb:ac:{ACHIEVEMENT_CATEGORY_KEYS[category]}")
        for category, label in ACHIEVEMENT_CATEGORIES
    ]
    rows = [buttons[index : index + 2] for index in range(0, len(buttons), 2)]
    if waiting := _claimable(view):
        rows.append([_button(f"✅ Concluir Feitos ({len(waiting)})", "kb:cm:0")])
    # Feitos fica no Personagem (Contrato Mestre de Telas UI v1.0.0 §6).
    rows.extend(back_home("character:root"))
    return _achievement_screen(
        f"<b>{escape(ACHIEVEMENTS_TITLE)}</b>", f"<i>{escape(ACHIEVEMENTS_TEXT)}</i>", rows=rows
    )


def _claimable(view: KnowledgeView) -> list[AchievementView]:
    """Feitos à espera de conclusão, na ordem do catálogo (a da progressão)."""
    return [entry for entry in view.achievements if entry.claimable]


def _achievement_status(entry: AchievementView) -> tuple[str, str]:
    if entry.claimable:
        return "🔔", "Resgatável"
    return ("✅", "Concluído") if entry.completed else ("⏳", "Pendente")


def _category_entries(view: KnowledgeView, category: str) -> list[AchievementView]:
    """Resgatáveis primeiro, depois concluídos e por fim pendentes (ordem do catálogo)."""
    return sorted(
        (entry for entry in view.achievements if entry.category == category),
        key=lambda entry: (not entry.claimable, not entry.completed),
    )


def _achievement_button(entry: AchievementView) -> InlineKeyboardButton:
    return _button(
        f"{_achievement_emoji(entry)} {entry.name}",
        f"kb:ae:{_base36(ACHIEVEMENT_INDEX[entry.achievement_id])}",
    )


ACHIEVEMENT_CLAIMS_TEXT = (
    "Feitos que a estrada já reconheceu. Abra um por vez para concluir e receber o que é seu."
)
ACHIEVEMENT_CLAIMED_TEXT = (
    "A estrada reconheceu o que você fez. O que era seu agora está em suas mãos."
)
ACHIEVEMENT_CLAIMS_EMPTY = "Nenhum Feito à espera de conclusão."


def render_achievement_claims(view: KnowledgeView, page: int = 0) -> Screen:
    """Mesmo molde de Meus Contratos: lista paginada, um botão por Feito."""
    from html import escape

    waiting = _claimable(view)
    pages = max(1, -(-len(waiting) // ACHIEVEMENTS_PER_PAGE))
    page = min(max(page, 0), pages - 1)
    shown = waiting[page * ACHIEVEMENTS_PER_PAGE : (page + 1) * ACHIEVEMENTS_PER_PAGE]
    turn = []
    if page > 0:
        turn.append(_button("⬅️ Anterior", f"kb:cm:{page - 1}"))
    if page < pages - 1:
        turn.append(_button("➡️ Próxima", f"kb:cm:{page + 1}"))
    listing = "\n\n".join(
        f"{_achievement_emoji(entry)} <b>{escape(entry.name)}</b>\n🔔 <code>Resgatável</code>"
        for entry in shown
    )
    return _achievement_screen(
        "<b>✅ Concluir Feitos</b>",
        f"<code>{page + 1}/{pages}</code>" if pages > 1 else None,
        f"<i>{ACHIEVEMENT_CLAIMS_TEXT if waiting else ACHIEVEMENT_CLAIMS_EMPTY}</i>",
        listing,
        rows=[
            *([_achievement_button(entry)] for entry in shown),
            *([turn] if turn else []),
            *back_home("kb:a"),
        ],
    )


def render_achievement_category(view: KnowledgeView, category: str, page: int = 0) -> Screen:
    from html import escape

    if category not in dict(ACHIEVEMENT_CATEGORIES):
        return render_achievement_root(view)
    emoji, name = _category_parts(category)
    entries = _category_entries(view, category)
    pages = max(1, -(-len(entries) // ACHIEVEMENTS_PER_PAGE))
    page = min(max(page, 0), pages - 1)
    start = page * ACHIEVEMENTS_PER_PAGE
    shown = entries[start : start + ACHIEVEMENTS_PER_PAGE]
    listing = []
    buttons = []
    for entry in shown:
        mark, state = _achievement_status(entry)
        listing.append(
            f"{_achievement_emoji(entry)} <b>{escape(entry.name)}</b>\n{mark} <code>{state}</code>"
        )
        buttons.append([_achievement_button(entry)])
    key = ACHIEVEMENT_CATEGORY_KEYS[category]
    rows = list(buttons)
    if pages > 1:
        navigation = []
        if page > 0:
            navigation.append(_button("◀️ Anterior", f"kb:ac:{key}:{page - 1}"))
        if page < pages - 1:
            navigation.append(_button("▶️ Próxima", f"kb:ac:{key}:{page + 1}"))
        rows.append(navigation)
    rows.extend(back_home("kb:a"))
    description = ACHIEVEMENT_CATEGORY_DESCRIPTIONS.get(category)
    return _achievement_screen(
        f"<b>{emoji} Feitos de {escape(name)}</b>",
        f"<i>{escape(description)}</i>" if description else None,
        f"📄 <b>Página</b> · <code>{page + 1}/{pages}</code>",
        "\n\n".join(listing) if listing else f"<i>{escape(ACHIEVEMENTS_EMPTY)}</i>",
        rows=rows,
    )


def render_achievement_detail(view: KnowledgeView, achievement_id: str) -> Screen:
    """Detalhe do Feito: título com o emoji da categoria, narrativa, Origem e Recompensa."""
    from html import escape

    entry = next(
        (item for item in view.achievements if item.achievement_id == achievement_id), None
    )
    if entry is None:
        return render_achievement_root(view)
    metadata = []
    done = entry.completed and not entry.claimable
    if entry.origin and not done:
        metadata.append(f"🌐 <b>Origem</b> · <code>{escape(entry.origin)}</code>")
    mark, status = _achievement_status(entry)
    metadata.append(f"{mark} <b>Status</b> · <code>{status}</code>")
    reward_lines = []
    if (amounts := ACHIEVEMENT_REWARDS.get(achievement_id)) is not None:
        reward_lines.append(f"✨ <code>{number(amounts.xp)} XP</code>")
        for material_id, quantity in reward_materials(achievement_id):
            name = display_name(MATERIAL_NAMES.get(material_id, material_id))
            reward_lines.append(f"{material_emoji(name)} <code>{quantity} {escape(name)}</code>")
    if entry.reward:
        kind, _, reward_name = entry.reward.partition(" · ")
        reward_emoji = REWARD_TYPE_EMOJI.get(kind)
        if reward_emoji and reward_name:
            reward_lines.append(f"{reward_emoji} <code>{escape(reward_name)}</code>")
    reward = rewards(reward_lines)
    category_entries = _category_entries(view, entry.category)
    page = category_entries.index(entry) // ACHIEVEMENTS_PER_PAGE
    back = f"kb:ac:{ACHIEVEMENT_CATEGORY_KEYS[entry.category]}"
    # Texto corrido: o catálogo quebra por frase, e a tela picotava o parágrafo.
    description = " ".join(
        ACHIEVEMENT_DESCRIPTIONS.get(achievement_id, entry.description).split()
    )
    claim = f"kb:cl:{_base36(ACHIEVEMENT_INDEX[achievement_id])}"
    rows = back_home(f"{back}:{page}" if page else back)
    if entry.claimable:
        rows = [[_button("✅ Concluir", claim)], *rows]
    return _achievement_screen(
        f"<b>{_achievement_emoji(entry)} {escape(entry.name)}</b>",
        f"<i>{escape(ACHIEVEMENT_CLAIMED_TEXT if done else description)}</i>",
        "\n".join(metadata),
        reward,
        rows=rows,
    )


def _known_codex_categories(view: KnowledgeView) -> set[str]:
    return {entry.category for entry in view.codex_entries}


def _locations_in_region(view: KnowledgeView, region_id: str) -> list[CodexEntryView]:
    return sorted(
        (
            entry
            for entry in view.codex_entries
            if entry.location_id is not None
            and _codex_region_id(entry.location_id) == region_id
        ),
        key=lambda entry: (entry.order, entry.title.casefold()),
    )


def _bestiary_in_region(view: KnowledgeView, region_id: str) -> list[BestiaryRecordView]:
    return [
        record
        for record in view.bestiary
        if CREATURE_PRESENTATION.get(record.creature_id)
        and CREATURE_PRESENTATION[record.creature_id].region_id == region_id
    ]


def _known_bestiary_regions(view: KnowledgeView) -> list[tuple[str, str, int]]:
    counts: dict[str, int] = {}
    for record in view.bestiary:
        presentation = CREATURE_PRESENTATION.get(record.creature_id)
        if presentation:
            counts[presentation.region_id] = counts.get(presentation.region_id, 0) + 1
    # Short names ("🌘 Terras do Ocaso"), in Region order, the Crônica last.
    labels = {region_id: _short_label(label) for region_id, label in _region_labels().items()}
    labels[CR01_BESTIARY_GROUP] = CR01_BESTIARY_LABEL
    labels[VEU_BESTIARY_GROUP] = VEU_BESTIARY_LABEL
    return [
        (region_id, label, counts[region_id])
        for region_id, label in labels.items()
        if counts.get(region_id)
    ]


def _bestiary_labels() -> dict[str, str]:
    return _region_labels() | {
        CR01_BESTIARY_GROUP: CR01_BESTIARY_LABEL,
        VEU_BESTIARY_GROUP: VEU_BESTIARY_LABEL,
    }


def _region_labels() -> dict[str, str]:
    """The six Regions, in progression order."""
    return {
        TDO_REGION_ID: TDO_REGION_LABEL,
        VDE_REGION_ID: VDE_REGION_LABEL,
        NARETH_REGION_ID: NARETH_REGION_LABEL,
        VARZEAS_REGION_ID: VARZEAS_REGION_LABEL,
        ALTOS_REGION_ID: ALTOS_REGION_LABEL,
        CONFINS_REGION_ID: CONFINS_REGION_LABEL,
    }


def _known_codex_regions(view: KnowledgeView) -> list[tuple[str, str]]:
    region_ids = {
        _codex_region_id(entry.location_id)
        for entry in view.codex_entries
        if entry.location_id is not None
    }
    labels = _region_labels()
    return [
        (region_id, labels[region_id])
        for region_id in labels
        if region_id in region_ids and _locations_in_region(view, region_id)
    ]


def _codex_region_id(location_id: str) -> str:
    if location_id.startswith("location.altos."):
        return ALTOS_REGION_ID
    if location_id.startswith("location.confins."):
        return CONFINS_REGION_ID
    return location_id.split(".", 1)[0]


def _base36(value: int) -> str:
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    if value == 0:
        return "0"
    result = ""
    while value:
        value, remainder = divmod(value, 36)
        result = digits[remainder] + result
    return result
