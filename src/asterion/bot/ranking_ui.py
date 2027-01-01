"""Classificação (auditoria visual, Fase C3 §24, seção O e 2ª revisão §7).

Listas com dados: Nível, Classe, Raça, Elo (Classificação da Vigília), Abates (Desbravar)
e Guildas (Ranking de Batalhas). Flagelos mostra o último derrotado.
"""

from __future__ import annotations

from html import escape
from types import SimpleNamespace

from asterion.application.pvp import RankingView
from asterion.application.ranking import (
    FlageloBoardView,
    GuildBoardView,
    LevelBoardView,
)
from asterion.bot.creation_ui import RACE_CONTENT, Screen
from asterion.bot.guilds_ui import pack
from asterion.bot.ui_format import (
    back_home,
    blocks,
    button,
    field,
    home,
    keyboard,
    legacy_line,
    mono,
    narrative,
    number,
    options,
    page_nav,
    pairs,
    pairs_last_alone,
)
from asterion.bot.world_ui import CLASS_EMOJI, CLASS_LABEL, RACE_LABEL
from asterion.domain.arena import PLACEMENT_MATCHES
from asterion.domain.creation import CLASSES, RACES
from asterion.domain.flagelos import RANKING_CATEGORIES
from asterion.domain.guild_honor import level_for
from asterion.domain.professions import PROFESSION_BY_ID, PROFESSIONS

IMAGE = "menu.classificacao"
ROOT_TITLE = "🏆 Classificação"
ROOT_TEXT = (
    "Asterion lembra de quem deixa marca. Aqui ficam os nomes que mais se destacaram: os "
    "que foram mais longe, os que mais venceram e os que enfrentaram o que ninguém mais "
    "ousou encarar. Escolha uma lista e descubra onde o seu nome está."
)
_MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}
# Molde 25: listas sem dados ainda; cada uma mostra o texto do molde, em itálico.
EMPTY_CATEGORIES = {
    "m": ("🗝️", "Masmorras"),
    "f": ("🐉", "Flagelos"),
}
FLAGELOS_TITLE = "🐉 Classificação de Flagelos"
FLAGELOS_TEXT = (
    "Os que ficaram de pé diante do último Flagelo derrotado. Cada nome aqui ajudou a "
    "derrubá-lo, no golpe, na guarda ou no socorro."
)
EMPTY_CATEGORY_TEXT = (
    "Nenhum aventureiro ainda chegou até aqui. O ranking permanece vazio, aguardando os "
    "primeiros feitos que darão nome aos seus lugares."
)
# Emoji de "Raça" do menu de criação (🕯️ Raça) e de cada Raça, vindos do mesmo catálogo.
RACE_EMOJI = "🕯️"


def _race_emoji(key: str) -> str:
    return RACE_CONTENT[key]["emoji"]
