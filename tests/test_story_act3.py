"""História em 6 atos, Ato 3 contra PostgreSQL: passagem de ato, missões, covil e item."""

import re
from dataclasses import replace
from decimal import Decimal
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import func, select

from asterion.application import story as story_app
from asterion.application.dungeons import DungeonService
from asterion.application.road import NARETH_POSTO, RoadService
from asterion.application.story import StoryService
from asterion.application.world import BRAZIER_ID, WorldService
from asterion.bot.dungeon_handlers import dungeon_router
from asterion.bot.dungeon_ui import render_dungeons
from asterion.bot.road_ui import render_road
from asterion.bot.story_handlers import story_router
from asterion.bot.world_handlers import world_router
from asterion.domain.leveling import boss_milestone_xp
from asterion.domain.story import StoryError
from asterion.domain.story_lair import ARCONTE_LAIR_ID
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Achievement,
    Brazier,
    Character,
    CodexEntry,
    CombatRecord,
    EquipmentItem,
    MaterialStack,
    RewardComponent,
    RewardEvent,
    Unlock,
)
from tests.test_creation_ui import callback_update
from tests.test_dungeon_multiplayer import _seed_party
from tests.test_masmorras_v1 import _win_current_encounter
from tests.test_party_dungeon_lobby import _make_party
from tests.test_story_act1 import ACTOR, _finish
from tests.test_story_act2 import _progress, _row
from tests.test_story_lair import _win_together
from tests.test_tdo_crypt import _seed

CORE = "material.nareth.nucleo_arconte_invertido"
# Uma rota sem luta nas cenas (só o chefe) e outra lutando em todas as que têm luta.
CALM = {
    "Os Marcos": "🧵 Esticar um Cordel",
    "Três Poços": "❓ Perguntar da Ajuda",
    "A Aprendiz": "✏️ Entregar o Lápis",
    "O Observatório": "👁️ Fechar os Olhos",
    "O Livro": "📖 Ler as Medições",
    "A Fogueira": "🍞 Perguntar da Perda",
    "As Linhas": "🦶 Pisar Fora",
    "A Verdade": "🧭 Chamar as Rotas",
}
FIGHTING = {
    "Os Marcos": "🛞 Seguir os Sulcos",
    "Três Poços": "🪜 Descer ao Poço",
    "A Aprendiz": "📐 Falar com Talen",
    "O Observatório": "✋ Segurar o Fio",
    "O Livro": "📚 Levar o Livro",
    "A Fogueira": "⚖️ Perguntar quem Paga",
    "As Linhas": "📏 Parar na Linha",
    "A Verdade": "📣 Falar na Praça",
}


async def _heal_fighter(sessions, view):
    async with sessions.begin() as session:
        record = await session.get(CombatRecord, view.encounter_id)
        state = decode(record.snapshot, record.id, view.combat.ruleset, view.combat.version)
        player = state.fighters["player"]
        player.hp = player.stats.hp
        for fighter in state.fighters.values():  # o teste é das telas: o sorteio não derrota
            if not fighter.character_class:
                fighter.stats = replace(fighter.stats, attack=Decimal(1))
        record.snapshot = encode(state)


