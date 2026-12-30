"""Itens exclusivos dos atos e prêmios das Secundárias."""

import re
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from sqlalchemy import select

from asterion.application import side_missions as side_app
from asterion.application import story as story_app
from asterion.application.side_missions import SideMissionService
from asterion.bot.side_ui import render_side
from asterion.bot.story_ui import render_story, render_story_item
from asterion.domain import side_missions as side
from asterion.domain.equipment_special import special_label
from asterion.domain.item_descriptions import equipment_description
from asterion.domain.mission_effects import EFFECT_TEXT, active_mission_effects, mission_effect_of
from asterion.domain.professions import equipment_profession
from asterion.domain.region_hubs import REGION_HUBS
from asterion.domain.regional_equipment import (
    CONTENT_TEMPLATES,
    MISSION_TEMPLATES,
    REGIONAL_TEMPLATES,
    armor_class_of,
)
from asterion.domain.story_rewards import act_reward_items, side_reward_item
from asterion.domain.weapon_proficiency import (
    CLASS_WEAPON_WHITELIST,
    IDENTITY_FAMILY,
    WeaponIdentity,
    weapon_identity_for_type,
)
from asterion.infrastructure.db.models import (
    ConsumableStack,
    EquipmentItem,
    SideMissionProgress,
    StoryProgress,
    WorldState,
)
from tests.test_story_act1 import ACTOR, _start


@pytest.fixture(autouse=True)
def _missions_on():
    side_app.set_enabled(True)
    story_app.set_enabled(True)
    yield
    side_app.set_enabled(False)
    story_app.set_enabled(False)


def _visible(screen) -> int:
    return len(re.sub(r"<[^>]+>", "", screen.text))


@pytest.mark.parametrize("act", range(1, 7))
@pytest.mark.parametrize("character_class", sorted(CLASS_WEAPON_WHITELIST))
def test_act_items_are_usable_epic_and_share_the_effect(act, character_class):
    for family in {IDENTITY_FAMILY[i] for i in CLASS_WEAPON_WHITELIST[character_class]}:
        for seed in range(4):
            items = act_reward_items(
                f"t:{seed}", act, character_class, frozenset({family}), frozenset({"leve"})
            )
            weapon, armor, jewel = items
            assert {(i["rarity"], i["item_level"], i["bound"]) for i in items} == {
                ("Épico", 10 * act, True)
            }
            assert len({mission_effect_of(i) for i in items}) == 1
            identity = weapon_identity_for_type(weapon["weapon_type_id"])
            assert identity in CLASS_WEAPON_WHITELIST[character_class]
            assert identity is not WeaponIdentity.SHIELD
            assert armor_class_of(slot=armor["slot"], template_id=armor["template_id"]) == "leve"
            assert jewel["slot"] == ("Acessório" if act % 2 else "Artefato")
            assert special_label(jewel) == EFFECT_TEXT[mission_effect_of(jewel)]


def test_effects_of_different_pieces_add_up():
    pieces = [SimpleNamespace(mission_effect=effect) for effect in (*EFFECT_TEXT, None)]
    assert active_mission_effects(pieces) == tuple(sorted(EFFECT_TEXT))
    assert active_mission_effects(pieces[:1] * 2) == (next(iter(EFFECT_TEXT)),)


def test_the_six_sets_are_complete_and_leak_nowhere():
    elsewhere = {t.display_name for t in REGIONAL_TEMPLATES} | {
        t.display_name for rows in CONTENT_TEMPLATES.values() for t in rows
    }
    assert {f"missao:{key}" for key in MISSION_TEMPLATES} == set(EFFECT_TEXT)
    for rows in MISSION_TEMPLATES.values():
        assert len(rows) == 42
        for template in rows:
            assert template.display_name not in elsewhere
            assert equipment_description(template.display_name, template.template_id)
            assert equipment_profession(template.display_name, template.template_id)


