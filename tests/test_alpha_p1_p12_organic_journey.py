"""Focused public-flow coverage supporting the long organic P1–P12 journey."""

from __future__ import annotations

import os

import pytest
from sqlalchemy import select

from asterion.application.equipment import EquipmentService
from asterion.application.talents import TalentService
from asterion.application.weapon_metadata import (
    equipped_weapon_compatibility_tags,
    resolve_equipment_weapon,
)
from asterion.infrastructure.db.models import (
    Character,
    EquipmentItem,
)


def _message_update(text: str, *, actor: int, update_id: int) -> dict:
    return {
        "update_id": update_id,
        "message": {
            "message_id": update_id,
            "date": 1,
            "from": {"id": actor, "is_bot": False, "first_name": "Player"},
            "chat": {"id": actor, "type": "private"},
            "text": text,
            "entities": [{"type": "bot_command", "offset": 0, "length": 6}]
            if text == "/start"
            else [],
        },
    }


def _callback_update(data: str, *, actor: int, update_id: int) -> dict:
    return {
        "update_id": update_id,
        "callback_query": {
            "id": str(update_id),
            "from": {"id": actor, "is_bot": False, "first_name": "Player"},
            "chat_instance": "alpha-a1-test",
            "data": data,
            "message": {
                "message_id": update_id,
                "date": 1,
                "from": {"id": 123456, "is_bot": True, "first_name": "Asterion"},
                "chat": {"id": actor, "type": "private"},
                "text": "Asterion",
            },
        },
    }




@pytest.mark.skipif(
    os.getenv("ASTERION_RUN_ALPHA_P1_P12_ORGANIC_JOURNEY") != "1",
    reason="jornada orgânica longa; habilite ASTERION_RUN_ALPHA_P1_P12_ORGANIC_JOURNEY=1",
)
@pytest.mark.asyncio
async def test_alpha_p1_p12_organic_journey_long(database, monkeypatch):
    """Reuse the proven public campaign driver with weapon-aware legal prep."""
    import tests.test_vde_full_playthrough as vde_journey
    equip_best = vde_journey._equip_best_available_combat_gear
    resume = vde_journey.VDEMissionService.resume

    async def equip_best_with_melee_fallback(sessions, actor):
        changed = await equip_best(sessions, actor)
        async with sessions() as session:
            character = await session.scalar(
                select(Character).where(
                    Character.telegram_id == actor,
                    Character.server_id == "ocaso",
                )
            )
            assert character is not None
            tags = await equipped_weapon_compatibility_tags(session, character.id)
            if "weapon.compat.melee" in tags:
                return changed
            candidates = []
            for item in await session.scalars(
                select(EquipmentItem).where(EquipmentItem.character_id == character.id)
            ):
                if item.slot != "Principal" or item.item_level > character.level:
                    continue
                definition = await resolve_equipment_weapon(session, item)
                if (
                    definition is not None
                    and "weapon.compat.melee" in definition.compatibility_tags
                ):
                    candidates.append((item.item_level, str(item.id), item.id, item.item_name))
            assert candidates, "A jornada deve possuir arma corpo a corpo obtida legitimamente."
            _level, _item_key, item_id, item_name = max(candidates)
            version = character.combat_configuration_version

        result = await EquipmentService(sessions, "ocaso").equip_item(
            actor,
            item_id,
            expected_configuration_version=version,
        )
        assert result is not None and result.changed
        return (*changed, ("Principal", item_name, "compatível com as Artes ativas"))

    async def resume_p12_with_public_talents(self, actor, quest_id):
        result = await resume(self, actor, quest_id)
        if (
            quest_id != vde_journey.P12_ID
            or result is None
            or result.status != "active"
        ):
            return result
        talents = TalentService(self.sessions, self.server_id)
        current = await talents.view(actor)
        assert current is not None and current.level >= 20
        for talent_id in (
            "talent.sentinela.ponta_revidada",
            "talent.sentinela.guarda_preparada",
        ):
            if current.available_points == 0 or talent_id in {
                choice.talent_id for choice in current.choices
            }:
                continue
            mutation = await talents.acquire(
                actor,
                talent_id,
                current.combat_configuration_version,
            )
            assert mutation is not None and mutation.changed
            current = mutation.view
        return result

    monkeypatch.setattr(
        vde_journey,
        "_equip_best_available_combat_gear",
        equip_best_with_melee_fallback,
    )
    monkeypatch.setattr(
        vde_journey.VDEMissionService,
        "resume",
        resume_p12_with_public_talents,
    )
    await vde_journey.test_vde_full_playthrough_from_fresh_tdo_exit(database, monkeypatch)
