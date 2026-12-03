"""Alda architecture case: individual narrative state survives a cooperative fight.

The three Alda choices are test-only flags, not canonical P2 content. They prove
that each character keeps a personal consequence while the same NPC exists for
all of them, and that a helper in a host's fight inherits nothing narrative.
"""


from sqlalchemy import select

from asterion.application.narrative_identity import (
    resolve_character_scene,
)
from asterion.domain.narrative_identity import (
    NarrativeBeat,
    NarrativeCondition,
    NarrativeLine,
    NarrativeOption,
    NarrativeScene,
)
from asterion.infrastructure.db.models import Character

HANDED = "test.alda.entregar"
HELPED = "test.alda.ajudar"
ABANDONED = "test.alda.abandonar"
IDENTITY = {
    0: ("remanescente", "sentinela", HANDED),
    1: ("velado", "vigia", HELPED),
    2: ("cinereo", "oraculo", ABANDONED),
}


def _flag_line(flag, line_id):
    return NarrativeLine(
        line_id, line_id, NarrativeCondition(required_flags=frozenset({flag})), priority=10
    )


SCENES = {
    "test.alda.reunion": NarrativeScene(
        scene_id="test.alda.reunion",
        beats=(
            NarrativeBeat(
                "memory",
                (
                    NarrativeLine("memory.common", "memory.common"),
                    _flag_line(HANDED, "memory.handed"),
                    _flag_line(HELPED, "memory.helped"),
                    _flag_line(ABANDONED, "memory.abandoned"),
                ),
            ),
            NarrativeBeat(
                "recognition",
                (
                    NarrativeLine("recognition.common", "recognition.common"),
                    NarrativeLine(
                        "recognition.velado",
                        "recognition.velado",
                        NarrativeCondition(races=frozenset({"velado"})),
                    ),
                    NarrativeLine(
                        "recognition.oraculo",
                        "recognition.oraculo",
                        NarrativeCondition(classes=frozenset({"oraculo"})),
                    ),
                ),
            ),
        ),
        options=(
            NarrativeOption("ask", "ask"),
            NarrativeOption(
                "watch_signal",
                "watch_signal",
                NarrativeCondition(race_classes=frozenset({("velado", "vigia")})),
            ),
        ),
    )
}


async def _characters(database, actors):
    async with database[1]() as session:
        rows = (
            await session.scalars(select(Character).where(Character.telegram_id.in_(actors)))
        ).all()
        return {row.telegram_id: row.id for row in rows}


async def _resolved(database, character_id):
    async with database[1]() as session:
        scene = await resolve_character_scene(
            session, character_id, "test.alda.reunion", scenes=SCENES
        )
    return (
        tuple(line.line_id for line in scene.lines),
        tuple(option.option_id for option in scene.options),
    )




async def _p2_offer_for(database, actor, race, klass):
    from tests.test_p2_integration import _seed as seed_p2

    character_id, service = await seed_p2(database, actor)
    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        character.race = race
        character.character_class = klass
    return character_id, service