LEVEL_TITLE = "📈 Classificação de Nível"
LEVEL_TEXT = (
    "Os aventureiros que mais longe chegaram na estrada. Cada nível aqui custou noites mal "
    "dormidas, feridas mal fechadas e muita cinza no caminho. Os nomes do topo são os que o "
    "Refúgio mais ouve contar."
)
ELO_TITLE = "🔥 Classificação de Elo"
ELO_TEXT = (
    "Os nomes mais temidos da Arena da Vigília. Aqui não conta quanto tempo você passou na "
    "estrada, só quantas vezes saiu de pé diante de outro aventureiro."
)
# Classe/Raça → (título no plural, descrição), 2ª revisão §7.2.
CLASS_BOARDS = {
    "sentinela": (
        "Classificação dos Sentinelas",
        "Os Sentinelas que mais longe chegaram na estrada. Ficaram de pé quando tudo à volta "
        "caiu, e cada nível foi pago com o escudo erguido.",
    ),
    "errante": (
        "Classificação dos Errantes",
        "Os Errantes que mais longe chegaram na estrada. Ninguém sabe ao certo de onde "
        "vieram, mas todos sabem até onde chegaram.",
    ),
    "vigia": (
        "Classificação dos Vigias",
        "Os Vigias que mais longe chegaram na estrada. Viram o perigo antes de todos e "
        "acertaram antes que ele chegasse perto.",
    ),
    "tecelao": (
        "Classificação dos Tecelões",
        "Os Tecelões que mais longe chegaram na estrada. Puxaram os fios certos nas horas "
        "certas e ainda estão de pé para contar.",
    ),
    "oraculo": (
        "Classificação dos Oráculos",
        "Os Oráculos que mais longe chegaram na estrada. Leram os sinais antes dos outros e "
        "seguiram por onde poucos enxergavam caminho.",
    ),
    "luminar": (
        "Classificação dos Luminares",
        "Os Luminares que mais longe chegaram na estrada. Levaram a luz mais longe do que "
        "qualquer outro, mesmo quando a escuridão apertava.",
    ),
}
RACE_BOARDS = {
    "remanescente": (
        "Classificação dos Remanescentes",
        "Os Remanescentes que mais longe chegaram na estrada. O povo que sobreviveu a tudo "
        "continua provando que ainda não acabou.",
    ),
    "velado": (
        "Classificação dos Velados",
        "Os Velados que mais longe chegaram na estrada. Carregam o Véu no sangue e o levaram "
        "mais fundo que qualquer outro povo.",
    ),
    "cinereo": (
        "Classificação dos Cinéreos",
        "Os Cinéreos que mais longe chegaram na estrada. Nasceram das cinzas e não têm medo "
        "de voltar a elas.",
    ),
    "hemario": (
        "Classificação dos Hemários",
        "Os Hemários que mais longe chegaram na estrada. A fome que os move não diminuiu com "
        "os níveis: só ficou mais paciente.",
    ),
    "alvorano": (
        "Classificação dos Alvoranos",
        "Os Alvoranos que mais longe chegaram na estrada. Trazem consigo o primeiro clarão do "
        "dia, e ninguém ainda conseguiu apagá-lo.",
    ),
}
KILLS_TITLE = "⚔️ Classificação de Abates"
KILLS_TEXT = (
    "Os caçadores mais incansáveis de Asterion. Cada número aqui é uma criatura a menos "
    "rondando as estradas, e o Refúgio dorme um pouco mais tranquilo por causa deles."
)
DUNGEONS_TITLE = "🗝️ Classificação de Masmorras"
DUNGEONS_TEXT = (
    "Os que mais desceram ao escuro e voltaram com algo nas mãos. Toda Masmorra cobra um "
    "preço, e estes aventureiros pagaram mais vezes que ninguém."
)
GUILDS_TITLE = "🏰 Classificação das Guildas"
GUILDS_TEXT = (
    "As Guildas que mais se destacaram em Asterion. Uma bandeira só sobe até aqui quando "
    "muita gente decide carregá-la junto e vence batalhas lado a lado."
)
CRAFTS_TITLE = "⚒️ Classificação por Ofício"
CRAFTS_TEXT = (
    "As mãos que sustentam Asterion. Aqui ficam os que mais dominaram um ofício, entre a "
    "forja, o caldeirão e a bancada. Escolha um deles."
)
# Ofício → (título, descrição).
CRAFT_BOARDS = {
    "blacksmith": (
        "Classificação dos Ferreiros",
        "Os Ferreiros mais experientes de Asterion. Cada nível aqui saiu de muito ferro "
        "batido e muito material gasto na bigorna.",
    ),
    "artificer": (
        "Classificação dos Artífices",
        "Os Artífices mais experientes de Asterion. Cada nível aqui saiu de muitas runas "
        "gravadas à luz fraca e de mãos que não podiam tremer.",
    ),
    "alchemist": (
        "Classificação dos Alquimistas",
        "Os Alquimistas mais experientes de Asterion. Cada nível aqui custou ervas colhidas "
        "no perigo e frascos que não podiam falhar.",
    ),
    "leatherworker": (
        "Classificação dos Curteiros",
        "Os Curteiros mais experientes de Asterion. Cada nível aqui saiu de muito couro "
        "curtido e muitas costuras refeitas.",
    ),
    "jeweler": (
        "Classificação dos Joalheiros",
        "Os Joalheiros mais experientes de Asterion. Cada nível aqui saiu de pedras "
        "lapidadas com paciência e de peças que não admitiam erro.",
    ),
}
EMPTY_CRAFT = (
    "Nenhum aventureiro aprendeu este ofício ainda. O primeiro a aprendê-lo abrirá a lista."
)
# Lista vazia: aviso em itálico, sem emoji, dizendo como entrar nela.
EMPTY = (
    "Nenhum aventureiro foi classificado aqui ainda. O primeiro a seguir por este caminho "
    "abrirá a lista, e o nome dele ficará no topo até que alguém o alcance."
)
EMPTY_ELO = (
    "Nenhum aventureiro foi classificado ainda. Para entrar nesta lista, termine as "
    f"{PLACEMENT_MATCHES} partidas de Colocação na Arena da Vigília: é nelas que o seu Elo é "
    "definido. O primeiro a concluir abre a Classificação."
)
EMPTY_KILLS = (
    "Nenhuma criatura foi abatida ainda. Vença lutas no Desbravar, sozinho ou em Grupo, e "
    "cada criatura derrotada contará para o seu nome nesta lista."
)
EMPTY_GUILDS = (
    "Nenhuma Guilda foi fundada ainda. A primeira bandeira erguida em Asterion abrirá esta "
    "lista."
)


