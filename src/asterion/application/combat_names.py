"""Nome do jogador exibido no combate 1x1: ``[TAG] Nome`` com clã, ``Nome`` sem clã."""

from sqlalchemy import select

from asterion.infrastructure.db.models import Guild, GuildMember


async def combat_display_name(session, character) -> str:
    tag = await session.scalar(
        select(Guild.tag)
        .join(GuildMember, GuildMember.guild_id == Guild.id)
        .where(GuildMember.character_id == character.id, Guild.status == "active")
    )
    return f"[{tag}] {character.name}" if tag else character.name
