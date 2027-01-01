"""História em 6 atos: o Ato 1 inteiro pelos botões, da Alda ao convite do Ansel."""

import re
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import func, select

from asterion.application import story as story_app
from asterion.application.dungeons import DungeonService
from asterion.application.road import REFUGE, RoadService
from asterion.application.story import StoryService
from asterion.application.world import BRAZIER_ID, WorldService
from asterion.bot.dungeon_handlers import dungeon_router
from asterion.bot.dungeon_ui import render_dungeons
from asterion.bot.road_ui import render_road
from asterion.bot.story_handlers import story_router
from asterion.bot.world_handlers import world_router
from asterion.domain.regional_equipment import (
    MISSION_TEMPLATES,
)
from asterion.domain.story_rewards import usable_weapons
from asterion.domain.weapon_proficiency import ProficiencyFamily
from asterion.infrastructure.db.models import (
    Brazier,
    Character,
    CharacterArmorProficiency,
    CharacterWeaponProficiency,
    EquipmentItem,
    RewardEvent,
    StoryProgress,
    WorldState,
)
from tests.test_creation_ui import callback_update
from tests.test_masmorras_v1 import _win_current_encounter
from tests.test_story_act1 import ACTOR, _finish
from tests.test_tdo_crypt import _seed

PEACEFUL = {
    "As Pedras": "🔎 Contar as Marcas",
    "O Sobrevivente": "🧣 Perguntar por Joel",
    "A Volta": "🪨 Cortar pelas Pedras",
    "O Sulco": "⏳ Esperar a Ronda",
    "A Porta": "👂 Escutar a Porta",
    "Joel": "📄 Abrir a Folha",
    "A Linha": "🦶 Parar na Linha",
    "A Decisão": "🔒 Fechar a Porta",
}
VIOLENT = {
    "As Pedras": "🖐️ Tocar a Marca",
    "O Sobrevivente": "🧼 Limpar as Mãos",
    "A Volta": "🛤️ Seguir a Estrada",
    "O Sulco": "🪨 Atirar uma Pedra",
    "A Porta": "🔪 Cortar a Corda",
    "Joel": "🧥 Carregar Joel",
    "A Linha": "🧣 Dizer um Nome",
    "A Decisão": "🏮 Ouvir Tessa",
}


@pytest.fixture(autouse=True)
def _story_on():
    story_app.set_enabled(True)
    yield
    story_app.set_enabled(False)


