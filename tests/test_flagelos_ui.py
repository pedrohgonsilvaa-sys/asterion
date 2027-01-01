"""O Despertar dos Flagelos: telas do Telegram e envio do aviso à comunidade."""

from __future__ import annotations

import re
from dataclasses import replace
from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import UUID, uuid4

from asterion.application.flagelos import (
    NOTICE_TOPIC,
    ActiveFlagelo,
    CombatScreen,
    CombatStatus,
    GroupMember,
    HubView,
    NoticeView,
    OutcomeView,
    RankingLine,
    RegionBar,
    SelfState,
)
from asterion.application.outbox import OUTBOX_HANDLERS
from asterion.bot.flagelo_handlers import notice_target, register_flagelo_notices
from asterion.bot.flagelo_ui import (
    CAPTION_LIMIT,
    error_text,
    history_lines,
    profile_keyboard,
    render_ally_targets,
    render_combat,
    render_flagelo,
    render_hub,
    render_notice,
    render_outcome,
    spawn_keyboard,
    visible_length,
)
from asterion.domain import flagelos as fl


def _callbacks(screen) -> list[str]:
    return [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]


def _bars(points=(420, 310, 271, 412, 198, 337), active=None):
    return tuple(
        RegionBar(
            region.region_id,
            region.emoji,
            region.short_label,
            value,
            fl.THRESHOLD,
            fl.percent(value),
            region.region_id == active,
        )
        for region, value in zip(fl.REGIONS, points, strict=True)
    )


def test_hub_shows_the_six_bars_on_one_page_without_pagination():
    """Despertar: os 6 Flagelos numa só página, sem 📄 Página e sem páginas extras."""
    screen = render_hub(HubView(_bars(), None, None))
    assert "📄 <b>Página</b>" not in screen.text
    for line in (
        "🔥 <b>Varkhenn</b> · <code>420/500</code>\n🟪🟪🟪🟪🟪🟪🟪🟪⬜⬜ <code>84%</code>",
        "🕸️ <b>Nharvek</b> · <code>310/500</code>",
        "🪞 <b>Vaelith</b> · <code>337/500</code>",
    ):
        assert line in screen.text
    assert screen.text.startswith(
        "🔥 <b>Despertar dos Flagelos</b>\n\n<i>Os Flagelos dormem sob as Regiões"
    )
    assert screen.image_key == "menu.despertar"
    labels = [b.text for row in screen.keyboard.inline_keyboard for b in row]
    assert labels[0] == "🔥 Varkhenn, o Flagelo das Cinzas"
    assert labels[-2:] == ["↩️ Retornar", "🏠 Menu Principal"]
    assert _callbacks(screen) == [f"flg:f:{region.region_id}" for region in fl.REGIONS] + [
        "wev:hub",
        "menu:back",
    ]
    assert all(len(row) == 1 for row in screen.keyboard.inline_keyboard)


def test_flagelo_screen_shows_bestiary_region_awakening_and_face_button():
    """Fase C3 §21.1 e Alterações §I: 👁️ Despertar, sem Nível, Enfrentar só desperto."""
    asleep = render_flagelo(HubView(_bars(), None, None), "tdo")
    assert asleep.text.startswith(
        "🔥 <b>Varkhenn, o Flagelo das Cinzas</b>\n\n<i>Varkhenn não parece carregar cinzas."
    )
    assert "🗺️ <b>Região</b>" not in asleep.text
    assert "Ele dorme nas Terras do Ocaso." in asleep.text
    assert asleep.text.endswith(
        "👁️ <b>Despertar</b> · <code>420/500</code>\n🟪🟪🟪🟪🟪🟪🟪🟪⬜⬜ <code>84%</code>"
    )
    assert "Nível" not in asleep.text
    assert _callbacks(asleep) == ["flg:hub", "menu:back"]
    active = ActiveFlagelo(
        uuid4(),
        "tdo",
        "Terras do Ocaso",
        "Varkhenn, o Flagelo das Cinzas",
        31_840,
        35_060,
        18 * 60 + 5,
        3,
        200,
        0,
        True,
    )
    awake = render_flagelo(HubView(_bars(active="tdo"), active, None), "tdo")
    assert awake.keyboard.inline_keyboard[0][0].text == "⚔️ Enfrentar"
    assert _callbacks(awake) == ["flg:enter", "flg:hub", "menu:back"]
    fighting = render_flagelo(
        HubView(_bars(active="tdo"), active, SelfState(True, True, 0, 2, False)), "tdo"
    )
    assert _callbacks(fighting)[0] == "flg:fight"
    other = render_flagelo(HubView(_bars(active="tdo"), active, None), "vde")
    assert "flg:enter" not in _callbacks(other)