def _screen(text: str, rows) -> Screen:
    return Screen(text, IMAGE, keyboard(*rows), "HTML")


def render_ranking_root() -> Screen:
    """Tela inicial: só as listas que já têm dados no jogo (regra par/ímpar)."""
    buttons = [
        button("📈 Nível", "rk:lv"),
        button("🛡️ Classe", "rk:c"),
        button(f"{RACE_EMOJI} Raça", "rk:r"),
        button("🔥 Elo", "rk:e"),
        button("🗝️ Masmorras", "rk:m"),
        button("🐉 Flagelos", "rk:f"),
        button("⚔️ Abates", "rk:a"),
        button("🏰 Guildas", "rk:g"),
        button("⚒️ Ofícios", "rk:o"),
    ]
    # Molde 25: a tela da Classificação só tem 🏠 Menu Principal, sem Retornar.
    return _screen(
        blocks(f"<b>{escape(ROOT_TITLE)}</b>", narrative(ROOT_TEXT)),
        [*pairs_last_alone(buttons), home()],
    )


def render_class_picker() -> Screen:
    buttons = [
        button(f"{CLASS_EMOJI[key]} {CLASS_LABEL[key]}", f"rk:c:{key}") for key in CLASSES
    ]
    return _screen(
        blocks("🛡️ <b>Classificação por Classe</b>", narrative(ROOT_TEXT)),
        [*pairs(buttons), *back_home("rk:root")],
    )


def render_race_picker() -> Screen:
    buttons = [
        button(f"{_race_emoji(key)} {RACE_LABEL[key]}", f"rk:r:{key}") for key in RACES
    ]
    return _screen(
        blocks(f"<b>{RACE_EMOJI} Classificação por Raça</b>", narrative(ROOT_TEXT)),
        [*options(buttons), *back_home("rk:root")],
    )


def render_empty_category(key: str) -> Screen:
    emoji, label = EMPTY_CATEGORIES[key]
    return _screen(
        blocks(f"<b>{emoji} Classificação de {label}</b>", narrative(EMPTY_CATEGORY_TEXT)),
        [*back_home("rk:root")],
    )


def _page_line(page: int, pages: int) -> str | None:
    return field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None


def _name_line(
    position: int, emoji: str, name: str, tag: str | None, own: bool = False
) -> str:
    shown = f"[{tag}] {name}" if tag else name
    medal = _MEDALS.get(position, "")
    return f"{'👉 ' if own else ''}#{position} {medal}{emoji} <b>{escape(shown)}</b>"


def _character_lines(row, *, xp: int | None = None, own: bool | None = None) -> list[str]:
    """#N, Classe e nome; abaixo o Nível, na mesma linha do Legado quando houver."""
    emoji = CLASS_EMOJI.get(row.character_class, "👤")
    own = getattr(row, "is_self", False) if own is None else own
    lines = [_name_line(row.position, emoji, row.name, row.guild_tag, own)]
    if row.level:
        total = f" ({number(xp)} XP)" if xp is not None else ""
        rank = (
            legacy_line(row.legacy_level, row.level)
            if row.legacy_level
            else f"✨ {mono(f'Nv. {row.level}')}"
        )
        lines.append(f"{rank}{total}")
    return lines


