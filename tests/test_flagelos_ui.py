"""O Despertar dos Flagelos: telas do Telegram e envio do aviso à comunidade."""

from __future__ import annotations

from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

from asterion.application.flagelos import (
    NOTICE_TOPIC,
    ActiveFlagelo,
    CombatScreen,
    HubView,
    RankingLine,
    RegionBar,
    SelfState,
)
from asterion.application.outbox import OUTBOX_HANDLERS
from asterion.bot.flagelo_handlers import register_flagelo_notices
from asterion.bot.flagelo_ui import render_combat, render_flagelo, render_hub, render_notice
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


def test_hub_shows_the_six_bars_absolute_and_percent():
    """Molde 27: 3 barras por página (2 páginas), com Página antes da lista."""
    first = render_hub(HubView(_bars(), None, None), 0)
    second = render_hub(HubView(_bars(), None, None), 1)
    assert "📄 <b>Página</b> · <code>1/2</code>" in first.text
    assert "📄 <b>Página</b> · <code>2/2</code>" in second.text
    for line in (
        "🔥 <b>Varkhenn</b> · <code>420/500</code>\n🟪🟪🟪🟪🟪🟪🟪🟪⬜⬜ <code>84%</code>",
        "🕸️ <b>Nharvek</b> · <code>310/500</code>",
    ):
        assert line in first.text
    assert "🪞 <b>Vaelith</b> · <code>337/500</code>" in second.text
    screen = first
    assert screen.text.startswith(
        "🔥 <b>Despertar dos Flagelos</b>\n\n<i>Os Flagelos dormem sob as Regiões"
    )
    assert screen.image_key == "menu.despertar"
    labels = [b.text for row in screen.keyboard.inline_keyboard for b in row]
    assert labels[0] == "🔥 Varkhenn, o Flagelo das Cinzas"
    assert labels[-2:] == ["↩️ Retornar", "🏠 Menu Principal"]
    assert _callbacks(screen)[:3] == [f"flg:f:{region.region_id}" for region in fl.REGIONS[:3]]
    assert _callbacks(second)[:3] == [f"flg:f:{region.region_id}" for region in fl.REGIONS[3:6]]
    assert _callbacks(screen)[3:] == ["flg:hub:1", "wev:hub", "menu:back"]
    assert all(len(row) == 1 for row in screen.keyboard.inline_keyboard)


def test_flagelo_screen_shows_bestiary_region_awakening_and_face_button():
    """Fase C3 §21.1 e Alterações §I: 👁️ Despertar, sem Nível, Enfrentar só desperto."""
    asleep = render_flagelo(HubView(_bars(), None, None), "tdo")
    assert asleep.text.startswith(
        "🔥 <b>Varkhenn, o Flagelo das Cinzas</b>\n\n<i>Varkhenn não parece carregar cinzas."
    )
    assert "🗺️ <b>Região</b> · <code>Terras do Ocaso</code>\n\n" in asleep.text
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


def test_last_rankings_are_listed_on_the_flagelo_screen():
    lines = (
        RankingLine("offensive", 1, "Ana", 9_000),
        RankingLine("support", 1, "Bia", 300),
    )
    when = datetime(2026, 12, 18, 15, 30, tzinfo=UTC)
    view = HubView(_bars(), None, None, lines, "Varkhenn, o Flagelo das Cinzas", None, when)
    screen = render_flagelo(view, "tdo")
    assert (
        "🏆 <b>Ranking</b>\n<code>Varkhenn, o Flagelo das Cinzas</code>\n📅 18/12/2026 12:30"
        in screen.text
    )
    assert "🗡️ <b>Ofensivo:</b>\n\n🥇 Ana · 9.000" in screen.text
    assert "✨ <b>Suporte:</b>\n\n🥇 Bia · 300" in screen.text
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
    pages = [render_hub(HubView(_bars(), None, None), page) for page in (0, 1)]
    labels = [b.text for hub in pages for row in hub.keyboard.inline_keyboard for b in row]
    text = "\n".join(hub.text for hub in pages)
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
                first_turn=True,
            )
        )
        narration = COMBAT_NARRATIONS[flagelo.flagelo_id]
        assert "\n" not in narration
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
        first_turn=True,
    )
    screen = render_combat(view, {"c1": "Lyra"})
    assert screen.text.startswith("🔥 <i>Varkhenn se ergue da cinza")
    assert "⚠️ <i>O Flagelo prepara Última Fagulha.</i>" in screen.text
    # Alterações §J: linha em branco depois do título do Histórico; dano sem nome do golpe.
    assert (
        "📜 <b>Histórico</b> · 🌐 <code>Turno 7</code>\n\n"
        "⚔️ Varkhenn sofreu <b>120 de dano</b>.\n"
        "🔥 Varkhenn causou <b>96 de dano</b> em Lyra."
    ) in screen.text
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
        CombatScreen(uuid4(), "x", 7, 8, 1, 2, "Ana", 1, 2, (), True, False, None, (), 0)
    )
    assert _callbacks(acted) == ["flg:leave"]


def test_notice_texts_follow_the_specification():
    assert render_notice(
        "spawn", "Varkhenn, o Flagelo das Cinzas", "Varkhenn", "Terras do Ocaso"
    ) == (
        "⚠️ O Despertar começou.\n\nVarkhenn, o Flagelo das Cinzas, despertou nas Terras do Ocaso."
    )
    assert render_notice(
        "spawn", "Korvann, o Flagelo do Contrapeso", "Korvann", "Altos Cinéreos"
    ).endswith("despertou nos Altos Cinéreos.")
    assert render_notice("defeat", "x", "Varkhenn", "Terras do Ocaso") == (
        "🏆 O Flagelo foi derrotado.\n\nVarkhenn caiu. O ciclo do Despertar recomeçou."
    )


class _Bot:
    def __init__(self):
        self.sent = []

    async def get_me(self):
        return SimpleNamespace(username="asterion_bot")

    async def send_message(self, **kwargs):
        self.sent.append(kwargs)


class _Service:
    async def notice_payload(self, event_id):
        return "Varkhenn, o Flagelo das Cinzas", "Varkhenn", "Terras do Ocaso"


async def test_outbox_handler_posts_to_the_community_topic_with_a_hub_link():
    deliver = register_flagelo_notices(_Service(), -100123, 77)
    assert OUTBOX_HANDLERS[NOTICE_TOPIC] is deliver
    bot = _Bot()
    await deliver({"kind": "spawn", "event_id": str(uuid4()), "region_id": "tdo"}, bot=bot)
    (sent,) = bot.sent
    assert (sent["chat_id"], sent["message_thread_id"]) == (-100123, 77)
    assert sent["text"].startswith("⚠️ O Despertar começou.")
    button = sent["reply_markup"].inline_keyboard[0][0]
    assert button.url == "https://t.me/asterion_bot?start=flagelo"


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