@pytest.fixture(autouse=True)
def _story_on():
    story_app.set_enabled(True)
    yield
    story_app.set_enabled(False)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("choices", "level"), [(CALM, 22), (FIGHTING, 30)], ids=["calmo", "lutando"]
)
async def test_whole_act_by_the_buttons(database, monkeypatch, choices, level):
    character_id, sessions = await _seed(database, actor=ACTOR, level=level)
    old = ("linha", "a2_velha", "folha", "berco_contornado", "orsk_expulso")
    await _progress(sessions, character_id, 2, "done:3", old, location=NARETH_POSTO)
    async with sessions.begin() as session:
        for brazier in (BRAZIER_ID, "nareth.brazier.posto_de_nareth"):
            session.add(Brazier(character_id=character_id, brazier_id=brazier))
    story = StoryService(sessions, "ocaso", roll=lambda: 0)
    road, dungeons = RoadService(sessions, "ocaso"), DungeonService(sessions, "ocaso")
    shown = []

    async def capture(_message, screen, _images, **_kwargs):
        shown.append(screen)

    for module in ("world_handlers", "story_handlers", "dungeon_handlers"):
        monkeypatch.setattr(f"asterion.bot.{module}.present", capture)
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    dispatcher = Dispatcher()
    dispatcher.include_router(dungeon_router(dungeons, {}))
    dispatcher.include_router(story_router(story, road, {}, dungeons))
    dispatcher.include_router(
        world_router(WorldService(sessions, "ocaso"), {}, road, dungeons=dungeons, story=story)
    )
    updates = iter(range(1, 999))
    fights = 0

    def labels():
        return [b.text for row in shown[-1].keyboard.inline_keyboard for b in row]

    async def tap(label=None, data=None):
        data = data or next(
            b.callback_data
            for row in shown[-1].keyboard.inline_keyboard
            for b in row
            if b.text == label
        )
        before = len(shown)
        update = callback_update(data, update_id=next(updates), actor=ACTOR)
        await dispatcher.feed_raw_update(bot, update)
        assert len(shown) == before + 1, data
        text = shown[-1].text
        assert len(re.sub(r"<[^>]+>", "", text)) <= 1024, text
        return text

    async def scenes():
        nonlocal fights
        while True:
            title = re.search(r"<b>\S+ (.+?)</b>", shown[-1].text)
            if title and title[1] in choices and choices[title[1]] in labels():
                await tap(choices[title[1]])
            elif "👤 Solo" in labels():
                await tap("👤 Solo")
            elif "👣 Continuar" in labels():
                await tap("👣 Continuar")
            else:
                return
            view = await road.resume(ACTOR)
            if view is not None and view.kind == "combat":
                fights += 1
                await _finish(sessions, road)
                async with sessions.begin() as session:
                    character = await session.get(Character, character_id)
                    character.hp = character.max_hp
                shown.append(render_road(await road.resume(ACTOR)))
            elif (view := await dungeons.resume(ACTOR)) is not None and view.kind == "combat":
                # Como na estrada: a Vida não se acumula entre salas, ou o sorteio derrota.
                await _heal_fighter(sessions, view)
                won = await _win_current_encounter(dungeons, sessions, ACTOR, view)
                shown.append(render_dungeons(won))

    diary = await tap(data="story:diary:main")
    assert re.search(r"(\d+)/\1<", diary) and "procure por ele no Posto" in diary
    await tap(data="refuge:local")
    assert "Guardei o seu lugar" in await tap("🍞 Ansel")
    row = await _row(sessions, character_id)
    assert (row.act, row.node) == (3, "offer:1") and set(old) <= set(row.marks)
    await tap(data="refuge:local")
    assert "🍞 Ansel" not in labels()

    for mission in ("🏚️ A Vila Apagada", "📐 O Prumo Torto"):
        await tap(data="refuge:alda")
        assert "Nera" in shown[-1].text
        await tap(mission)
        await tap("✍️ Aceitar Missão")
        assert "Nera" in shown[-1].text
        diary = await tap(data="story:diary:main")
        assert re.search(r"(\d+)/\1<", diary) and mission.partition(" ")[2] in diary
        await tap(data="tdo:explore")
        await scenes()
        assert "Aventura" in shown[-1].text
        await tap(data="refuge:alda")
        assert "Nera" in shown[-1].text
        await tap(mission)
        assert "Recompensas" in await tap("✅ Concluir Missão")

    await tap("↩️ Retornar")
    await tap("🧭 Câmara do Arconte")
    await tap("✍️ Aceitar Missão")
    await tap(data="tdo:explore")
    await tap(data="adv:hub")
    await tap("🧭 Câmara do Arconte")
    assert "As Linhas" in await tap("👣 Continuar")
    await scenes()
    assert "Aventura" in shown[-1].text
    await tap(data="refuge:alda")
    assert "Nera" in shown[-1].text
    await tap("🧭 Câmara do Arconte")
    text = await tap("✅ Concluir Missão")
    assert "🟣" not in text and "Equipa no Nv." not in text
    weapon, armor, jewel, _menu = labels()
    assert jewel.startswith("💍 ")
    version = (await _row(sessions, character_id)).state_version
    await tap(weapon)
    paid = await tap("✅ Escolher Item")
    assert "495 XP" in paid and "110 Coroas" in paid
    with pytest.raises(StoryError):
        await story.take(ACTOR, version, 0)

    assert "Pão Repartido" in await tap(data="tdo:explore")
    assert (await _row(sessions, character_id)).node == "done:3"
    diary = await tap(data="story:diary:main")
    assert re.search(r"(\d+)/\1<", diary) and "Missão Atual" not in diary
    # Com o Ato 4 programado, a última página passa a ser a de antes dele.
    closed, before = (await story.diary(ACTOR))[-2:]
    assert "guardas quebrados" in " ".join(closed.narration) and before.act == 4

    assert fights == (0 if choices is CALM else 4)
    async with sessions() as session:
        items = (
            await session.scalars(
                select(EquipmentItem).where(
                    EquipmentItem.character_id == character_id,
                    EquipmentItem.source_key.like("story:3:%:item"),
                )
            )
        ).all()
        assert [(i.rarity, i.item_level, i.bound) for i in items] == [("Épico", 30, True)]
        assert await session.scalar(
            select(func.count(RewardEvent.id)).where(RewardEvent.source_id.like("story:3:%"))
        ) == 3
        milestones = (
            await session.scalars(
                select(RewardComponent.quantity)
                .join(RewardEvent, RewardEvent.id == RewardComponent.reward_event_id)
                .where(
                    RewardEvent.source_id.like("bestiary%arconte_invertido"),
                    RewardComponent.kind.in_(("xp", "bestiary_first_victory_xp")),
                )
            )
        ).all()
        assert milestones == [boss_milestone_xp(30)] == [17]
        assert await session.scalar(
            select(MaterialStack.quantity).where(
                MaterialStack.character_id == character_id, MaterialStack.material_id == CORE
            )
        ) == 1
        assert await session.scalar(
            select(Unlock.id).where(
                Unlock.character_id == character_id,
                Unlock.unlock_id == "recipe.nareth.calibracao_do_arconte",
            )
        ) or await session.scalar(
            select(RewardComponent.id).where(
                RewardComponent.item_id == "recipe.nareth.calibracao_do_arconte"
            )
        )
        assert await session.scalar(
            select(CodexEntry.id).where(
                CodexEntry.character_id == character_id,
                CodexEntry.entry_id == "codex.location.camara_do_arconte",
            )
        )
        feats = set(
            (
                await session.scalars(
                    select(Achievement.achievement_id).where(
                        Achievement.character_id == character_id
                    )
                )
            ).all()
        )
        assert "feat.nareth.a_camara_se_cala" in feats, feats