def test_last_rankings_are_not_shown_on_the_flagelo_screen():
    """O bloco Último Ranking saiu da tela (os dados continuam no jogo)."""
    lines = (
        RankingLine("offensive", 1, "Ana", 9_000),
        RankingLine("support", 1, "Bia", 300),
    )
    when = datetime(2026, 12, 18, 15, 30, tzinfo=UTC)
    view = HubView(_bars(), None, None, lines, "Varkhenn, o Flagelo das Cinzas", None, when)
    screen = render_flagelo(view, "tdo")
    assert "Ranking" not in screen.text and "Ofensivo" not in screen.text
    assert "Ana" not in screen.text and "Bia" not in screen.text
    assert screen.image_key == "flagelo.varkhenn"
    assert screen.fallback_image_key == "menu.despertar"
    assert "Ofensivo" not in render_hub(view).text
    assert "Ofensivo" not in render_flagelo(view, "vde").text


def test_each_flagelo_has_its_own_emoji_and_opening_narration():
    """MOLDES_FASE_C3_FLAGELOS: emoji próprio e narração de abertura, parágrafo inteiro."""
    from asterion.domain.flagelo_lore import COMBAT_NARRATIONS, FLAGELO_EMOJI

    assert FLAGELO_EMOJI == {
        "varkhenn": "🔥",
        "nharvek": "🕸️",
        "azharel": "📐",
        "hemrath": "🩸",
        "korvann": "🗿",
        "vaelith": "🪞",
    }
    hub = render_hub(HubView(_bars(), None, None))
    labels = [b.text for row in hub.keyboard.inline_keyboard for b in row]
    text = hub.text
    for region in fl.REGIONS:
        flagelo = region.flagelo
        emoji = FLAGELO_EMOJI[flagelo.flagelo_id]
        assert f"{emoji} {flagelo.name}" in labels
        assert f"{emoji} <b>{flagelo.short_name}</b>" in text
        screen = render_flagelo(HubView(_bars(), None, None), region.region_id)
        assert screen.text.startswith(f"{emoji} <b>{flagelo.name}</b>")
        combat = render_combat(
            CombatScreen(
                uuid4(),
                flagelo.name,
                1,
                8,
                1,
                2,
                "Ana",
                1,
                2,
                (),
                False,
                False,
                None,
                (),
                0,
            )
        )
        narration = COMBAT_NARRATIONS[flagelo.flagelo_id]
        assert "\n" not in narration and len(narration) <= 120  # até 3 linhas no celular
        assert combat.text.startswith(
            f"{emoji} <i>{narration}</i>\n\n{emoji} <b>{flagelo.name}</b>"
        )


