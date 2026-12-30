"""Aviso de Feito concluído no grupo da comunidade, com o retrato do jogador."""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from html import escape
from pathlib import Path
from typing import Any
from uuid import UUID

from aiogram.types import FSInputFile
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.achievement_rewards import NOTICE_TOPIC
from asterion.application.combat_names import guild_tags_of
from asterion.application.cosmetic_catalog import COSMETICS, RARITY_EMOJI
from asterion.application.outbox import OUTBOX_HANDLERS, PermanentOutboxError
from asterion.bot.achievement_notice_texts import NOTICE_LORE
from asterion.bot.creation_handlers import _player_character_image
from asterion.bot.flagelo_handlers import community_media, community_target, send_community_notice
from asterion.bot.ranking_ui import _roman
from asterion.bot.world_ui import CLASS_EMOJI
from asterion.infrastructure.db.models import Character

logger = logging.getLogger(__name__)

ACHIEVEMENT_TOPIC_ID = 441
_KINDS = {
    "title": ("Título", "🎖️"),
    "appearance": ("Aparência", "👘"),
    "frame": ("Moldura", "🖼️"),
}


def achievement_target(settings) -> tuple[int | None, int | None]:
    return community_target(
        settings, settings.community_achievements_topic_id, ACHIEVEMENT_TOPIC_ID
    )


def render_notice(
    player: str,
    achievement_id: str,
    *,
    character_class: str = "",
    guild_tag: str | None = None,
    level: int = 1,
    legacy_level: int = 0,
) -> str:
    narration = NOTICE_LORE.get(achievement_id, "")
    name = f"[{guild_tag}] {player}" if guild_tag else player
    rank = f"✨ <code>Nv. {level}</code>"
    if legacy_level:
        rank = f"🏛️ <code>Legado {_roman(legacy_level)} · Nv. {level}</code>"
    parts = [
        "🏆 <b>Conquista Desbloqueada</b>",
        f"<i>{escape(narration)}</i>",
        f"{CLASS_EMOJI.get(character_class, '👤')} <b>{escape(name)}</b>\n{rank}",
    ]
    for item in COSMETICS:
        if item.achievement_id != achievement_id:
            continue
        kind, emoji = _KINDS[item.cosmetic_type]
        # O parágrafo do prêmio é o texto que o cosmético já tem no catálogo.
        if item.description:
            story = item.description.replace("planícies", "Planícies")
            parts.append(f"<i>{escape(story)}</i>")
        lines = [f"{emoji} <b>{kind}</b> · <code>{escape(item.name)}</code>"]
        if item.rarity in RARITY_EMOJI:
            mark = RARITY_EMOJI[item.rarity]
            lines.append(f"{mark} <b>Raridade</b> · <code>{item.rarity}</code>")
        parts.append("\n".join(lines))
    return "\n\n".join(parts)


def register_achievement_notices(
    sessions: async_sessionmaker[AsyncSession],
    chat_id: int | None,
    topic_id: int | None,
    images: Callable[[], Mapping[str, str]] = dict,
):
    async def deliver(payload: Mapping[str, Any], *, bot: Any = None) -> None:
        if chat_id is None:
            logger.info("achievement notice dropped: no community chat")
            return
        async with sessions() as session:
            character = await session.get(Character, UUID(str(payload["character_id"])))
        if character is None:
            raise PermanentOutboxError("character not found")
        if bot is None:
            from asterion.bot.runtime import get_bot_runtime

            bot = get_bot_runtime().bot
        async with sessions() as session:
            tags = await guild_tags_of(session, [character.id])
        text = render_notice(
            character.name,
            str(payload["achievement_id"]),
            character_class=character.character_class,
            guild_tag=tags.get(character.id),
            level=character.level,
            legacy_level=character.legacy_level,
        )
        picture = await _player_character_image(dict(images()), character.telegram_id)
        if isinstance(picture, Path):
            media = FSInputFile(picture)
        else:
            media = await community_media(picture, str(character.id))
        await send_community_notice(bot, text, media, chat_id, topic_id)

    OUTBOX_HANDLERS[NOTICE_TOPIC] = deliver
    return deliver
