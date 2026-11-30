"""Nome exibido no combate 1x1: [TAG] Nome com clã, Nome sem clã."""

from datetime import UTC, datetime

from asterion.application.combat_names import combat_display_name
from asterion.infrastructure.db.models import Guild, GuildMember
from tests.test_prologue_persistence import character


async def test_display_name_has_the_clan_tag_only_when_the_character_has_a_clan(database):
    member = await character(database, 1)
    loner = await character(database, 2)
    async with database[1].begin() as session:
        guild = Guild(server_id="ocaso", name="Aurora", tag="AST")
        session.add(guild)
        await session.flush()
        now = datetime.now(UTC)
        session.add(
            GuildMember(
                character_id=member.id,
                guild_id=guild.id,
                role="member",
                joined_at=now,
                role_since=now,
            )
        )
    async with database[1]() as session:
        assert await combat_display_name(session, member) == f"[AST] {member.name}"
        assert await combat_display_name(session, loner) == loner.name
