"""Nome do jogador exibido nas telas: ``[TAG] Nome`` com clã, ``Nome`` sem clã."""

from collections.abc import Iterable
from uuid import UUID

from sqlalchemy import select

from asterion.infrastructure.db.models import Guild, GuildMember


async def guild_tag_of(session, character_id: UUID) -> str | None:
    """Tag do clã ativo do personagem, ou None quando ele não tem clã."""
    return await session.scalar(
        select(Guild.tag)
        .join(GuildMember, GuildMember.guild_id == Guild.id)
        .where(GuildMember.character_id == character_id, Guild.status == "active")
    )


async def guild_tags_of(session, character_ids: Iterable[UUID]) -> dict[UUID, str]:
    """Tags dos clãs ativos de vários personagens, de uma vez só."""
    ids = list(character_ids)
    if not ids:
        return {}
    rows = await session.execute(
        select(GuildMember.character_id, Guild.tag)
        .join(Guild, Guild.id == GuildMember.guild_id)
        .where(GuildMember.character_id.in_(ids), Guild.status == "active")
    )
    return dict(rows.all())


def tagged_label(tag: str | None, name: str) -> str:
    """``[TAG] Nome`` quando há clã; ``Nome`` quando não há."""
    return f"[{tag}] {name}" if tag else name


async def combat_display_name(session, character) -> str:
    return tagged_label(await guild_tag_of(session, character.id), character.name)