def test_combat_screen_actions_and_telegraph():
    view = CombatScreen(
        uuid4(),
        "Varkhenn, o Flagelo das Cinzas",
        7,
        8,
        30_000,
        35_060,
        "Ana",
        400,
        500,
        ((1, "Impacto Resoluto"), (2, "Golpe de Guarda")),
        False,
        False,
        "Última Fagulha",
        (
            {"kind": "enemy_damaged", "amount": 120},
            {"kind": "player_damaged", "character": "c1", "amount": 96},
        ),
        1,
        personal_turn=7,
    )
    screen = render_combat(view, {"c1": "Lyra"})
    assert screen.text.startswith("🔥 <i>Varkhenn avança como uma muralha em brasa.")
    # Modelos de 2026-12-23: Histórico do Desbravar, golpe anunciado sem nome de habilidade.
    assert "Última Fagulha" not in screen.text
    assert (
        "📜 <b>Histórico</b> · 🌐 <code>Turno 7</code>\n\n"
        "☄️ Varkhenn prepara um golpe pesado.\n"
        "🔥 Varkhenn causou <b>96</b> em Lyra."
    ) in screen.text
    assert screen.image_key == "flagelo.varkhenn"
    assert screen.keyboard.inline_keyboard[-1][0].text == "🏃 Fugir"
    assert _callbacks(screen) == [
        "flg:a:atk:7",
        "flg:a:def:7",
        "flg:a:art1:7",
        "flg:a:art2:7",
        "flg:a:con:7",
        "flg:leave",
    ]
    assert all(len(row) == 1 for row in screen.keyboard.inline_keyboard)
    acted = render_combat(
        CombatScreen(uuid4(), view.name, 7, 8, 1, 2, "Ana", 1, 2, (), True, False, None, (), 0)
    )
    # Dá para trocar a ação até o turno virar: os botões continuam.
    assert _callbacks(acted)[0] == "flg:a:atk:7"
    assert _callbacks(acted)[-2:] == ["flg:a:con:7", "flg:leave"]
    assert "Ação registrada" not in acted.text


def test_notice_texts_follow_the_approved_models():
    for region in fl.REGIONS:
        name = region.flagelo.short_name
        spawn = render_notice("spawn", NoticeView(region.region_id, 0))
        assert f"<b>Despertar de {name}</b>" in spawn and region.region in spawn
        defeat = render_notice("defeat", NoticeView(region.region_id, 12, _RANKS))
        assert f"<b>{name} Derrotado</b>" in defeat and "Foram 12 os que ficaram" in defeat
        assert visible_length(spawn) <= CAPTION_LIMIT and visible_length(defeat) <= CAPTION_LIMIT
        assert "Recompensas" not in defeat
    assert "Uma só pessoa ficou" in render_notice("defeat", NoticeView("tdo", 1))


_RANKS = tuple(
    RankingLine(category, position, "M" * 16, 999_999, "LUAS")
    for category in fl.RANKING_CATEGORIES
    for position in (1, 2, 3)
)
_REWARD = {
    "xp": 1_000,
    "crowns": 500,
    "items": [{"name": "Ferro de Fuligem", "quantity": 4}, {"name": "Cinza Densa", "quantity": 8}],
    "equipment": {"name": "Lâmina da Última Brasa", "rarity": "Épico"},
    "recipe_name": "Martelo do Entulho Morto",
}


def _group(size: int) -> tuple[GroupMember, ...]:
    return tuple(
        GroupMember(UUID(int=index + 1), f"J{index}", "sentinela", 100 + index, 500, index == 1)
        for index in range(size)
    )


def _fight(size: int, me: int = 0, **changes) -> CombatScreen:
    group = _group(size)
    view = CombatScreen(
        uuid4(), "Varkhenn, o Flagelo das Cinzas", 3, 20, 2_000, 2_640, group[me].name,
        group[me].hp, 500, (), False, False, None, (), 0,
        self_class="sentinela", group=group, self_id=group[me].character_id,
    )  # fmt: skip
    return replace(view, **changes)


def _shown(screen) -> list[str]:
    return re.findall(r"<b>(J\d+)</b>", screen.text)


def test_group_shows_the_viewer_first_and_then_the_lowest_life():
    screen = render_combat(_fight(5, me=3))
    assert _shown(screen) == ["J3", "J0", "J1", "J2", "J4"]
    assert "✅🛡️ <b>J1</b>" in screen.text and "⏳🛡️ <b>J3</b>" in screen.text
    assert not any(data.startswith("flg:pg") for data in _callbacks(screen))


