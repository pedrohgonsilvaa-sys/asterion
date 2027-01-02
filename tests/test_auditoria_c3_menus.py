"""Auditoria visual, Fase C3 PR 3: menus (Códice, Bestiário, Classificação, Benefícios,
Apoiar, Comunidade, Configurações, Notificações e Conta)."""

from __future__ import annotations

from datetime import UTC, date, datetime
from uuid import uuid4

import pytest
from sqlalchemy import select

from asterion.application.account import NotificationPreferenceView
from asterion.application.character_surfaces import BestiaryRecordView, KnowledgeView
from asterion.application.engagement import DailyGiftView
from asterion.application.knowledge_catalog import TDO_REGION_ID, TDO_REGION_LABEL
from asterion.application.payments import OrderView, ShopView
from asterion.application.ranking import LevelBoardRow, LevelBoardView, RankingService, total_xp
from asterion.bot.account_ui import (
    render_account,
    render_notifications,
    render_rename_prompt,
    render_settings,
)
from asterion.bot.asset_catalog import _MENU_ART
from asterion.bot.benefits_ui import render_benefits, render_code_prompt, render_gift
from asterion.bot.character_surfaces_ui import (
    render_bestiary_detail,
    render_bestiary_region,
    render_bestiary_root,
)
from asterion.bot.creation_handlers import _caption_too_long
from asterion.bot.ranking_ui import (
    render_empty_category,
    render_level_board,
    render_ranking_root,
)
from asterion.bot.shop_ui import render_orders, render_shop, render_terms
from asterion.domain.leveling import level_requirement
from asterion.domain.payments import CHRONICLE_PASS, PAID, PATRON
from asterion.infrastructure.db.models import Character, CharacterNotificationPreference
from tests.test_social import ANA, BEA, CAI, SERVER, _seed


def _labels(screen) -> list[list[str]]:
    return [[button.text for button in row] for row in screen.keyboard.inline_keyboard]


def _callbacks(screen) -> list[str]:
    return [button.callback_data for row in screen.keyboard.inline_keyboard for button in row]


HOME = ["↩️ Retornar"], ["🏠 Menu Principal"]
HOME_ONLY = [["🏠 Menu Principal"]]


# ---- Códice e Bestiário ----------------------------------------------------------------


def test_tdo_region_label_has_the_refuge_emoji_and_no_level():
    assert TDO_REGION_LABEL == "🌘 Terras do Ocaso"
    assert _MENU_ART["menu.codice"] == "menu_codice"
    assert _MENU_ART["menu.beneficios"] == "menu_beneficios"


def _record(index: int, stage: str = "observed", label: str = "Observado"):
    return BestiaryRecordView(
        "cao_cinereo" if index == 0 else f"tdo-{index}", f"Criatura {index}", stage, label,
        (), (), (), (),
    )  # fmt: skip


def _bestiary(*records) -> KnowledgeView:
    return KnowledgeView("vigia", (), records, (), frozenset())


def test_bestiary_root_lists_regions_one_button_per_line():
    from asterion.application.knowledge_catalog import CREATURE_PRESENTATION

    tdo = next(key for key, value in CREATURE_PRESENTATION.items() if value.region_id == "tdo")
    vde = next(key for key, value in CREATURE_PRESENTATION.items() if value.region_id == "vde")
    view = _bestiary(
        BestiaryRecordView(tdo, "A", "known", "Conhecido", (), (), (), ()),
        BestiaryRecordView(vde, "B", "known", "Conhecido", (), (), (), ()),
    )
    screen = render_bestiary_root(view)
    assert screen.image_key == "menu.codice.bestiario"
    assert screen.text.startswith("<b>🐾 Bestiário</b>\n\n<i>Cada criatura que cruzou")
    assert "🌘 <b>Terras do Ocaso</b> · <code>1 Criatura</code>" in screen.text
    assert _labels(screen) == [
        ["🌘 Terras do Ocaso"], ["🪢 Vales dos Enforcados"], *HOME
    ]  # fmt: skip


