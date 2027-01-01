from datetime import UTC, datetime
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.world import WorldView
from asterion.bot.asset_catalog import location_key
from asterion.bot.creation_ui import Screen
from asterion.bot.legacy_ui import render_legacy  # noqa: F401  (reexport; tela do Legado)
from asterion.bot.proximo_evento_ui import botao_proximo_evento
from asterion.bot.refuge_hud import RefugeHud
from asterion.domain.paths import PATH_DEFINITIONS
from asterion.domain.region_hubs import REGION_HUBS, hub_of_region
from asterion.domain.tdo_hub import REFUGE_LABEL

LORE = (
    "Sob céus cobertos de fuligem, as estradas de Asterion seguem marcadas por ruínas, "
    "brasas antigas e promessas que nunca repousam por completo. Mesmo nos caminhos "
    "mais silenciosos, cada passo ainda parece ecoar a memória de algo que o mundo "
    "não conseguiu esquecer."
)


def bar(current, maximum, fill: str) -> str:
    # Bloco UI 1 §1: barras com 10 segmentos.
    segments = 10
    n = min(segments, max(0, int(current * segments / maximum))) if maximum else 0
    if current > 0 and maximum:
        n = max(1, n)
    return fill * n + "⬜" * (segments - n)


def number(value: int) -> str:
    return f"{value:,}".replace(",", ".")


CLASS_LABELS = {
    "sentinela": "Sentinela",
    "errante": "Errante",
    "vigia": "Vigia",
    "tecelao": "Tecelão",
    "oraculo": "Oráculo",
    "luminar": "Luminar",
}
PATH_LABELS = {path_id: definition.name for path_id, definition in PATH_DEFINITIONS.items()}
LEGACY_LABELS = {
    0: "Legado",
    1: "Legado I",
    2: "Legado II",
    3: "Legado III",
    4: "Legado IV",
    5: "Legado V",
}


def render_campaign(location: str | None = None) -> Screen:
    text = "📖 Campanha\n\nSiga a história: abra o Mapa."
    keyboard = [
        [
            InlineKeyboardButton(text="Mapa", callback_data="world:map"),
        ],
        [InlineKeyboardButton(text="← Menu", callback_data="menu:back")],
    ]
    return Screen(text, "menu.aventura", InlineKeyboardMarkup(inline_keyboard=keyboard))


ADVENTURE_ENTRY = "adv:hub"


ADVENTURE_TEXT = (
    "Além dos muros do Refúgio, a cinza cobre tudo por igual: estrada, ruína e osso. Há "
    "trilhas que só aparecem para quem insiste em caminhar, portas que esperam debaixo da "
    "terra e coisas que espreitam entre uma coisa e outra.\n\n"
    "Cada passo para fora é uma escolha, e as Terras do Ocaso não esquecem quem as "
    "atravessa. O vento traz o cheiro de ferro velho e de fumaça fria, e ninguém sabe "
    "dizer o que ainda caminha lá fora. Quem parte leva só o que carrega, e o que "
    "deixa para trás pode não estar ali na volta."
)


def region_image_key(region_key: str | None) -> str:
    """Asset do mapa da Região atual (decisão do autor 2026-11-29 §3, §4 e §6).

    Mesmo asset do 🗺️ Mapa: ``region.<chave>``; nada de imagem fixa para todos.
    """
    from asterion.bot.map_ui import map_image_key

    return map_image_key(region_key)


def render_first_steps(done: frozenset[str]) -> Screen:
    """🧭 Primeiros Passos: o que fazer primeiro, com o prêmio de cada passo."""
    from asterion.application.first_steps import FIRST_STEPS
    from asterion.bot.ui_format import blocks, button, home, keyboard, narrative

    steps = "\n\n".join(
        f"{'✅' if step.key in done else '⬜'} <b>{step.title}</b>\n{step.hint}"
        for step in FIRST_STEPS
    )
    return Screen(
        blocks(
            "🧭 <b>Primeiros Passos</b>",
            narrative("Quatro coisas que separam quem volta de quem fica na estrada."),
            steps,
            "🎁 Cada passo rende <b>1 Poção de Cura</b>, uma vez.",
        ),
        "menu",
        keyboard(
            [button("📖 Como Sobreviver", "help:survive")],
            [button("↩️ Retornar", "adv:hub")],
            home(),
        ),
        "HTML",
    )


