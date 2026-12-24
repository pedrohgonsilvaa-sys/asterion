"""Telegram routes for the Treinador de Armas."""

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.weapon_proficiency import WeaponTrainerService
from asterion.application.world import actor_region_key
from asterion.bot.creation_handlers import present
from asterion.bot.creation_ui import Screen
from asterion.bot.region_npcs import localize
from asterion.bot.weapon_trainer_ui import (
    REJECTION_TEXT,
    render_weapon_family,
    render_weapon_trainer,
)
from asterion.domain.weapon_proficiency import ProficiencyFamily, parse_family


def weapon_trainer_router(service: WeaponTrainerService, images: dict[str, str]) -> Router:
    router = Router(name="weapon_trainer")
    router.callback_query.filter(F.message.chat.type == "private")

    async def show(query: CallbackQuery, screen: Screen) -> None:
        """Tela de treino com o treinador da Região em que o jogador está."""
        region_key = await actor_region_key(
            service.sessions, service.server_id, query.from_user.id
        )
        await present(query.message, localize(screen, region_key), images, edit=True)

    @router.callback_query(F.data == "wpt:root")
    async def trainer_root(query: CallbackQuery):
        await query.answer()
        view = await service.view(query.from_user.id)
        if view is None or not isinstance(query.message, Message):
            return
        await show(query, render_weapon_trainer(view))

    async def family_screen(query: CallbackQuery, family, notice: str | None = None):
        view = await service.view(query.from_user.id)
        if view is None or not isinstance(query.message, Message):
            return
        # Fase C2: toda família abre; a que a Classe não aprende mostra a recusa de Darian.
        if family is None:
            await show(query, render_weapon_trainer(view))
            return
        await show(query, render_weapon_family(view, family, notice))

    @router.callback_query(F.data.startswith("wpt:c:"))
    async def trainer_family(query: CallbackQuery):
        await query.answer()
        await family_screen(query, parse_family(query.data.removeprefix("wpt:c:")))

    @router.callback_query(F.data == "wpt:shield")
    async def trainer_shield(query: CallbackQuery):
        await query.answer()
        await family_screen(query, ProficiencyFamily.SHIELD)

    @router.callback_query(F.data.startswith("wpt:ok:"))
    async def trainer_learn(query: CallbackQuery):
        outcome = await service.learn(query.from_user.id, query.data.removeprefix("wpt:ok:"))
        if outcome is None or not isinstance(query.message, Message):
            await query.answer()
            return
        family = parse_family(query.data.removeprefix("wpt:ok:"))
        # Recusa: só o popup (show_alert). Sem aviso embaixo da tela.
        if outcome.learned or outcome.already_owned:
            await query.answer()
        else:
            await query.answer(REJECTION_TEXT[outcome.reason], show_alert=True)
        if family is None:
            await show(query, render_weapon_trainer(outcome.view))
            return
        await show(query, render_weapon_family(outcome.view, family))

    return router