def render_level_board(
    view: LevelBoardView, *, character_class: str | None = None, race: str | None = None
) -> Screen:
    """Nível geral, de uma Classe ou de uma Raça: um bloco por aventureiro."""
    from asterion.bot.pvp_ui import player_buttons

    if character_class is not None:
        title, text = CLASS_BOARDS[character_class]
        heading = f"{CLASS_EMOJI[character_class]} {title}"
        callback, parent = f"rk:c:{character_class}", "rk:c"
        origin = f"c{list(CLASSES).index(character_class)}"
    elif race is not None:
        title, text = RACE_BOARDS[race]
        heading = f"{_race_emoji(race)} {title}"
        callback, parent = f"rk:r:{race}", "rk:r"
        origin = f"r{list(RACES).index(race)}"
    else:
        heading, text, callback, parent = LEVEL_TITLE, LEVEL_TEXT, "rk:lv", "rk:root"
        origin = "l"
    listing = []
    for row in view.rows:
        listing.append("\n".join(_character_lines(row, xp=row.total_xp)))
    page_info = _page_line(view.page, view.pages)
    nav = page_nav(view.page, view.pages, lambda page: f"{callback}:{page}")
    return _screen(
        blocks(
            f"<b>{escape(heading)}</b>",
            narrative(text),
            page_info,
            "\n\n".join(listing) if listing else narrative(EMPTY),
        ),
        [*player_buttons(view.rows, origin), nav, *back_home(parent)],
    )


def render_kills_board(view: LevelBoardView) -> Screen:
    """Abates no Desbravar (molde O.6)."""
    from asterion.bot.pvp_ui import player_buttons

    listing = [
        "\n".join(
            (
                *_character_lines(row),
                f"🐾 {mono(_plural(row.kills, 'Abate', 'Abates'))}",
            )
        )
        for row in view.rows
    ]
    return _screen(
        blocks(
            f"<b>{escape(KILLS_TITLE)}</b>",
            narrative(KILLS_TEXT),
            _page_line(view.page, view.pages),
            "\n\n".join(listing) if listing else narrative(EMPTY_KILLS),
        ),
        [
            *player_buttons(view.rows, "a"),
            page_nav(view.page, view.pages, lambda page: f"rk:a:{page}"),
            *back_home("rk:root"),
        ],
    )


def _plural(value: int, one: str, many: str) -> str:
    return f"{number(value)} {one if value == 1 else many}"


def render_craft_picker() -> Screen:
    buttons = [
        button(f"{entry.emoji} {entry.name}", f"rk:o:{entry.profession_id}")
        for entry in PROFESSIONS
    ]
    return _screen(
        blocks(f"<b>{escape(CRAFTS_TITLE)}</b>", narrative(CRAFTS_TEXT)),
        [*options(buttons), *back_home("rk:root")],
    )


def render_craft_board(view: LevelBoardView, profession_id: str) -> Screen:
    """Um Ofício por lista: do maior nível de Ofício ao menor."""
    from asterion.bot.pvp_ui import player_buttons

    entry = PROFESSION_BY_ID[profession_id]
    title, text = CRAFT_BOARDS[profession_id]
    listing = [
        "\n".join(
            (
                *_character_lines(row),
                f"{entry.emoji} {mono(f'{entry.name} Nv. {row.craft_level}')}",
            )
        )
        for row in view.rows
    ]
    origin = f"o{[item.profession_id for item in PROFESSIONS].index(profession_id)}"
    return _screen(
        blocks(
            f"<b>{entry.emoji} {escape(title)}</b>",
            narrative(text),
            _page_line(view.page, view.pages),
            "\n\n".join(listing) if listing else narrative(EMPTY_CRAFT),
        ),
        [
            *player_buttons(view.rows, origin),
            page_nav(view.page, view.pages, lambda page: f"rk:o:{profession_id}:{page}"),
            *back_home("rk:o"),
        ],
    )


def render_dungeon_board(view: LevelBoardView) -> Screen:
    """Masmorras concluídas, somando todas as Regiões."""
    from asterion.bot.pvp_ui import player_buttons

    if not view.rows:
        return render_empty_category("m")
    listing = [
        "\n".join(
            (
                *_character_lines(row),
                f"🗝️ {mono(_plural(row.dungeons, 'Masmorra', 'Masmorras'))}",
            )
        )
        for row in view.rows
    ]
    return _screen(
        blocks(
            f"<b>{escape(DUNGEONS_TITLE)}</b>",
            narrative(DUNGEONS_TEXT),
            _page_line(view.page, view.pages),
            "\n\n".join(listing),
        ),
        [
            *player_buttons(view.rows, "m"),
            page_nav(view.page, view.pages, lambda page: f"rk:m:{page}"),
            *back_home("rk:root"),
        ],
    )