@pytest.mark.asyncio
async def test_group_victory_pays_each_player_once(database):
    actors = (ACTOR, ACTOR + 1)
    sessions, ids = await _seed_party(database, actors)
    await _make_party(sessions, actors)
    await _progress(sessions, ids[0], 3, "lair:3.2", ["a3_medida"], location=NARETH_POSTO)
    service = DungeonService(sessions, "ocaso")
    roster = await service.party_roster(actors[0], ARCONTE_LAIR_ID)
    lobby = await service.open_party_lobby(
        actors[0], ARCONTE_LAIR_ID, roster.roster_mask, roster.roster_revision
    )
    pending = await service.pending_invite(actors[1])
    latest = await service.respond_invite(actors[1], pending.invite_id, accept=True)
    for actor in actors:
        latest = await service.confirm_entry(actor, lobby.lobby_id, latest.lobby_version)
    fight = await service.resume(actors[0])
    assert fight.kind == "combat" and fight.dungeon_name == "Câmara do Arconte"
    won = await _win_together(service, sessions, actors, fight)
    assert won.kind == "completed"
    assert "Coroa Invertida" in render_dungeons(won).text
    assert (await _row(sessions, ids[0])).node == "screen:3.4"
    assert await _row(sessions, ids[1]) is None
    async with sessions() as session:
        cores = (
            await session.scalars(
                select(RewardComponent).where(RewardComponent.item_id == CORE)
            )
        ).all()
        assert len(cores) == 2
    again = await service.start_solo(actors[0], ARCONTE_LAIR_ID)
    assert again.kind == "detail" and again.reason == "gate"
