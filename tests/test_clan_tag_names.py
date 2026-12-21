"""Tag do clã junto do nome do jogador em todas as telas (v1.84)."""

from datetime import UTC, datetime

from asterion.application.combat_names import guild_tags_of, tagged_label
from asterion.bot.guilds_ui import tagged
from asterion.infrastructure.db.models import Guild, GuildMember
from tests.test_prologue_persistence import character


def test_tagged_label_adds_the_tag_only_when_there_is_one():
    assert tagged_label("AST", "Cael") == "[AST] Cael"
    assert tagged_label(None, "Cael") == "Cael"
    assert tagged_label("", "Cael") == "Cael"


async def test_guild_tags_of_returns_only_members_of_active_guilds(database):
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
        tags = await guild_tags_of(session, [member.id, loner.id])
        assert tags == {member.id: "AST"}
        assert await guild_tags_of(session, []) == {}


def test_guild_ui_tagged_helper_matches_the_label_format():
    assert tagged("AST", "Cael") == tagged_label("AST", "Cael")
    assert tagged(None, "Cael") == "Cael"
