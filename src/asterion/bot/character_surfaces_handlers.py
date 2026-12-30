"""Telegram routes for character status, profile, Bestiary, Codex, and Feats."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.exceptions import TelegramAPIError
from aiogram.types import CallbackQuery, Message

from asterion.application.character_surfaces import (
    MAX_HISTORY_TITLE_CHARACTERS,
    MIN_HISTORY_TITLE_CHARACTERS,
    CharacterSurfacesService,
    HistoryInputResult,
)
from asterion.application.knowledge_catalog import ACHIEVEMENTS
from asterion.application.social import SocialError, SocialService
from asterion.bot.character_surfaces_ui import (
    ACHIEVEMENT_CATEGORY_BY_KEY,
    CODEX_CATEGORY_BY_KEY,
    CODEX_ENTRY_BY_KEY,
    HISTORY_SHARE_DAILY,
    history_post_text,
    render_achievement_category,
    render_achievement_claims,
    render_achievement_detail,
    render_achievement_root,
    render_attributes,
    render_bestiary_detail,
    render_bestiary_region,
    render_bestiary_root,
    render_codex_category,
    render_codex_detail,
    render_codex_region,
    render_codex_root,
    render_history,
    render_profile,
)
from asterion.bot.character_ui import render_character
from asterion.bot.creation_handlers import _caption_too_long, _screen_media, present
from asterion.bot.creation_ui import Screen
from asterion.bot.passives_ui import render_passives
from asterion.bot.text_prompt import (
    PROMPTS,
    HasPrompt,
    PendingPrompt,
    consume_reply,
    show_on_prompt,
)

# Tópico Histórias do grupo da Comunidade (mesmo padrão do PROMOTE_TOPIC_ID da loja).
STORIES_TOPIC_ID = 231


def _share_error_text(error: SocialError) -> str:
    """Texto curto e claro para o pop-up, sem código técnico."""
    if error.code == "share_cooldown" and error.available_at is not None:
        from datetime import UTC, datetime

        left = error.available_at - datetime.now(UTC)
        hours = max(1, int(left.total_seconds() // 3600) + 1)
        return f"Você divulgou há pouco. Tente de novo em cerca de {hours} hora(s)."[:200]
    if error.code == "no_story":
        return "Escreva sua História antes de divulgar."
    if error.code == "story_too_long":
        return "Sua História está longa demais para divulgar. Encurte e tente de novo."
    if error.code == "story_forbidden":
        return "Esta História não pode ser divulgada agora."
    return "Não foi possível divulgar sua história agora. Tente de novo mais tarde."
HISTORY_SHARED_POPUP = "História divulgada na Comunidade."
# Grupo da Comunidade, mesmo padrão do PROMOTE_CHAT_ID da loja.
COMMUNITY_CHAT_ID = -1003918371529
HISTORY_PROMPT_KIND = "profile:history"
# Um aviso só, quando passa de 1.200 caracteres (a História não tem mínimo: Fase C1).
HISTORY_TOO_LONG = "⚠️ Sua história passou de 1.200 caracteres. Encurte e envie de novo."
HISTORY_ERRORS = {
    HistoryInputResult.TOO_LONG: HISTORY_TOO_LONG,
    HistoryInputResult.TOO_SHORT: HISTORY_TOO_LONG,
    HistoryInputResult.FORBIDDEN: "⚠️ A História não pode ter links nem menções.",
    HistoryInputResult.EMPTY: "⚠️ A História está vazia.",
}
TITLE_ERRORS = {
    **HISTORY_ERRORS,
    HistoryInputResult.TOO_LONG: (
        f"⚠️ O título pode ter de {MIN_HISTORY_TITLE_CHARACTERS} a "
        f"{MAX_HISTORY_TITLE_CHARACTERS} caracteres."
    ),
    HistoryInputResult.TOO_SHORT: (
        f"⚠️ O título pode ter de {MIN_HISTORY_TITLE_CHARACTERS} a "
        f"{MAX_HISTORY_TITLE_CHARACTERS} caracteres."
    ),
    HistoryInputResult.FORBIDDEN: "⚠️ O título não pode ter links nem menções.",
    HistoryInputResult.EMPTY: "⚠️ O título está vazio.",
}


def _parse_base36(value: str) -> int:
    if not value or any(char not in "0123456789abcdefghijklmnopqrstuvwxyz" for char in value):
        raise ValueError("invalid version")
    return int(value, 36)


def character_surfaces_router(
    service: CharacterSurfacesService,
    images: dict[str, str],
    *,
    social: SocialService | None = None,
    community_chat_id: int | None = None,
    global_topic_id: int | None = None,
    stories_topic_id: int | None = None,
    guild_tag_of=None,
    history_test_names: str = "",
) -> Router:
    router = Router(name="character_surfaces")
    router.message.filter(F.chat.type == "private")
    router.callback_query.filter(F.message.chat.type == "private")

    async def show_profile(query: CallbackQuery, *, edit: bool = True) -> None:
        if not isinstance(query.message, Message):
            return
        view = await service.profile(query.from_user.id)
        if view is None:
            await query.answer("Personagem indisponível.", show_alert=True)
            return
        await present(query.message, render_profile(view), images, edit=edit)

    async def show_knowledge(
        query: CallbackQuery, screen: str, key: str | None = None, page: int = 0
    ) -> None:
        if not isinstance(query.message, Message):
            return
        view = await service.knowledge(query.from_user.id)
        if view is None:
            await query.answer("Personagem indisponível.", show_alert=True)
            return
        if screen == "codex":
            rendered = render_codex_root(view)
        elif screen == "category":
            rendered = render_codex_category(view, CODEX_CATEGORY_BY_KEY.get(key or "", ""))
        elif screen == "region":
            rendered = render_codex_region(view, key or "")
        elif screen == "location":
            entry_id = CODEX_ENTRY_BY_KEY.get(key or "")
            entry = next(
                (
                    entry
                    for entry in view.codex_entries
                    if entry.entry_id == entry_id and entry.location_id is not None
                ),
                None,
            )
            rendered = (
                render_codex_detail(view, entry)
                if entry is not None
                else render_codex_category(view, "regions")
            )
        elif screen == "entry":
            entry_id = CODEX_ENTRY_BY_KEY.get(key or "")
            entry = next(
                (entry for entry in view.codex_entries if entry.entry_id == entry_id),
                None,
            )
            rendered = render_codex_detail(view, entry) if entry else render_codex_root(view)
        elif screen == "bestiary":
            rendered = render_bestiary_root(view)
        elif screen == "bestiary_region":
            rendered = render_bestiary_region(view, key or "", page)
        elif screen == "creature":
            creature_key = key or ""
            record = next(
                (
                    record
                    for record in view.bestiary
                    if record.creature_id.replace("-", "_") == creature_key
                ),
                None,
            )
            rendered = (
                render_bestiary_detail(view, record) if record else render_bestiary_root(view)
            )
        elif screen == "achievements":
            rendered = render_achievement_root(view)
        elif screen == "achievement_claims":
            rendered = render_achievement_claims(view, page)
        elif screen == "achievement_category":
            rendered = render_achievement_category(
                view, ACHIEVEMENT_CATEGORY_BY_KEY.get(key or "", ""), page
            )
        elif screen == "achievement":
            try:
                achievement_id = ACHIEVEMENTS[int(key or "", 36)].achievement_id
            except (ValueError, IndexError):
                achievement_id = ""
            rendered = render_achievement_detail(view, achievement_id)
        else:
            rendered = render_codex_root(view)
        await present(query.message, rendered, images, edit=True)

    @router.callback_query(F.data == "character:root")
    async def open_character_root(query: CallbackQuery) -> None:
        await service.cancel_history_input(query.from_user.id)
        await query.answer()
        if isinstance(query.message, Message):
            view = await service.identity(query.from_user.id)
            stats = await service.attributes(query.from_user.id)
            await present(query.message, render_character(view, stats), images, edit=True)

    @router.callback_query(F.data.startswith("character:passives"))
    async def open_passives(query: CallbackQuery) -> None:
        """📜 Passivas: só leitura. As páginas editam a mesma mensagem."""
        suffix = (query.data or "")[len("character:passives"):]
        try:
            page = int(suffix.lstrip(":") or 0)
        except ValueError:
            page = 0
        view = await service.passives(query.from_user.id)
        if view is None:
            await query.answer("Personagem indisponível.", show_alert=True)
            return
        await query.answer()
        if isinstance(query.message, Message):
            await present(query.message, render_passives(view, page), images, edit=True)

    @router.callback_query(F.data == "character:attributes")
    async def open_attributes(query: CallbackQuery) -> None:
        await service.cancel_history_input(query.from_user.id)
        view = await service.attributes(query.from_user.id)
        if view is None:
            await query.answer("Personagem indisponível.", show_alert=True)
            return
        await query.answer()
        if isinstance(query.message, Message):
            await present(query.message, render_attributes(view), images, edit=True)

    @router.callback_query(F.data == "character:profile")
    async def open_profile(query: CallbackQuery) -> None:
        await service.cancel_history_input(query.from_user.id)
        await query.answer()
        await show_profile(query)

    @router.callback_query(F.data == "menu:back")
    async def leave_history_input(query: CallbackQuery) -> None:
        """🏠 Menu Principal durante a escrita: encerra a entrada e segue para o menu."""
        if await service.cancel_history_input(query.from_user.id):
            PROMPTS.close(query.from_user.id)
        raise SkipHandler()

    @router.callback_query(F.data == "profile:share")
    async def share_history(query: CallbackQuery) -> None:
        """📣 Divulgar História: Chat Global, 1 vez por dia (Fase C1)."""
        actor = query.from_user.id
        await service.cancel_history_input(actor)
        if not isinstance(query.message, Message):
            await query.answer()
            return
        view = await service.profile(actor)
        if view is None or not view.history:
            await query.answer("Personagem indisponível.", show_alert=True)
            return
        chat_id = community_chat_id if community_chat_id is not None else COMMUNITY_CHAT_ID
        if social is None:
            # Molde 29: sem tela intermediária com texto para copiar; só avisa.
            await query.answer("O Chat Global ainda não está disponível.", show_alert=True)
            return
        try:
            # Teste (beta): nomes em ASTERION_HISTORY_SHARE_TEST_NAMES ignoram o limite diário.
            test_names = {
                n.strip().casefold() for n in history_test_names.split(",") if n.strip()
            }
            exempt = view.name.casefold() in test_names
            relato = await social.share_story(actor, daily=True, exempt=exempt)
        except SocialError as error:
            if error.code == "share_daily":
                # Aviso do limite diário só no pop-up, sem mexer na tela da História.
                await query.answer(HISTORY_SHARE_DAILY, show_alert=True)
                return
            await query.answer(_share_error_text(error), show_alert=True)
            return
        # Histórias é o tópico próprio para as histórias; sem configuração, usa o 231 do grupo.
        story_topic = stories_topic_id if stories_topic_id is not None else STORIES_TOPIC_ID
        # Legenda de foto: no máximo 1024 caracteres visíveis, com a aparência atual.
        post = history_post_text(view, max_visible=1024)
        try:
            # Arte do personagem (a mesma da tela do personagem) vai como foto com a História
            # na legenda; se a História for longa demais para legenda, vai só o texto.
            picture, _, _ = await _screen_media(
                Screen(
                    post, "character", None, parse_mode="HTML", portrait_owner=query.from_user.id
                ),
                images,
                query.message.chat,
            )
            if picture is not None and not _caption_too_long(
                Screen(post, "character", None, parse_mode="HTML")
            ):
                sent = await query.bot.send_photo(
                    chat_id,
                    picture,
                    caption=post,
                    message_thread_id=story_topic,
                    parse_mode="HTML",
                )
            else:
                sent = await query.bot.send_message(
                    chat_id, post, message_thread_id=story_topic, parse_mode="HTML"
                )
        except TelegramAPIError as error:
            await social.revert_relato(relato.relato_id)
            # O pop-up aceita no máximo 200 caracteres; o motivo do Telegram vai resumido.
            reason = str(error).replace("\n", " ")[:150]
            await query.answer(f"⚠️ Não foi possível divulgar: {reason}"[:200], show_alert=True)
            return
        await social.attach_relato(relato.relato_id, chat_id, sent.message_id)
        # Sucesso vai num pop-up, sem mudar a tela da História.
        await query.answer(HISTORY_SHARED_POPUP, show_alert=True)

    @router.callback_query(F.data.startswith("profile:edit:"))
    async def edit_history(query: CallbackQuery) -> None:
        """✍️ Escrever: a própria tela entra no estado de entrada de texto (Parte IV §1)."""
        parts = (query.data or "").split(":")
        if len(parts) != 3 or not isinstance(query.message, Message):
            await query.answer("A História foi atualizada.", show_alert=True)
            return
        try:
            expected_revision = _parse_base36(parts[2])
        except ValueError:
            await query.answer("A História foi atualizada.", show_alert=True)
            await show_profile(query)
            return
        current = await service.profile(query.from_user.id)
        if current is None:
            await query.answer("Personagem indisponível.", show_alert=True)
            return
        started = current.revision == expected_revision and await service.begin_history_input(
            query.from_user.id, expected_revision, query.message.message_id
        )
        if not started:
            await query.answer("A História foi atualizada.", show_alert=True)
            await present(query.message, render_history(current), images, edit=True)
            return
        await query.answer()
        current = await service.profile(query.from_user.id) or current
        await present(query.message, render_history(current, writing=True), images, edit=True)
        PROMPTS.open(query.from_user.id, HISTORY_PROMPT_KIND, query.message)

    @router.message(F.text, HasPrompt(HISTORY_PROMPT_KIND))
    async def history_reply(message: Message, prompt: PendingPrompt) -> None:
        actor = message.from_user.id
        await consume_reply(message)
        current = await service.profile(actor)
        if current is None:
            PROMPTS.close(actor)
            return
        title_step = current.history_step == "title"
        if title_step:
            result = await service.save_history_title(actor, prompt.message_id, message.text or "")
            notice = TITLE_ERRORS.get(result)
        else:
            result = await service.save_history(actor, prompt.message_id, message.text or "")
            notice = HISTORY_ERRORS.get(result)
        view = await service.profile(actor)
        if view is None:
            PROMPTS.close(actor)
            return
        if result == HistoryInputResult.TITLE_SAVED:
            # Título aceito: a mesma tela passa a pedir a História.
            await show_on_prompt(message, prompt, render_history(view, writing=True), images)
            PROMPTS.follow(actor, prompt)
            return
        if notice is not None and title_step:
            # Título fora do limite: o Telegram só mostra pop-up por botão, e aqui foi texto
            # digitado. O aviso vai como mensagem nova; a mensagem principal não é editada.
            await message.answer(notice)
            PROMPTS.follow(actor, prompt)
            return
        if notice is not None:
            # Fica no estado de entrada, na mesma tela, com o aviso.
            await show_on_prompt(
                message, prompt, render_history(view, writing=True, notice=notice), images
            )
            PROMPTS.follow(actor, prompt)
            return
        PROMPTS.close(actor)
        await show_on_prompt(message, prompt, render_history(view), images)

    @router.message(F.text.startswith("/"))
    async def pass_commands(message: Message) -> None:
        if message.from_user is not None:
            await service.cancel_history_input(message.from_user.id)
        raise SkipHandler()

    @router.callback_query(F.data == "knowledge:codex")
    async def open_codex(query: CallbackQuery) -> None:
        await service.cancel_history_input(query.from_user.id)
        await query.answer()
        await show_knowledge(query, "codex")

    @router.callback_query(F.data.startswith("kb:"))
    async def knowledge_navigation(query: CallbackQuery) -> None:
        await service.cancel_history_input(query.from_user.id)
        parts = (query.data or "").split(":")
        if len(parts) == 2 and parts[1] == "cd":
            await query.answer()
            await show_knowledge(query, "codex")
            return
        if len(parts) == 2 and parts[1] == "b":
            await query.answer()
            await show_knowledge(query, "bestiary")
            return
        if len(parts) == 2 and parts[1] == "a":
            await query.answer()
            await show_knowledge(query, "achievements")
            return
        if len(parts) == 4 and parts[1] == "br" and parts[3].isdecimal():
            await query.answer()
            await show_knowledge(query, "bestiary_region", parts[2], int(parts[3]))
            return
        if len(parts) == 4 and parts[1] == "ac" and parts[3].isdecimal():
            await query.answer()
            await show_knowledge(query, "achievement_category", parts[2], int(parts[3]))
            return
        if len(parts) == 3 and parts[1] == "cm" and parts[2].isdecimal():
            await query.answer()
            await show_knowledge(query, "achievement_claims", page=int(parts[2]))
            return
        if len(parts) == 3 and parts[1] == "cl":
            try:
                achievement_id = ACHIEVEMENTS[int(parts[2], 36)].achievement_id
            except (ValueError, IndexError):
                achievement_id = ""
            done = await service.claim_achievement(query.from_user.id, achievement_id)
            await query.answer("Feito concluído!" if done else "A tela foi atualizada.")
            await show_knowledge(query, "achievement", parts[2])
            return
        if len(parts) != 3:
            await query.answer("A tela foi atualizada.")
            await show_knowledge(query, "codex")
            return
        action, key = parts[1], parts[2]
        route = {
            "c": ("category",),
            "r": ("region",),
            "l": ("location",),
            "e": ("entry",),
            "br": ("bestiary_region",),
            "be": ("creature",),
            "ac": ("achievement_category",),
            "ae": ("achievement",),
        }
        if action not in route:
            await query.answer("A tela foi atualizada.")
            await show_knowledge(query, "codex")
            return
        screen = route[action][0]
        await query.answer()
        await show_knowledge(query, screen, key)

    return router