def render_adventure(
    region_key: str | None = None, lair: str | None = None, steps_done: int | None = None
) -> Screen:
    """Submenu ⛰️ Aventura: Desbravar, Masmorras e o refúgio da Região.

    Decisão do autor 2026-11-29 (Entrega 2c): Desbravar sorteia o Local e gera o evento;
    ``lair`` é o botão fixo do covil da história, quando ele já foi achado. Braseiro fica no
    refúgio e o Diário de Missões no registrador (decisão do autor 2026-12-25).
    Masmorras abre as descobertas; Refúgio abre os NPCs. Abrir o submenu não move o
    personagem. A imagem é o mapa da Região atual (decisão do autor 2026-11-29 §3)."""
    from asterion.bot.region_npcs import REFUGES
    from asterion.bot.ui_format import blocks, button, home, keyboard, narrative
    from asterion.domain.story import act_of_region

    # Decisão do autor 2026-12-24: os Contratos ficam com o registrador de cada refúgio.
    hub = REGION_HUBS.get(region_key or "tdo", REGION_HUBS["tdo"])
    text = REFUGES[hub.key].adventure_text if hub.key in REFUGES else ADVENTURE_TEXT
    # ``story:lair`` sem número é o covil do Ato 1.
    act = act_of_region(hub.key)
    lair_data = "story:lair" if act in (None, 1) else f"story:lair:{act}"
    return Screen(
        blocks("⛰️ <b>Aventura</b>", narrative(text)),
        region_image_key(region_key),
        keyboard(
            [button("⚔️ Desbravar", DESBRAVAR_ENTRY)],
            *([[button(lair, lair_data)]] if lair else []),
            *(
                [[button(f"🧭 Primeiros Passos ({steps_done}/4)", "steps:root")]]
                if steps_done is not None and steps_done < 4
                else []
            ),
            [button("🗝️ Masmorras", "dungeon:known")],
            [button(f"{hub.emoji} {hub.hub}", "refuge:local")],
            # Molde 28: Menu Principal → Aventura → Menu Principal (sem Retornar).
            home(),
        ),
        "HTML",
    )


RACE_LABEL = {
    "remanescente": "Remanescente", "velado": "Velado", "cinereo": "Cinéreo",
    "hemario": "Hemário", "alvorano": "Alvorano",
}
CLASS_LABEL = {
    "sentinela": "Sentinela", "errante": "Errante", "vigia": "Vigia",
    "tecelao": "Tecelão", "oraculo": "Oráculo", "luminar": "Luminar",
}


def render_world(view: WorldView) -> Screen:
    if view.kind == "brazier":
        from asterion.bot.prologue_ui import render_brazier

        return render_brazier(
            view.name,
            view.hp,
            view.max_hp,
            character_class=view.character_class,
            guild_tag=view.guild_tag,
        )
    hub = hub_of_region(view.region) or REGION_HUBS["tdo"]
    class_label = CLASS_LABELS.get(view.character_class, view.character_class)
    path_label = PATH_LABELS.get(view.selected_path or "", "Caminho")
    legacy_label = LEGACY_LABELS.get(view.legacy_level, "Legado")
    title_label = view.selected_title or "Título"
    rank_label = (
        f"{legacy_label} · Nv. {view.level}"
        if view.legacy_level > 0
        else f"Nv. {view.level} · {legacy_label}"
    )
    identity = (
        f"👤 {escape(f'[{view.guild_tag}] {view.name}' if view.guild_tag else view.name)} · "
        f"{class_label} · {path_label}\n"
        f"🏛️ {rank_label}\n"
        f"🔰 {title_label}"
    )
    stats = "\n".join(
        (
            f"❤️ HP · {view.hp}/{view.max_hp}\n{bar(view.hp, view.max_hp, '🟩')}",
            f"⚡ Vigor · {view.vigor}/{view.max_vigor}\n"
            f"{bar(view.vigor, view.max_vigor, '🟨')}",
            f"✨ XP · {number(view.xp)}/{number(view.xp_required)}\n"
            f"{bar(view.xp, view.xp_required, '🟦')}",
        )
    )
    text = "\n\n".join(
        (
            f"{hub.emoji} {hub.hub}",
            identity,
            stats,
            "━━━━━━━━━━━━━━━━━━",
        )
    )
    action_labels = [
        ("🧭 Desbravar", "road:explore:start"),
        ("🗝️ Masmorra", "dungeon:known"),
        ("🗺️ Mapa", "world:map"),
        ("👤 Personagem", "character:root"),
        ("🏰 Guilda", "guild:root"),
        ("🏟️ Arena", "pvp:hub"),
        ("🏪 Mercado", "mkt:root"),
        ("🤝 Social", "links:root"),
        ("🏆 Classificação", "rk:root"),
        ("📖 Códice", "knowledge:codex"),
        ("🎁 Benefícios", "bn:root"),
        ("🌐 Comunidade", "community:open"),
        ("📅 Calendário", "wev:cal"),
        ("⚙️ Configurações", "settings:root"),
    ]
    rows = [[InlineKeyboardButton(text="🎁 Resgatar Recompensa Diária", callback_data="bn:gift")]]
    rows.extend(
        [InlineKeyboardButton(text=a, callback_data=b) for a, b in action_labels[i : i + 2]]
        for i in range(0, len(action_labels), 2)
    )
    return Screen(text, "menu", InlineKeyboardMarkup(inline_keyboard=rows))