def test_side_item_is_a_bound_rare_of_the_region():
    seen = set()
    for seed in range(60):
        item = side_reward_item(
            f"s:{seed}", 3, "nareth", "sentinela", frozenset(), frozenset({"pesada"})
        )
        assert (item["rarity"], item["item_level"], item["bound"]) == ("Raro", 30, True)
        assert item["item_name"].endswith("de Nareth")
        assert mission_effect_of(item) is None
        seen.add(item["slot"])
    assert "Secundária" not in seen and len(seen) > 4


@pytest.mark.asyncio
@pytest.mark.parametrize("mission", ["S1.1", "S1.2", "S1.3"])
async def test_side_missions_pay_potion_or_rare(database, mission):
    character_id, sessions, _story, _road = await _start(database)
    service = SideMissionService(sessions, "ocaso")
    marks = [scene[0]["mark"] for scene in side.catalog()[mission]["scenes"].values()]
    async with sessions.begin() as session:
        before = await session.scalar(
            select(ConsumableStack.quantity).where(
                ConsumableStack.character_id == character_id,
                ConsumableStack.consumable_id == side.potion(mission).id,
            )
        )
        session.add(
            SideMissionProgress(
                character_id=character_id, mission_id=mission, node="report", choices=marks,
                state_version=1, updated_at=datetime.now(UTC),
            )
        )
        if mission.endswith("3"):
            session.add(
                StoryProgress(
                    character_id=character_id, act=1, node="done:3", updated_at=datetime.now(UTC)
                )
            )
    view = await service.deliver(ACTOR, mission, 1)
    text = render_side(view).text
    async with sessions() as session:
        after = await session.scalar(
            select(ConsumableStack.quantity).where(
                ConsumableStack.character_id == character_id,
                ConsumableStack.consumable_id == side.potion(mission).id,
            )
        )
        items = (
            await session.scalars(
                select(EquipmentItem).where(
                    EquipmentItem.source_key == f"side:{mission}:{character_id}"
                )
            )
        ).all()
    if mission.endswith("3"):
        assert [(i.rarity, i.item_level, i.bound) for i in items] == [("Raro", 10, True)]
        assert view.item == ("Raro", items[0].item_name) and items[0].item_name in text
        assert (after or 0) == (before or 0)
    else:
        assert not items and after == (before or 0) + 1
        assert "Poção de Cura" in text


@pytest.mark.asyncio
@pytest.mark.parametrize("act", range(1, 7))
async def test_choice_at_the_end_of_every_act(database, act):
    character_id, sessions, service, _road = await _start(database, level=1)
    region = tuple(REGION_HUBS)[act - 1]
    async with sessions.begin() as session:
        (await session.get(WorldState, character_id)).location = REGION_HUBS[region].hub
        session.add(
            StoryProgress(
                character_id=character_id, act=act, node="report:3", marks=[],
                updated_at=datetime.now(UTC),
            )
        )
    offer = await service.deliver(ACTOR, 0)
    drawn = render_story(offer)
    # Os itens ficam só nos botões; o texto fecha com a fala do líder.
    assert "🌟" not in drawn.text and "🟣" not in drawn.text and "\n\n— " in drawn.text
    assert _visible(drawn) <= 1024
    labels = [row[0].text for row in drawn.keyboard.inline_keyboard[:3]]
    assert all(item.name in label for item, label in zip(offer.items, labels, strict=True))
    one = await service.reward_item(ACTOR, offer.version, 2)
    detail = render_story_item(one, 2)
    effect = detail.text.index(f"🌟 {one.items[0].special_line}\n")
    assert detail.text.rindex("🗡️", 0, effect) < effect < detail.text.index("📈")
    assert "Só vale 1" not in detail.text and _visible(detail) <= 1024
    assert "Equipa no Nv." not in detail.text
    await service.take(ACTOR, offer.version, 2)
    async with sessions() as session:
        item = await session.scalar(
            select(EquipmentItem).where(
                EquipmentItem.source_key == f"story:{act}:{character_id}:item"
            )
        )
    assert item.item_name == offer.items[2].name and item.bound
    assert mission_effect_of(item.payload) in EFFECT_TEXT