def test_six_to_ten_players_use_pages_of_five_and_keep_the_viewer():
    view = _fight(8)
    first, second = render_combat(view, page=0), render_combat(view, page=1)
    assert _shown(first) == ["J0", "J1", "J2", "J3", "J4"]
    assert _shown(second) == ["J0", "J5", "J6", "J7"]
    assert "flg:pg:1" in _callbacks(first) and "flg:pg:0" in _callbacks(second)
    # Página que deixou de existir (alguém caiu) mostra a última.
    assert render_combat(view, page=9).text == second.text
    # Trocar de página não mexe no Flagelo nem no Histórico.
    assert first.text.split("⏳")[0] == second.text.split("⏳")[0]
    assert first.text.split("📜")[1] == second.text.split("📜")[1]


def test_more_than_ten_players_use_the_summary():
    history = (
        {"kind": "player_action", "character": str(UUID(int=1)), "action": "attack", "damage": 40},
        {"kind": "player_action", "character": str(UUID(int=2)), "action": "attack", "damage": 30},
        *(
            {"kind": "player_damaged", "character": str(UUID(int=i)), "amount": 9, "action": "x"}
            for i in range(1, 50)
        ),
    )
    names = {str(m.character_id): m.name for m in _group(49)}
    screen = render_combat(_fight(49, history=history), names)
    assert "🛡️ <b>Você</b>" in screen.text and "Participantes" not in screen.text
    assert "➕ e mais <code>43</code>" in screen.text
    # Marca de ação e emoji da Classe juntos, sem espaço (pedido do autor).
    assert "✅🛡️ J1 · ❤️" in screen.text and "⏳🛡️ J2 · ❤️" in screen.text
    assert "⚔️ O grupo causou <b>70.</b>" in screen.text
    assert "causou <b>9</b> em você, <b>9</b> em J1, <b>9</b> em J2 e mais 46." in screen.text
    assert not any(data.startswith("flg:pg") for data in _callbacks(screen))


def test_history_follows_the_desbravar_lines():
    region = fl.REGIONS_BY_ID["tdo"]
    names = {"a": "Ana", "b": "[LUA] Bruno", "c": "Caio"}

    def act(who, action, damage=0, **extra):
        item = {"kind": "player_action", "character": who, "action": action, "damage": damage}
        return item | extra

    lines = history_lines(
        (
            act("a", "attack", 41),
            act("b", "attack", 82, critical=True),
            act("c", "defend"),
            act("a", "art", 67, label="Impacto Resoluto", applied=[{"dot": "burn", "turns": 2}]),
            act(
                "b", "consumable", label="Poção de Cura",
                support=[{"kind": "heal", "target": "b", "amount": 97, "turns": 0}],
            ),
            {"kind": "enemy_damaged", "amount": 41},
            {"kind": "player_idle", "character": "c"},
            {"kind": "player_damaged", "character": "c", "amount": 63, "action": "x",
             "prepared": True},
            {"kind": "player_dot", "character": "a", "dot": "burn", "amount": 12},
        ),
        names,
        region,
    )  # fmt: skip
    assert lines[0] == "⚔️ Ana atacou <b>41.</b>"
    assert lines[1] == "💥 [LUA] Bruno causou crítico <b>82!</b>"
    assert lines[2] == "🛡️ Caio se defendeu."
    assert "Impacto Resoluto" not in lines[3]
    assert lines[3].endswith("Ana causou <b>67</b> e aplicou <b>Queimadura</b> (2).")
    assert lines[4].endswith("usou <b>Poção de Cura</b> e recuperou <b>97 de HP</b>.")
    assert lines[5:] == [
        "⏳ Caio perdeu a oportunidade.",
        "🔥 Varkhenn causou <b>63</b> em Caio com o golpe poderoso preparado.",
        "🔥 Ana sofreu <b>12</b> por Queimadura.",
    ]