def test_empty_bestiary_shows_only_the_notice_and_the_two_last_buttons():
    screen = render_bestiary_root(_bestiary())
    assert screen.text.endswith("🚫 Nenhuma criatura registrada ainda.")
    assert _labels(screen) == list(HOME)


def test_bestiary_region_lists_blocks_with_stage_emoji_and_pages():
    from asterion.application.knowledge_catalog import CREATURE_PRESENTATION

    tdo = [key for key, value in CREATURE_PRESENTATION.items() if value.region_id == "tdo"]
    assert len(tdo) > 5
    stages = [("observed", "Observado"), ("known", "Conhecido"), ("studied", "Estudado"),
              ("dominated", "Dominado")]  # fmt: skip
    records = tuple(
        BestiaryRecordView(creature, f"Criatura {index}", *stages[index % 4], (), (), (), ())
        for index, creature in enumerate(tdo[:6])
    )
    screen = render_bestiary_region(_bestiary(*records), TDO_REGION_ID)
    assert screen.text.startswith("🌘 <b>Terras do Ocaso</b>\n\n<i>Nas Terras do Ocaso, a fuligem")
    assert "📄 <b>Página</b> · <code>1/2</code>" in screen.text
    assert "<b>Criatura 0</b>\n👁️ <code>Observado</code>" in screen.text
    assert "<b>Criatura 1</b>\n📘 <code>Conhecido</code>" in screen.text
    assert "<b>Criatura 2</b>\n🔬 <code>Estudado</code>" in screen.text
    assert "<b>Criatura 3</b>\n👑 <code>Dominado</code>" in screen.text
    assert "Criatura 5" not in screen.text
    assert _labels(screen)[-3:] == [["▶️ Próxima"], *HOME]
    assert "kb:br:tdo:1" in _callbacks(screen)
    second = render_bestiary_region(_bestiary(*records), TDO_REGION_ID, 1)
    assert "Criatura 5" in second.text and "📄 <b>Página</b> · <code>2/2</code>" in second.text


def test_bestiary_detail_uses_sections_and_returns_to_the_region():
    from asterion.application.knowledge_catalog import CREATURE_PRESENTATION

    creature = next(key for key, value in CREATURE_PRESENTATION.items() if value.region_id == "tdo")
    habitat = CREATURE_PRESENTATION[creature].habitats[0]
    record = BestiaryRecordView(
        creature, "Fera", "dominated", "Dominado", (habitat,), ("Fera Faminta",),
        ("Couro Escoriado",), ("Mordida",), "Uma nota.",
    )  # fmt: skip
    screen = render_bestiary_detail(_bestiary(record), record)
    assert screen.image_key == f"creature:{creature}"
    assert "<i>Uma nota.</i>" in screen.text
    assert (
        "📖 <b>Registro</b> · <code>Dominado</code>\n"
        "🗺️ <b>Região</b> · <code>Terras do Ocaso</code>"
    ) in screen.text
    assert "🏞️ <b>Habitat:</b>\n\n📍 <code>" in screen.text
    assert "🧱 <b>Materiais:</b>\n\n" in screen.text
    assert "<code>Couro Escoriado</code>" in screen.text
    assert "📓 <b>Notas de Campo:</b>\n\n📝 <code>Mordida</code>" in screen.text
    assert "🔀 <b>Variantes:</b>\n\n🧬 <code>Fera Faminta</code>" in screen.text
    assert _callbacks(screen) == ["kb:br:tdo", "menu:back"]


# ---- Classificação ---------------------------------------------------------------------


def test_ranking_root_lists_all_categories_of_molde_25():
    screen = render_ranking_root()
    assert screen.image_key == "menu.classificacao"
    assert screen.text.startswith("<b>🏆 Classificação</b>\n\n<i>Asterion lembra de quem")
    assert _labels(screen) == [
        ["📈 Nível", "🛡️ Classe"],
        ["🕯️ Raça", "🔥 Elo"],
        ["🗝️ Masmorras", "🐉 Flagelos"],
        ["⚔️ Abates", "🏰 Guildas"],
        ["⚒️ Ofícios"],
        ["🏠 Menu Principal"],
    ]