CLASS_EMOJI = {
    "sentinela": "🛡️",
    "errante": "🗡️",
    "vigia": "🏹",
    "tecelao": "🪄",
    "oraculo": "🔮",
    "luminar": "☀️",
}
REFUGE_IMAGE_KEY = location_key(REFUGE_LABEL)
DAILY_GIFT_BUTTON = "🎁 Resgatar Dádiva Diária"
DESBRAVAR_ENTRY = "tdo:explore"
# Menu Principal (decisão do autor 2026-11-26 §3): Dádiva Diária em largura total, depois
# duas colunas. ⛰️ Aventura substitui ⚔️ Desbravar e reúne Refúgio, Desbravar, Caçadas e
# Masmorras. A Forja fica dentro do Mercado.
REFUGE_MENU = (
    (("⛰️ Aventura", ADVENTURE_ENTRY), ("🗺️ Mapa", "world:map")),
    (("👤 Personagem", "character:root"), ("🏪 Mercado", "mkt:root")),
    (("🏟️ Arena", "pvp:hub"), ("🏰 Guilda", "guild:root")),
    (("🤝 Social", "links:root"), ("📅 Calendário", "wev:cal")),
    (("🌌 Eventos", "wev:hub"), ("📖 Códice", "knowledge:codex")),
    (("🏆 Classificação", "rk:root"), ("🎁 Benefícios", "bn:root")),
    (("🌐 Comunidade", "community:open"), ("⚙️ Configurações", "settings:root")),
)

# Decisão do autor 2026-11-29 (Entrega 2c): ⚔️ Desbravar é um clique só e sorteia um
# destes Locais já descobertos; o menu com um botão por Local saiu.
DESBRAVAR_LOCATIONS = (
    "Estrada das Cinzas",
    "Charneca da Fuligem",
    "Bosque Calcinado",
    "Ruínas do Vigia",
    "Câmara do Poente",
)


def roman(value: int) -> str:
    from asterion.bot.ui_format import roman as _roman

    return _roman(value)


FLAGELO_FILL = "🟥"
# Decisão do autor 2026-11-26 §5.2: emoji exclusivo de cada Flagelo.
FLAGELO_EMOJI = {
    "varkhenn": "🔥",
    "nharvek": "🐍",
    "azharel": "🪬",
    "hemrath": "🩸",
    "korvann": "⚖️",
    "vaelith": "🌀",
}