def test_fallen_player_and_dot_source_are_told_in_the_history():
    region = fl.REGIONS_BY_ID["tdo"]
    burn = next(a.key for a in fl.kit("varkhenn") if a.dot_kind == "burn")
    names = {"a": "[RSN] Johan", "b": "Ana"}
    history = (
        {"kind": "player_damaged", "character": "a", "amount": 47, "action": burn},
        {"kind": "player_fallen", "character": "a"},
        {"kind": "boss_dot", "amount": 2, "dot": "burn", "source": "b"},
    )
    assert history_lines(history, names, region) == [
        "🔥 Varkhenn causou <b>47</b> em [RSN] Johan.",
        "🔥 Varkhenn sofreu <b>2</b> por Queimadura de Ana.",
        "💀 [RSN] Johan caiu!",
    ]
    # Quem continua de pé recebe o efeito, com os turnos.
    assert "aplicou <b>Queimadura</b> (2)" in history_lines(history[:1], names, region)[0]


def test_active_effects_show_below_the_life_like_in_desbravar():
    burning = CombatStatus(dots=(("burn", 2, 1),), barrier=30, barrier_turns=2)
    view = _fight(2, boss_status=burning)
    group = (replace(view.group[0], status=burning), view.group[1])
    screen = render_combat(replace(view, group=group))
    assert screen.text.count("\n🔰 30 (2) 🔥 2 (1)") == 2


def test_long_history_never_passes_the_caption_limit():
    status = CombatStatus(
        dots=(("burn", 5, 2), ("poison", 5, 3), ("bleed", 5, 2)), barrier=999, barrier_turns=3
    )
    group = tuple(replace(m, name="[LUAS] " + "M" * 16, status=status) for m in _group(10))
    names = {str(m.character_id): m.name for m in group}
    history = tuple(
        {"kind": kind, "character": key, "action": "attack", "damage": 144, "amount": 158,
         "dot": "burn"}
        for kind in ("player_action", "player_damaged", "player_dot")
        for key in names
    )  # fmt: skip
    fight = _fight(10, group=group, history=history, telegraph="x", boss_status=status)
    screen = render_combat(fight, names)
    assert visible_length(screen.text) <= CAPTION_LIMIT
    assert "☄️ Varkhenn prepara um golpe pesado." in screen.text and "➕ e mais" in screen.text


def test_outcome_screens_for_every_flagelo():
    for region in fl.REGIONS:
        def view(kind, _region=region, **extra):
            return OutcomeView(kind, uuid4(), _region.region_id, 1_310, 2_640, **extra)

        won = render_outcome(view("victory", rankings=_RANKS, reward=_REWARD))
        assert "<b>Flagelo Derrotado</b>" in won.text and "🎁 <b>Recompensas:</b>" in won.text
        assert "✨ <code>1.000 XP</code>" in won.text and "Lâmina da Última Brasa" in won.text
        assert visible_length(won.text) <= CAPTION_LIMIT and won.timer is None
        assert _callbacks(won) == ["flg:hub", "menu:back"]
        nothing = render_outcome(view("victory", rankings=_RANKS))
        assert "Recompensas" not in nothing.text and "outras mãos" in nothing.text
        idle = render_outcome(view("idle"))
        assert idle.text.startswith("🚪 <b>Combate Abandonado</b>") and "⏳" not in idle.text


def test_ranking_has_profile_buttons_like_the_classification():
    me, other = uuid4(), uuid4()
    ranks = (
        RankingLine("offensive", 1, "Ana", 9, character_id=me),
        RankingLine("offensive", 2, "Bia", 5, character_id=other),
        RankingLine("support", 1, "Bia", 3, character_id=other),
    )
    notice = profile_keyboard(ranks, "bot").inline_keyboard
    assert len(notice) == 2
    assert notice[1][0].url == f"https://t.me/bot?start=perfil_{other.hex}"
    assert notice[0][0].text.startswith("#1 ") and "Ana" not in notice[0][0].text
    assert notice[1][0].text.startswith("#2 ") and "🥈" not in notice[1][0].text
    spawn = spawn_keyboard("bot").inline_keyboard[0][0]
    assert spawn.url == "https://t.me/bot?start=flagelo"
    won = render_outcome(OutcomeView("victory", uuid4(), "tdo", 0, 1, ranks, None, me))
    assert _callbacks(won)[:3] == [
        f"so:p:{other.hex}:v", f"so:grp:{other.hex}", f"so:sr:{other.hex}"
    ]