def test_empty_category_shows_molde_text_in_italic():
    screen = render_empty_category("m")
    assert screen.text == (
        "<b>🗝️ Classificação de Masmorras</b>\n\n<i>Nenhum aventureiro ainda chegou até aqui. "
        "O ranking permanece vazio, aguardando os primeiros feitos que darão nome aos seus "
        "lugares.</i>"
    )
    assert _labels(screen) == [["↩️ Retornar"], ["🏠 Menu Principal"]]


def test_level_board_shows_legacy_only_when_present():
    view = LevelBoardView(
        (LevelBoardRow(1, "Malethra", "tecelao", 60, 32600, None, 1),),
        0,
        1,
        None,
    )
    text = render_level_board(view).text
    assert "<b>Malethra</b>\n🏛️ Legado I · <code>Nv. 60</code> (32.600 XP)" in text
    plain = LevelBoardView((LevelBoardRow(2, "Dasto", "vigia", 12, 2371, None),), 0, 1, None)
    assert "Legado" not in render_level_board(plain).text


def test_level_board_uses_one_block_per_adventurer():
    view = LevelBoardView(
        (
            LevelBoardRow(1, "Cael", "sentinela", 34, 412880, "RSN"),
            LevelBoardRow(2, "Lyra", "errante", 33, 398120, None),
        ),
        0,
        10,
        42,
    )
    screen = render_level_board(view)
    assert screen.text == (
        "<b>📈 Classificação de Nível</b>\n\n<i>Os aventureiros que mais longe chegaram na "
        "estrada. Cada nível aqui custou noites mal dormidas, feridas mal fechadas e muita "
        "cinza no caminho. Os nomes do topo são os que o Refúgio mais ouve contar.</i>\n\n"
        "📄 <b>Página</b> · <code>1/10</code>\n\n"
        "#1 🥇🛡️ <b>[RSN] Cael</b>\n✨ <code>Nv. 34</code> (412.880 XP)\n\n"
        "#2 🥈🗡️ <b>Lyra</b>\n✨ <code>Nv. 33</code> (398.120 XP)"
    )
    assert _labels(screen) == [["▶️ Próxima"], *HOME]
    single = render_level_board(LevelBoardView((), 0, 1, None), character_class="vigia")
    assert single.text.startswith("<b>🏹 Classificação dos Vigias</b>")
    assert "Página" not in single.text and "Ranking Pessoal" not in single.text


def test_total_xp_adds_every_passed_level():
    assert total_xp(1, 120) == 120
    assert total_xp(3, 5) == level_requirement(1) + level_requirement(2) + 5


@pytest.mark.asyncio
async def test_level_board_filters_by_class_and_race_and_finds_the_actor(database):
    await _seed(database)
    async with database[1].begin() as session:
        rows = (await session.scalars(select(Character).order_by(Character.name))).all()
        ana, bea, cai = rows
        ana.level, bea.level, cai.level = 20, 40, 30
        cai.character_class = "vigia"
        cai.race = "velado"
    service = RankingService(database[1], SERVER)
    board = await service.level_board(ANA)
    assert [row.name for row in board.rows] == ["Bea", "Cai", "Ana"]
    assert board.own_position == 3 and board.pages == 1
    assert board.rows[0].total_xp == total_xp(40, 0)
    async with database[1].begin() as session:
        ana = await session.scalar(select(Character).where(Character.telegram_id == ANA))
        ana.level, ana.legacy_level = 1, 1
    # Legado I no Nv. 1 fica acima de qualquer Nível sem Legado.
    assert [r.name for r in (await service.level_board(ANA)).rows] == ["Ana", "Bea", "Cai"]
    vigias = await service.level_board(BEA, character_class="vigia")
    assert [row.name for row in vigias.rows] == ["Cai"] and vigias.own_position is None
    velados = await service.level_board(CAI, race="velado")
    assert [row.name for row in velados.rows] == ["Cai"] and velados.own_position == 1