def render_guild_board(view: GuildBoardView) -> Screen:
    """Guildas: #N abre a página da Guilda; ao lado, 📨 pede entrada, 🗑️ cancela, 🚪 sai."""
    listing, buttons = [], []
    for row in view.rows:
        listing.append(
            f"{_name_line(row.position, row.symbol, row.name, row.tag, row.is_own)}\n"
            f"🎖️ <b>Nível {level_for(row.honor)}</b> · {mono(f'{number(row.honor)} Honra')}\n"
            f"👥 {mono(_plural(row.member_count, 'Membro', 'Membros'))}"
        )
        key = pack(row.guild_id)
        label = f"#{row.position} {_MEDALS.get(row.position, '')}{row.symbol}"
        line = [button(label, f"guild:page:{key}:r")]
        if row.is_own:
            line.append(button("🚪", f"guild:leave:{key}"))
        elif row.pending_application is not None:
            line.append(button("🗑️", f"guild:cancelapp:{pack(row.pending_application)}"))
        else:
            # Sempre aparece: se não der para entrar, o toque explica o motivo.
            line.append(button("📨", f"guild:apply:{key}"))
        buttons.append(line)
    return _screen(
        blocks(
            f"<b>{escape(GUILDS_TITLE)}</b>",
            narrative(GUILDS_TEXT),
            _page_line(view.page, view.pages),
            "\n\n".join(listing) if listing else narrative(EMPTY_GUILDS),
        ),
        [
            *buttons,
            page_nav(view.page, view.pages, lambda page: f"rk:g:{page}"),
            *back_home("rk:root"),
        ],
    )


def _flagelo_players(view: FlageloBoardView) -> list[SimpleNamespace]:
    """Um botão por jogador, na ordem em que os nomes aparecem no texto."""
    order = {category: index for index, category in enumerate(RANKING_CATEGORIES)}
    first = {}
    for line in sorted(view.rankings, key=lambda line: (order[line.category], line.position)):
        if line.character_id:
            first.setdefault(line.character_id, line)
    return [
        SimpleNamespace(
            position=line.position,
            character_class=line.character_class,
            character_id=line.character_id,
            is_self=line.character_id == view.viewer_id,
            is_friend=line.character_id in view.friends,
        )
        for line in first.values()
    ]


def render_flagelo_board(view: FlageloBoardView) -> Screen:
    """Um Flagelo derrotado por página, com as três categorias."""
    from asterion.bot.flagelo_ui import _ranking_blocks
    from asterion.bot.pvp_ui import player_buttons

    if not view.rankings:
        return render_empty_category("f")
    return _screen(
        blocks(
            f"<b>{escape(FLAGELOS_TITLE)}</b>",
            narrative(FLAGELOS_TEXT),
            _page_line(view.page, view.pages),
            f"{view.flagelo_emoji} <b>{escape(view.flagelo_name)}</b>",
            *_ranking_blocks(view.rankings, view.viewer_id),
        ),
        [
            *player_buttons(_flagelo_players(view), "f2"),
            page_nav(view.page, view.pages, lambda page: f"rk:f:{page}"),
            *back_home("rk:root"),
        ],
    )


def render_elo_board(view: RankingView) -> Screen:
    """Elo: os dados da Classificação da Vigília, no molde das outras listas."""
    from asterion.bot.pvp_ui import elo_emoji, player_buttons

    listing = [
        "\n".join(
            (
                *_character_lines(row, own=bool(view.own) and row.position == view.own.position),
                f"{elo_emoji(row.elo) or '🔥'} {mono(row.elo)}",
                f"⭐ {mono(f'{number(row.renome)} Renome')}",
            )
        )
        for row in view.highlights
    ]
    nav = page_nav(view.page, view.pages, lambda page: f"rk:e:{page}")
    return _screen(
        blocks(
            f"<b>{escape(ELO_TITLE)}</b>",
            narrative(ELO_TEXT),
            _page_line(view.page, view.pages),
            "\n\n".join(listing) if listing else narrative(EMPTY_ELO),
        ),
        [*player_buttons(view.highlights, "e"), nav, *back_home("rk:root")],
    )