def test_reentry_popup_tells_minutes_and_seconds():
    assert error_text("reentry_wait", 84).endswith("Faltam 1 min e 24 s para voltar à luta.")
    assert "Faltam 40 s para" in error_text("reentry_wait", 40)


def test_ally_targets_follow_the_target_screen_pattern():
    screen = render_ally_targets(_group(2), "art1", 4)
    assert screen.text.startswith("✨ <i>O Flagelo não dá trégua")
    assert "🛡️ <b>J0</b>\n❤️ <code>100/500</code>" in screen.text
    assert [b.text for row in screen.keyboard.inline_keyboard for b in row] == [
        "🛡️ J0", "🛡️ J1", "↩️ Retornar",
    ]  # fmt: skip


class _Bot:
    def __init__(self):
        self.sent = []

    async def me(self):
        return SimpleNamespace(username="asterion_bot")

    async def get_me(self):
        return SimpleNamespace(username="asterion_bot")

    async def send_message(self, **kwargs):
        self.sent.append(kwargs)

    async def send_photo(self, **kwargs):
        self.sent.append(kwargs)


class _Service:
    async def notice_view(self, event_id):
        return NoticeView("tdo", 3, (RankingLine("offensive", 1, "Ana", 980, "LUA", "errante"),))


async def test_outbox_handler_posts_the_spawn_button_when_there_is_no_art():
    deliver = register_flagelo_notices(_Service(), -100123, 77)
    assert OUTBOX_HANDLERS[NOTICE_TOPIC] is deliver
    bot = _Bot()
    await deliver({"kind": "spawn", "event_id": str(uuid4()), "region_id": "tdo"}, bot=bot)
    (sent,) = bot.sent
    assert (sent["chat_id"], sent["message_thread_id"]) == (-100123, 77)
    assert sent["text"].startswith("🔥 <b>Despertar de Varkhenn</b>")
    assert sent["parse_mode"] == "HTML"
    button = sent["reply_markup"].inline_keyboard[0][0]
    assert button.url == "https://t.me/asterion_bot?start=flagelo"


async def test_outbox_handler_sends_the_flagelo_art():
    deliver = register_flagelo_notices(
        _Service(), -100123, None, lambda: {"flagelo.varkhenn": "telegram-file-id"}
    )
    bot = _Bot()
    await deliver({"kind": "defeat", "event_id": str(uuid4())}, bot=bot)
    (sent,) = bot.sent
    assert sent["photo"] == "telegram-file-id" and "reply_markup" not in sent
    assert "🥇🗡️ <b>[LUA] Ana</b> · <code>980</code>" in sent["caption"]


def test_notices_go_to_the_chosen_community_topic():
    def target(env, chat=None, topic=None):
        return notice_target(
            SimpleNamespace(
                app_env=env, community_chat_id=chat, community_events_topic_id=topic
            )
        )

    official = (-1003918371529, 296)
    assert target("production") == official
    assert target("production", chat=official[0]) == official
    assert target("production", chat=-100123) == (-100123, None)  # outro grupo: sem tópico
    assert target("production", chat=official[0], topic=7) == (official[0], 7)
    assert target("development") == (None, None)  # bot local não avisa a comunidade


async def test_outbox_handler_without_community_chat_sends_nothing():
    deliver = register_flagelo_notices(_Service(), None, None)
    bot = _Bot()
    await deliver({"kind": "defeat", "event_id": str(uuid4())}, bot=bot)
    assert bot.sent == []


def test_each_flagelo_has_its_own_art_in_the_asset_catalog():
    from asterion.bot.asset_catalog import assets_root, build_asset_images

    images = build_asset_images((), assets_root())
    for region in fl.REGIONS:
        assert f"flagelo.{region.flagelo.flagelo_id}" in images