# ---- Benefícios, Apoiar e Comunidade ---------------------------------------------------


def test_benefits_pairs_and_patron_only_with_the_shop_open():
    closed = render_benefits()
    assert closed.image_key == "menu.beneficios"
    assert _labels(closed) == [
        ["🎁 Dádiva Diária"],
        ["📣 Chamado de Asterion"],
        ["🎟️ Códigos de Asterion"],
        ["📜 Trilha da Crônica"],
        *HOME_ONLY,
    ]
    opened = render_benefits(shop_open=True)
    assert _labels(opened)[4] == ["👑 Patrono de Asterion"]


def test_gift_shows_one_day_per_block_with_region_materials():
    screen = render_gift(DailyGiftView(2, False, "Terras do Ocaso", (date(2026, 12, 16),)))
    assert "✅ <b>Dia 1</b>\n🪙 <code>10 Coroas</code>" in screen.text
    assert "⬜️ <b>Dia 3</b>\n" in screen.text and "Pó de Têmpera I</code>" in screen.text
    assert _labels(screen) == [["🎁 Resgatar"], *HOME]


def test_code_prompt_swaps_the_request_for_the_warning():
    assert render_code_prompt().text.endswith("no seu lugar.</i>")
    failed = render_code_prompt("Código inválido.")
    assert failed.text.endswith("<i>Código inválido.</i>")


def _shop(price: int | None = 1990) -> ShopView:
    return ShopView(True, {PATRON: price}, None, False, 0, (), False, False)


def test_support_screen_lists_prestige_by_reward_type():
    screen = render_shop(_shop())
    assert "No valor de R$ 19,90 por 30 dias.</i>" in screen.text
    assert "🏅 <b>30 dias</b>\n🟣 <code>Aliado do Refúgio</code>" in screen.text
    assert "🖼️ <b>270 dias</b>\n🟠 <code>Chama Perene</code>" in screen.text
    assert "🧥 <b>360 dias</b>\n🔴 <code>Manto do Patrono</code>" in screen.text
    # O apoio ativo entrega título e moldura; não há skin para prometer.
    assert "Skin" not in screen.text and not _caption_too_long(screen)
    assert screen.text.startswith("👑 <b>Patrono de Asterion</b>\n\n<i>Asterion é feito por um")
    assert "Trilha" not in screen.text
    assert _labels(screen) == [["🛒 Comprar Patrono"], ["🧾 Meus Pedidos"], *HOME]
    assert "No valor" not in render_shop(_shop(None)).text


def test_terms_only_have_accept():
    screen = render_terms(PATRON, 1990, 60)
    assert _labels(screen) == [["✅ Aceitar"], *HOME]
    assert _callbacks(screen)[1] == "pay:root"
    assert screen.text.startswith("🛒 <b>Comprar Patrono</b>\n\n<i>Título e moldura")
    assert "em até 7 dias após o pagamento" in screen.text


def test_premium_trail_purchase_screen():
    screen = render_terms(CHRONICLE_PASS, 1490, 60)
    assert screen.text.startswith("🛒 <b>Comprar Trilha da Crônica</b>")
    assert "Libera os 20 Marcos Premium" in screen.text and "R$ 14,90" in screen.text
    assert "em até 7 dias após o pagamento" in screen.text and "Passe" not in screen.text
    assert _labels(screen) == [["✅ Aceitar"], *HOME]
    assert _callbacks(screen)[1] == "cr:trail"


