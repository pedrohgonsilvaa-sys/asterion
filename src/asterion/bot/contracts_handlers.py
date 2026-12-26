"""Adaptador Telegram dos Contratos Regionais (Documento B)."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.contracts import ContractError, ContractService
from asterion.bot.contracts_ui import (
    ABANDONED_TEXT,
    CLAIMED_TEXT,
    error_text,
    render_board,
    render_contract,
    render_detail,
    render_mine,
)
from asterion.bot.creation_handlers import present
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import unpack


def contracts_router(service: ContractService, images: dict[str, str]) -> Router:
    router = Router(name="contracts")

    async def show(query: CallbackQuery, screen: Screen) -> None:
        if isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)

    async def handle(query: CallbackQuery, actor: int, parts: list[str]) -> str | None:
        action = parts[1]
        if action in {"root", "b"}:
            await show(query, render_board(await service.board(actor)))
            return None
        if action == "m":
            await show(query, render_mine(await service.mine(actor)))
            return None
        instance_id, version = unpack(parts[2]), int(parts[3])
        if action == "d":
            view = await service.get(actor, instance_id)
            if view.version != version:
                raise ContractError("stale")
            await show(query, render_detail(view))
        elif action == "a":
            view = await service.accept(actor, instance_id, version)
            await show(query, render_contract(view))
        elif action == "o":
            await show(query, render_contract(await service.get(actor, instance_id)))
        elif action == "c":
            view = await service.claim(actor, instance_id, version)
            await show(query, render_contract(view))
            return CLAIMED_TEXT
        elif action in {"x", "z"}:  # "z" era a confirmação; botões antigos ainda valem
            await service.abandon(actor, instance_id, version)
            await show(query, render_board(await service.board(actor)))
            return ABANDONED_TEXT
        else:
            raise ValueError(action)
        return None

    @router.callback_query(F.data.startswith("ctr:"))
    async def contracts(query: CallbackQuery):
        try:
            notice = await handle(query, query.from_user.id, (query.data or "").split(":"))
        except ContractError as exc:
            await query.answer(error_text(exc.code), show_alert=True)
            return
        except (IndexError, KeyError, ValueError):
            await query.answer(error_text("stale"), show_alert=True)
            return
        await query.answer(notice)

    return router
