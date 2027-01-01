"""Telegram routes for Classificação (auditoria visual, Fase C3 §24)."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.pvp import PvpError, PvpService
from asterion.application.ranking import RankingService
from asterion.bot.creation_handlers import present
from asterion.bot.ranking_ui import (
    render_class_picker,
    render_craft_board,
    render_craft_picker,
    render_dungeon_board,
    render_elo_board,
    render_flagelo_board,
    render_guild_board,
    render_kills_board,
    render_level_board,
    render_race_picker,
    render_ranking_root,
)
from asterion.domain.creation import CLASSES, RACES
from asterion.domain.professions import PROFESSION_IDS


def _page(value: str | None) -> int:
    return int(value) if value and value.isdecimal() else 0


def ranking_router(
    service: RankingService, pvp: PvpService, images: dict[str, str]
) -> Router:
    router = Router(name="ranking")
    router.callback_query.filter(F.message.chat.type == "private")

    async def show(query: CallbackQuery, screen) -> None:
        await query.answer()
        if isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data.startswith("rk:"))
    async def ranking(query: CallbackQuery) -> None:
        parts = (query.data or "").split(":")[1:]
        actor = query.from_user.id
        kind = parts[0] if parts else "root"
        if kind == "lv":
            page = _page(parts[1] if len(parts) > 1 else None)
            view = await service.level_board(actor, page=page)
            await show(query, render_level_board(view))
        elif kind == "c" and len(parts) > 1 and parts[1] in CLASSES:
            page = _page(parts[2] if len(parts) > 2 else None)
            view = await service.level_board(actor, page=page, character_class=parts[1])
            await show(query, render_level_board(view, character_class=parts[1]))
        elif kind == "c":
            await show(query, render_class_picker())
        elif kind == "r" and len(parts) > 1 and parts[1] in RACES:
            page = _page(parts[2] if len(parts) > 2 else None)
            view = await service.level_board(actor, page=page, race=parts[1])
            await show(query, render_level_board(view, race=parts[1]))
        elif kind == "r":
            await show(query, render_race_picker())
        elif kind == "o" and len(parts) > 1 and parts[1] in PROFESSION_IDS:
            page = _page(parts[2] if len(parts) > 2 else None)
            view = await service.craft_board(actor, parts[1], page=page)
            await show(query, render_craft_board(view, parts[1]))
        elif kind == "o":
            await show(query, render_craft_picker())
        elif kind == "a":
            page = _page(parts[1] if len(parts) > 1 else None)
            await show(query, render_kills_board(await service.kills_board(actor, page=page)))
        elif kind == "g":
            page = _page(parts[1] if len(parts) > 1 else None)
            await show(query, render_guild_board(await service.guild_board(actor, page=page)))
        elif kind == "m":
            page = _page(parts[1] if len(parts) > 1 else None)
            view = await service.dungeon_board(actor, page=page)
            await show(query, render_dungeon_board(view))
        elif kind == "f":
            page = _page(parts[1] if len(parts) > 1 else None)
            view = await service.flagelo_board(actor, page=page)
            await show(query, render_flagelo_board(view))
        elif kind == "e":
            try:
                view = await pvp.ranking(actor, page=_page(parts[1] if len(parts) > 1 else None))
            except PvpError:
                await query.answer("Personagem indisponível.", show_alert=True)
                return
            await show(query, render_elo_board(view))
        else:
            await show(query, render_ranking_root())

    return router