def test_orders_show_date_with_emoji_and_empty_notice():
    order = OrderView(
        uuid4(), "nsu", PATRON, "Patrono de Asterion", 1990, PAID,
        datetime(2026, 12, 3, 23, 14, tzinfo=UTC), None, None, None, None,
    )  # fmt: skip
    screen = render_orders([order], datetime.now(UTC))
    assert screen.text.endswith(
        "📅 <b>03/12/2026, 20:14</b>\n💰 R$ 19,90\n✅ <code>Pago</code>"
    )
    trail = render_orders([order], datetime.now(UTC), CHRONICLE_PASS)
    assert "19,90" not in trail.text and _callbacks(trail)[0] == "cr:trail"
    assert render_orders([], datetime.now(UTC)).text.endswith("o valor e o andamento.</i>")


# ---- Configurações, Notificações e Conta -----------------------------------------------


def test_settings_and_account_buttons_are_one_per_line():
    assert _labels(render_settings()) == [
        ["🔔 Notificações"], ["🆘 Ajuda"], ["👤 Conta"], *HOME_ONLY
    ]  # fmt: skip


def test_notifications_show_every_category_with_its_action():
    views = {
        category: NotificationPreferenceView(category != "guild", 0)
        for category in ("events", "competitive", "guild", "market", "chronicle")
    }
    screen = render_notifications(views)
    assert "✅🌌 <b>Eventos</b> · <code>Ativas</code>" in screen.text
    assert "🚫🏰 <b>Guilda</b> · <code>Silenciadas</code>" in screen.text
    assert _labels(screen) == [
        ["🔕 Eventos"], ["🔕 Competitivo"], ["🔔 Guilda"], ["🔕 Mercado"], ["🔕 Crônica"], *HOME
    ]  # fmt: skip
    assert _callbacks(screen)[2] == "settings:n:guild:0:0"


@pytest.mark.asyncio
async def test_notifications_read_every_screen_category(database):
    from asterion.application.account import AccountService
    from asterion.domain.creation import NamePolicy

    ids = await _seed(database)
    async with database[1].begin() as session:
        session.add(
            CharacterNotificationPreference(
                character_id=ids[ANA], category="guild", enabled=False, revision=3
            )
        )
    service = AccountService(database[1], SERVER, NamePolicy())
    views = await service.notifications(ANA)
    assert list(views) == [
        "events",
        "competitive",
        "guild",
        "market",
        "chronicle",
        "essentials",
    ]
    assert views["guild"] == NotificationPreferenceView(False, 3)
    assert views["events"] == NotificationPreferenceView(True, 0)


def test_rename_prompt_has_no_reservation_warning():
    screen = render_rename_prompt(name="Cael")
    assert screen.text == (
        "✏️ <b>Renomear</b>\n\n<i>Um nome novo não apaga o que foi feito com o antigo, mas é "
        "ele que os outros vão ler daqui em diante.</i>\n\n"
        "🏷️ <b>Nome Atual</b> · <code>Cael</code>\n🪙 <b>Custo</b> · <code>250 Coroas</code>\n"
        "⏳ <b>Recarga</b> · <code>30 Dias</code>\n\n"
        "<i>Escolha com calma o novo nome, pois é ele que os outros aventureiros "
        "vão passar a ler. Envie no chat o novo nome do personagem, com 3 a 16 letras, "
        "sem números, símbolos ou nome já usado por outro jogador.</i>"
    )
    assert "reservado" not in screen.text


def test_account_buttons_are_one_per_line():
    from asterion.application.account import AccountView

    view = AccountView(uuid4(), "Cael", 10, 0, None, None, None)
    assert _labels(render_account(view)) == [
        ["✏️ Renomear"], ["🗑️ Apagar Personagem"], *HOME
    ]  # fmt: skip


def test_gift_marks_only_claimed_days_and_shows_their_dates():
    view = DailyGiftView(3, True, "Terras do Ocaso", (date(2026, 12, 16), date(2026, 12, 17)))
    text = render_gift(view).text
    assert "✅ <b>Dia 2</b>" in text and "⬜️ <b>Dia 3</b>" in text
    assert "📆 Resgatado em 16/12" in text
    assert "📆 Resgatado em 17/12" in text
    assert text.count("Resgatado em") == 2