def patron_line(active: bool, until=None, *, now=None) -> str | None:
    """``👑 **Patrono de Asterion** · `X Dias` `` (dias restantes); ``None`` sem Patrono.

    Decisão do autor 2026-11-27: sem Patrono ativo, a HUD não mostra linha nenhuma.
    """
    from asterion.bot.ui_format import mono

    if not active:
        return None
    if until is None:
        return f"👑 {mono('Patrono de Asterion')}"
    from datetime import UTC, datetime

    seconds = (until - (now or datetime.now(UTC))).total_seconds()
    days = max(1, -(-int(seconds) // 86400))
    name = mono("Patrono de Asterion")
    return f"👑 {name} · {mono(f'{days} Dias' if days != 1 else '1 Dia')}"


def flagelo_heading(region_id: str) -> str:
    from asterion.domain.flagelos import REGIONS_BY_ID

    region = REGIONS_BY_ID.get(region_id)
    if region is None:
        return "<b>Despertar</b>"
    flagelo = region.flagelo
    emoji = FLAGELO_EMOJI.get(flagelo.flagelo_id, "🩸")
    return f"{emoji} <b>Despertar de {escape(flagelo.short_name)}</b>"


def _flagelo_label(hud) -> str:
    """Botão do Flagelo: emoji + nome completo, ex.: ``🔥 Varkhenn, o Flagelo das Cinzas``."""
    from asterion.domain.flagelos import REGIONS_BY_ID

    status = hud.flagelo
    region = REGIONS_BY_ID.get(status.bar.region_id) if status else None
    if region is None:
        return "🔥 Despertar"
    return f"{FLAGELO_EMOJI.get(region.flagelo.flagelo_id, '🔥')} {region.flagelo.name}"


def flagelo_epithet(region_id: str) -> str | None:
    """``O Flagelo das Cinzas`` a partir de ``Varkhenn, o Flagelo das Cinzas``."""
    from asterion.domain.flagelos import REGIONS_BY_ID

    region = REGIONS_BY_ID.get(region_id)
    if region is None or ", " not in region.flagelo.name:
        return None
    epithet = region.flagelo.name.split(", ", 1)[1]
    return epithet[:1].upper() + epithet[1:]


# Variações dos avisos (v1.x): uma é sorteada a cada vez que a tela é montada.
# ``{e}`` é o título do Flagelo, ex.: "O Flagelo das Cinzas".
AWAKENING_NEAR_VARIANTS = (
    "⚠️ O ar pesa no peito. {e} está perto.",
    "⚠️ A terra range. {e} se aproxima.",
    "⚠️ Um frio antigo desce. {e} está perto.",
)
AWAKENING_AWAKE_VARIANTS = (
    "‼️ {e} despertou. Não há mais tempo.",
    "‼️ {e} despertou. Não há para onde fugir.",
    "‼️ {e} abriu os olhos. O Despertar chegou.",
)


def awakening_alert(region_id: str, percent: int) -> str | None:
    """Alerta do Despertar (decisão do autor 2026-11-29 §1).

    100% desperta; 70–99% se aproxima; abaixo de 70%, nenhum alerta.
    """
    import random

    epithet = flagelo_epithet(region_id)
    if epithet is None:
        return None
    if percent >= 100:
        return random.choice(AWAKENING_AWAKE_VARIANTS).format(e=escape(epithet))
    if percent >= 70:
        return random.choice(AWAKENING_NEAR_VARIANTS).format(e=escape(epithet))
    return None


def awakening_bar(points: int, threshold: int) -> str:
    """Barra do Despertar: 🟪 enquanto progride; em 100%, toda 🟥."""
    if threshold and points >= threshold:
        return "🟥" * 10
    return bar(points, threshold, "🟪")


def refuge_hud_text(view: WorldView, hud: RefugeHud | None = None) -> str:
    """HUD da Região atual (decisão fechada do autor) em HTML do Telegram.

    Ordem: título; identidade, Título, Aparência, Moldura, Coroas e Patrono; HP, Vigor e XP;
    Flagelo.
    Valores ``atual/máximo`` sem espaços ao redor da barra.
    """
    from asterion.bot.ui_format import HP_FILL, VIGOR_FILL, XP_FILL, identity, mono

    hud = hud or RefugeHud()
    header = [
        identity(
            emoji=CLASS_EMOJI.get(view.character_class, "👤"),
            name=view.name,
            level=view.level,
            legacy_level=view.legacy_level,
            guild_tag=hud.guild_tag,
            title=view.selected_title,
            title_id=view.selected_title_id,
            appearance_id=view.selected_appearance_id,
            frame_id=view.selected_frame_id,
        ),
        # v3.4: Patrono (só se ativo) e Coroas formam um bloco logo abaixo da identidade.
        "\n".join(
            line
            for line in (
                patron_line(view.patron_active, view.patron_until),
                f"🪙 <b>Coroas</b> · {mono(number(view.crowns))}",
            )
            if line
        ),
    ]
    stats = [
        f"❤️ <b>Vida</b> · {mono(f'{number(int(view.hp))}/{number(int(view.max_hp))}')}",
        bar(view.hp, view.max_hp, HP_FILL),
        f"⚡ <b>Vigor</b> · {mono(f'{view.vigor}/{view.max_vigor}')}",
        bar(view.vigor, view.max_vigor, VIGOR_FILL),
        f"✨ <b>XP</b> · {mono(f'{number(view.xp)}/{number(view.xp_required)}')}",
        bar(view.xp, view.xp_required, XP_FILL),
    ]
    hub = hub_of_region(view.region) or REGION_HUBS["tdo"]
    parts = [f"<b>{hub.emoji} {hub.region}</b>", *header, "\n".join(stats)]
    if hud.missions:
        parts.append(hud.missions)
    if hud.group is not None:
        # Grupo (party): mostra em qual grupo o jogador está, quem está nele e quem lidera.
        from asterion.bot.groups_ui import hud_member_lines

        lines = [f"👥 <b>Grupo</b> · {mono(f'{len(hud.group.members)}/4')}", ""]
        for member in hud.group.members:
            lines.extend(hud_member_lines(member))
        parts.append("\n".join(lines))
    if hud.flagelo is not None:
        # Decisão do autor 2026-11-26 §5.2: emoji exclusivo + "Despertar de <nome curto>";
        # a barra começa vermelha e fica toda roxa em 100%.
        # Decisão do autor 2026-11-29 §1: percentual monoespaçado ao lado da barra e
        # alerta acima do título (100% desperta; 70–99% se aproxima; <70% sem alerta).
        flagelo_bar = hud.flagelo.bar
        alert = awakening_alert(flagelo_bar.region_id, flagelo_bar.percent)
        lines = [
            *([alert] if alert else []),
            flagelo_heading(flagelo_bar.region_id),
            f"{awakening_bar(flagelo_bar.points, flagelo_bar.threshold)} "
            f"{mono(f'{flagelo_bar.percent}%')}",
        ]
        parts.append("\n".join(lines))
    return "\n\n".join(parts)


FLAGELO_BUTTON = ("🔥 Despertar", "flg:hub")
FLAGELO_AWAKE = "flg:now"


def refuge_menu_keyboard(
    *,
    gift_available: bool,
    flagelo_awake: bool = False,
    flagelo_label: str = "🔥 Despertar",
    event_button: InlineKeyboardButton | None = None,
) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if gift_available:
        rows.append([InlineKeyboardButton(text=DAILY_GIFT_BUTTON, callback_data="bn:gift")])
    if event_button is not None:
        # Próximo evento de horário fixo: sozinho numa linha, acima de Aventura e Mapa.
        rows.append([event_button])
    for pair in REFUGE_MENU:
        rows.append(
            [InlineKeyboardButton(text=label, callback_data=data) for label, data in pair]
        )
        if flagelo_awake and pair[0][1] == "pvp:hub":
            # Decisão do autor 2026-11-29 §2: sozinho numa linha, logo após Arena/Guilda.
            # Decisão do autor 2026-12-23: abre a tela do Flagelo desperto (vida e Enfrentar),
            # a mesma do menu de Eventos; antes levava direto ao combate.
            rows.append(
                [InlineKeyboardButton(text=flagelo_label, callback_data=FLAGELO_AWAKE)]
            )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def render_refuge_dashboard(
    view: WorldView,
    *,
    route_destinations: tuple[str, ...] = (),
    explore_remaining: int | None = None,
    can_hunt: bool = True,
    known_dungeons: bool = True,
    hud: RefugeHud | None = None,
) -> Screen:
    """Tela principal do Refúgio do Ocaso: HUD do personagem e Menu Principal.

    Os parâmetros de rotas, exploração, caçada e masmorra ficam por compatibilidade com
    os chamadores; o menu fixo não depende deles (cada destino trata a própria
    indisponibilidade). Alda, Oren e o Treinador de Armas saíram desta tela, mas
    seus callbacks (``p2:alda``, ``world:oren``, ``wpt:root``) seguem nos handlers.
    """
    if view.kind == "brazier":
        # O primeiro Braseiro mantém a tela própria do Prólogo.
        return render_world(view)
    hud = hud or RefugeHud()
    return Screen(
        refuge_hud_text(view, hud),
        # Imagem da Região atual, não a do refúgio.
        region_image_key((hub_of_region(view.region) or REGION_HUBS["tdo"]).key),
        refuge_menu_keyboard(
            gift_available=hud.gift_available,
            flagelo_awake=hud.flagelo is not None and hud.flagelo.flagelo_awake,
            flagelo_label=_flagelo_label(hud),
            event_button=botao_proximo_evento(datetime.now(UTC)),
        ),
        "HTML",
    )