@pytest.mark.asyncio
@pytest.mark.parametrize("choices", [PEACEFUL, VIOLENT], ids=["calmo", "violento"])
async def test_whole_act_by_the_buttons(database, monkeypatch, choices):
    character_id, sessions = await _seed(database, actor=ACTOR, level=20)
    async with sessions.begin() as session:
        (await session.get(WorldState, character_id)).location = REFUGE
        session.add(Brazier(character_id=character_id, brazier_id=BRAZIER_ID))
        session.add(
            CharacterWeaponProficiency(
                character_id=character_id, family="proficiency.swords", ordinal=1,
                source="initial", cost_crowns=0,
            )
        )
        session.add(
            CharacterArmorProficiency(
                character_id=character_id, armor_class="pesada", cost_crowns=0
            )
        )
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

    async def tap(label=None, data=None, count=1):
        data = data or next(
            b.callback_data
            for row in shown[-1].keyboard.inline_keyboard
            for b in row
            if b.text == label
        )
        before = len(shown)
        update = callback_update(data, update_id=next(updates), actor=ACTOR)
        await dispatcher.feed_raw_update(bot, update)
        assert len(shown) == before + count, data
        text = shown[-1].text
        assert len(re.sub(r"<[^>]+>", "", text)) <= 1024, text
        return text

    async def scenes():
        """Segue as cenas pelos botões, lutando quando for preciso, até acabar a parte de fora."""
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
            elif (await dungeons.resume(ACTOR)) is not None:
                view = await dungeons.resume(ACTOR)
                if view.kind == "combat":
                    won = await _win_current_encounter(dungeons, sessions, ACTOR, view)
                    shown.append(render_dungeons(won))

    assert "em branco" in await tap(data="story:diary:main")
    for mission in ("🖐️ Mãos na Fuligem", "🤐 A Patrulha sem Voz"):
        await tap(data="refuge:alda")
        await tap(mission)
        await tap("✍️ Aceitar Missão")
        assert mission.partition(" ")[2] in await tap(data="story:diary:main")
        await tap(data="tdo:explore")
        await scenes()
        assert "Aventura" in shown[-1].text
        await tap(data="refuge:alda")
        assert "Alda, a Guardiã" in shown[-1].text
        await tap(mission)
        assert "Recompensas" in await tap("✅ Concluir Missão")

    await tap("↩️ Retornar")
    await tap("🌇 Câmara do Poente")
    await tap("✍️ Aceitar Missão")
    await tap(data="tdo:explore")
    await tap("👣 Continuar")
    await scenes()
    assert "Aventura" in shown[-1].text
    await tap(data="refuge:alda")
    assert "Alda, a Guardiã" in shown[-1].text
    await tap("🌇 Câmara do Poente")
    text = await tap("✅ Concluir Missão")
    assert "Três coisas esperam" in text and "🟣" not in text and "XP" not in text
    weapon, armor, jewel, menu = labels()
    # Só espadas (a proficiência dele) e armadura pesada (a classe de armadura dele).
    swords = usable_weapons("vigia", "sentinela", frozenset({ProficiencyFamily.SWORDS}))
    assert weapon.removeprefix("⚔️ ") in {template.display_name for template in swords}
    heavy = {t.display_name for t in MISSION_TEMPLATES["vigia"]
             if getattr(t, "armor_class", None) == "pesada"}
    assert armor.removeprefix("🛡️ ") in heavy
    jewels = {t.display_name for t in MISSION_TEMPLATES["vigia"]
              if getattr(t, "slot", None) == "Acessório"}
    assert jewel.removeprefix("💍 ") in jewels
    assert menu == "🏠 Menu Principal"
    detail = await tap(armor)
    assert "Raridade" in detail and "Vinculado" in detail and "🔄 Trocar" not in labels()
    # Sair no meio não perde nada: a escolha continua esperando na Alda.
    await tap("↩️ Retornar")
    assert labels() == [weapon, armor, jewel, menu]
    await tap(data="refuge:alda")
    await tap("🌇 Câmara do Poente")
    await tap(weapon)
    paid = await tap("✅ Escolher Item")
    assert "225 XP" in paid and "50 Coroas" in paid
    assert f"🟣 <code>{weapon.removeprefix('⚔️ ')}</code>" in paid
    await tap("↩️ Retornar")
    assert "🌇 Câmara do Poente" not in labels()

    assert "Metade do Pão" in await tap(data="tdo:explore")
    diary = await tap(data="story:diary:main")
    # O Diário abre em "Antes da Vigília" (Ato 2); o Ato 1 concluído fica na página anterior.
    assert re.search(r"(\d+)/\1<", diary) and "Missão Atual" not in diary and "Antes" not in diary
    assert "procure por ele perto do braseiro" in diary
    diary = await tap("◀️ Anterior")
    assert "Missão Atual" not in diary and "Guardem a porta" in diary

    assert fights == (0 if choices is PEACEFUL else 6)
    async with sessions() as session:
        items = (
            await session.scalars(
                select(EquipmentItem).where(
                    EquipmentItem.character_id == character_id,
                    EquipmentItem.source_key.like("story:1:%:item"),
                )
            )
        ).all()
        assert [(i.rarity, i.item_level, i.bound) for i in items] == [("Épico", 10, True)]
        assert items[0].item_name == weapon.removeprefix("⚔️ ")
        paid_missions = await session.scalar(
            select(func.count(RewardEvent.id)).where(RewardEvent.source_id.like("story:1:%"))
        )
        assert paid_missions == 3
        row = await session.get(StoryProgress, character_id)
        assert row.node == "done:3" and row.offers is None


@pytest.mark.asyncio
async def test_double_tap_on_choose_delivers_one_item(database):
    character_id, sessions = await _seed(database, actor=ACTOR, level=10)
    from datetime import UTC, datetime

    async with sessions.begin() as session:
        (await session.get(WorldState, character_id)).location = REFUGE
        session.add(
            StoryProgress(
                character_id=character_id, act=1, node="report:3", marks=[],
                updated_at=datetime.now(UTC),
            )
        )
    story = StoryService(sessions, "ocaso")
    offer = await story.deliver(ACTOR, 0)
    names = [item.name for item in offer.items]
    assert len(names) == 3
    assert [i.name for i in (await story.talk(ACTOR)).items] == names
    await story.take(ACTOR, offer.version, 1)
    with pytest.raises(story_app.StoryError):
        await story.take(ACTOR, offer.version, 2)
    async with sessions() as session:
        count = await session.scalar(
            select(func.count(EquipmentItem.id)).where(EquipmentItem.character_id == character_id)
        )
        assert count == 1
