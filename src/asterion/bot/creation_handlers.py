"""aiogram adapters. Identity is always from Telegram's authenticated sender."""

import html
import logging
import re
from collections.abc import Awaitable, Callable
from pathlib import Path

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery,
    Chat,
    FSInputFile,
    InlineKeyboardButton,
    InputMediaPhoto,
    Message,
    Update,
)
from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import insert

from asterion.application.class_trials import ClassTrialService
from asterion.application.creation import CreationService
from asterion.application.dungeons import DungeonService
from asterion.application.prologue import PrologueService
from asterion.application.road import RoadService
from asterion.application.tdo_explore import TdoExploreService
from asterion.application.world import WorldService
from asterion.bot.asset_catalog import (
    PREVIOUS_IMAGE_KEY,
    character_key,
    npc_key_from_text,
)
from asterion.bot.benefits_ui import render_community
from asterion.bot.class_trial_ui import render_class_trial_view
from asterion.bot.combat_ui import render_combat
from asterion.bot.creation_ui import CreationCallback, Screen, render
from asterion.bot.dungeon_ui import render_dungeons
from asterion.bot.frame_art import framed_portrait
from asterion.bot.media import VISUAL_BY_COSMETIC, assets_root, resolve_asset_file
from asterion.bot.refuge_hud import RefugeHudLoader
from asterion.bot.world_ui import render_adventure, render_refuge_dashboard, render_world
from asterion.domain.creation import PROLOGUE
from asterion.domain.region_hubs import HUB_LABELS
from asterion.domain.visuals import visual_art_key
from asterion.infrastructure.db.models import TelegramMediaCache
from asterion.infrastructure.db.session import SessionFactory

logger = logging.getLogger(__name__)


# Telegram returns a stable file_id after the first upload. Reusing it avoids
# uploading the same local variant again on every callback while keeping the
# random selection among the configured variants.
_PHOTO_FILE_IDS: dict[str, str] = {}
_PHOTO_CACHE_LOOKED_UP: set[str] = set()
# ``file_unique_id`` of each local asset already shown. The ``file_id`` of the same
# picture can differ between messages; comparing only ``file_id`` made every combat
# click swap the whole photo (edit_media) instead of the caption, so the image
# reloaded and the message flickered.
_PHOTO_UNIQUE_IDS: dict[str, str] = {}


def _remember_unique(cache_key: str | None, shown) -> None:
    photos = getattr(shown, "photo", None)
    if cache_key and isinstance(photos, list | tuple) and photos:
        unique = getattr(photos[-1], "file_unique_id", None)
        if isinstance(unique, str) and unique:
            _PHOTO_UNIQUE_IDS[cache_key] = unique


def _shows_same_photo(message: Message, media, cache_key: str | None) -> bool:
    photos = getattr(message, "photo", None)
    if not photos:
        return False
    current = photos[-1]
    if isinstance(media, str) and current.file_id == media:
        return True
    unique = _PHOTO_UNIQUE_IDS.get(cache_key) if cache_key else None
    return unique is not None and getattr(current, "file_unique_id", None) == unique

# Looks up (race, gender, class) of the player's character; set once at startup.
CharacterArtLookup = Callable[[int], Awaitable[tuple[str, str | None, str] | None]]
_character_art_lookup: CharacterArtLookup | None = None
# Cosméticos escolhidos pelo jogador (tipo -> id), para aparência e moldura; set at startup.
CosmeticChoiceLookup = Callable[[int], Awaitable[dict[str, str]]]
_cosmetic_choice_lookup: CosmeticChoiceLookup | None = None


def set_character_art_lookup(lookup: CharacterArtLookup | None) -> None:
    global _character_art_lookup
    _character_art_lookup = lookup


def set_cosmetic_choice_lookup(lookup: CosmeticChoiceLookup | None) -> None:
    global _cosmetic_choice_lookup
    _cosmetic_choice_lookup = lookup


async def player_art_identity(telegram_id: int) -> tuple[str, str, str] | None:
    """(race, gender, class) of the player's character, when it has a gender."""
    if _character_art_lookup is None:
        return None
    try:
        found = await _character_art_lookup(telegram_id)
    except Exception:
        return None
    if found is None or found[1] is None:
        return None
    return found[0], found[1], found[2]


async def _player_cosmetic_choices(telegram_id: int) -> dict[str, str]:
    if _cosmetic_choice_lookup is None:
        return {}
    try:
        return await _cosmetic_choice_lookup(telegram_id)
    except Exception:
        logger.warning("cosmetic choices unavailable for portrait", exc_info=True)
        return {}


async def _player_character_image(
    images: dict[str, str], telegram_id: int, frame_preview: str | None = None
) -> str | Path | None:
    """Arte do próprio personagem; com moldura, devolve o caminho da imagem já desenhada.

    ``frame_preview`` (tela de seleção de molduras) mostra essa moldura no lugar da equipada.
    """
    identity = await player_art_identity(telegram_id)
    if identity is None:
        return None
    race, gender, character_class = identity
    chosen = await _player_cosmetic_choices(telegram_id)
    # Aparência escolhida: a arte desse personagem. Sem arte, cai no retrato da raça/classe.
    visual = VISUAL_BY_COSMETIC.get(chosen.get("appearance", ""))
    skin = (
        images.get(visual_art_key(visual.visual_id, race, gender, character_class))
        if visual
        else None
    )
    exact = images.get(character_key(race, gender, character_class))
    if skin or exact:
        base = skin or exact
    else:
        # Audited fallback: only the class-neutral race+gender portrait. Never another
        # class's art; with no portrait at all the screen goes out without a picture.
        logger.warning(
            "no exact art for %s/%s/%s; using the class-neutral race portrait",
            race,
            gender,
            character_class,
        )
        base = images.get(character_key(race, gender))
    frame = frame_preview or chosen.get("frame")
    if frame and base and base.startswith("file:"):
        source = resolve_asset_file(base)
        drawn = framed_portrait(source, frame, assets_root()) if source else None
        if drawn is not None:
            return drawn
    return base


def _asset_cache_key(path) -> str:
    try:
        return path.relative_to(assets_root()).as_posix()
    except ValueError:
        return str(path)


def _asset_fingerprint(path) -> str:
    stat = path.stat()
    return f"{stat.st_size}:{stat.st_mtime_ns}"


async def _load_persisted_file_id(path) -> str | None:
    """Load one cold-path file id; warm requests remain memory-only."""
    memory_key = str(path)
    if memory_key in _PHOTO_CACHE_LOOKED_UP:
        return None
    _PHOTO_CACHE_LOOKED_UP.add(memory_key)
    try:
        async with SessionFactory() as session:
            return await session.scalar(
                select(TelegramMediaCache.file_id).where(
                    TelegramMediaCache.asset_key == _asset_cache_key(path),
                    TelegramMediaCache.fingerprint == _asset_fingerprint(path),
                )
            )
    except Exception:  # noqa: BLE001 - media cache must never block a response
        logger.debug("could not load Telegram media cache", exc_info=True)
        return None


async def warm_photo_file_ids() -> None:
    """Warm valid persisted media ids once before polling starts."""
    try:
        async with SessionFactory() as session:
            rows = (
                await session.execute(
                    select(
                        TelegramMediaCache.asset_key,
                        TelegramMediaCache.fingerprint,
                        TelegramMediaCache.file_id,
                    )
                )
            ).all()
        root = assets_root()
        for asset_key, fingerprint, file_id in rows:
            path = (root / asset_key).resolve()
            try:
                path.relative_to(root)
            except ValueError:
                continue
            if not path.is_file() or _asset_fingerprint(path) != fingerprint:
                continue
            memory_key = str(path)
            _PHOTO_FILE_IDS[memory_key] = file_id
            _PHOTO_CACHE_LOOKED_UP.add(memory_key)
    except Exception:  # noqa: BLE001 - warmup must never block bot startup
        logger.debug("could not warm Telegram media cache", exc_info=True)


async def _persist_file_id(path, file_id: str) -> None:
    try:
        async with SessionFactory.begin() as session:
            statement = insert(TelegramMediaCache).values(
                asset_key=_asset_cache_key(path),
                fingerprint=_asset_fingerprint(path),
                file_id=file_id,
            )
            await session.execute(
                statement.on_conflict_do_update(
                    index_elements=[TelegramMediaCache.asset_key],
                    set_={
                        "fingerprint": statement.excluded.fingerprint,
                        "file_id": statement.excluded.file_id,
                        "updated_at": func.now(),
                    },
                )
            )
    except Exception:  # noqa: BLE001 - media cache must never block a response
        logger.debug("could not persist Telegram media cache", exc_info=True)


async def _forget_file_id(path) -> None:
    memory_key = str(path)
    _PHOTO_FILE_IDS.pop(memory_key, None)
    _PHOTO_CACHE_LOOKED_UP.discard(memory_key)
    try:
        async with SessionFactory.begin() as session:
            await session.execute(
                delete(TelegramMediaCache).where(
                    TelegramMediaCache.asset_key == _asset_cache_key(path)
                )
            )
    except Exception:  # noqa: BLE001 - media cache must never block a response
        logger.debug("could not invalidate Telegram media cache", exc_info=True)


def unavailable_media(exc: TelegramBadRequest) -> bool:
    return any(
        fragment in exc.message.lower()
        for fragment in (
            "wrong file identifier",
            "wrong remote file identifier",
            "file_id_invalid",
        )
    )


def _sent_message_id(sent) -> int | None:
    # aiogram returns the sent Message; test doubles may return True instead.
    return getattr(sent, "message_id", None)


async def _screen_media(screen: Screen, images: dict[str, str], chat: Chat):
    npc = npc_key_from_text(screen.text)
    image = (
        (npc and images.get(npc))
        or images.get(screen.image_key)
        or images.get(PREVIOUS_IMAGE_KEY.get(screen.image_key, ""))
        or (screen.fallback_image_key and images.get(screen.fallback_image_key))
    )
    framed: Path | None = None
    owner = screen.portrait_owner
    if owner is None and chat.type == "private":
        owner = chat.id
    if screen.image_key == "character" and owner is not None:
        # Retrato do próprio jogador: a aparência escolhida e a moldura por cima.
        picked = await _player_character_image(images, owner, screen.frame_preview)
        if isinstance(picked, Path):
            framed = picked
        else:
            image = picked or image
    elif screen.frame_preview and image and image.startswith("file:"):
        # Outra arte de personagem (perfil, aparência): a moldura pedida pela tela por cima.
        source = resolve_asset_file(image)
        framed = (
            framed_portrait(source, screen.frame_preview, assets_root()) if source else None
        )
    if framed is not None:
        media, cache_key = await _local_file_media(framed)
        return media, cache_key, framed
    cache_key: str | None = None
    path = None
    if image and image.startswith("file:"):
        # A live combat keeps one picture for the whole activity: without a seed every
        # re-render drew a new random variant and swapped the photo on each action.
        activity = screen.timer.partition(":")[2] if screen.timer else ""
        seed = screen.media_seed or (f"activity:{activity}" if activity else None)
        path = resolve_asset_file(
            image,
            selection_key=f"{seed}:{screen.image_key}" if seed else None,
            variant=screen.media_variant,
        )
        media, cache_key = await _local_file_media(path) if path else (None, None)
    else:
        media = image
    return media, cache_key, path


async def _local_file_media(path: Path):
    """Telegram file id (memória, banco) ou o arquivo local, para enviar ``path``."""
    cache_key = str(path)
    media = _PHOTO_FILE_IDS.get(cache_key)
    if media is None:
        media = await _load_persisted_file_id(path)
        if media:
            _PHOTO_FILE_IDS[cache_key] = media
    if media is None:
        media = FSInputFile(path)
    return media, cache_key


def _caption_too_long(screen: Screen) -> bool:
    """A legenda de foto vale até 1024 caracteres visíveis (sem contar as marcas HTML)."""
    visible = screen.text
    if screen.parse_mode and screen.parse_mode.upper() == "HTML":
        visible = html.unescape(re.sub(r"<[^>]+>", "", visible))
    return len(visible) > 1024


async def present(
    message: Message, screen: Screen, images: dict[str, str], *, edit=False
) -> int | None:
    """Show ``screen`` and return the id of the Telegram message that now shows it.

    A timed combat screen also (re)starts its live turn countdown on that message.
    """
    from asterion.bot.combat_timer import SKIPPED, on_present, ticker

    chat = getattr(message, "chat", None)
    current_id = getattr(message, "message_id", None)
    if edit and chat is not None and current_id is not None and (
        screen.timer or ticker.tracks(chat.id, current_id)
    ):
        # Live combat message: this edit and the countdown share one ordered writer,
        # so a stale countdown read can never overwrite the action's newer render.
        message_id = await ticker.write(
            chat.id,
            current_id,
            ticker.begin(),
            screen,
            lambda: _present(message, screen, images, edit=edit),
            force=True,
        )
        if message_id is SKIPPED:
            message_id = current_id
    else:
        message_id = await _present(message, screen, images, edit=edit)
        if screen.timer and chat is not None and message_id is not None:
            ticker.seed(chat.id, message_id, screen)
    on_present(message, message_id, screen)
    return message_id


async def _present(
    message: Message, screen: Screen, images: dict[str, str], *, edit=False
) -> int | None:
    media, cache_key, path = await _screen_media(screen, images, message.chat)
    if media and _caption_too_long(screen):
        # v2.0: o Telegram recusa legenda de foto acima de 1024 caracteres; a tela longa
        # (ex.: Passivas) vai como texto, sem a foto, em vez de falhar ao abrir.
        media = None
    if edit:
        try:
            if media:
                if _shows_same_photo(message, media, cache_key):
                    # Mesma imagem: troca só legenda e botões (uma edição, sem recarregar
                    # a foto).
                    _remember_unique(cache_key, message)
                    await message.edit_caption(
                        caption=screen.text,
                        reply_markup=screen.keyboard,
                        parse_mode=screen.parse_mode,
                    )
                    return message.message_id
                edited = await message.edit_media(
                    InputMediaPhoto(media=media, caption=screen.text, parse_mode=screen.parse_mode),
                    reply_markup=screen.keyboard,
                )
                _remember_unique(cache_key, edited)
                if cache_key and isinstance(media, FSInputFile) and edited.photo:
                    file_id = edited.photo[-1].file_id
                    _PHOTO_FILE_IDS[cache_key] = file_id
                    await _persist_file_id(path, file_id)
                return message.message_id
            if not message.photo:
                await message.edit_text(
                    screen.text,
                    reply_markup=screen.keyboard,
                    parse_mode=screen.parse_mode,
                )
                return message.message_id
            if not _caption_too_long(screen):
                # Decisão do autor 2026-11-29: a navegação edita a própria mensagem. Tela
                # sem imagem sobre uma mensagem com foto mantém a foto e troca a legenda.
                await message.edit_caption(
                    caption=screen.text,
                    reply_markup=screen.keyboard,
                    parse_mode=screen.parse_mode,
                )
                return message.message_id
        except TelegramBadRequest as exc:
            reason = exc.message.lower()
            if "message is not modified" in reason:
                return message.message_id
            if media and unavailable_media(exc):
                if cache_key and path and isinstance(media, str):
                    await _forget_file_id(path)
                    media = FSInputFile(path)
                    try:
                        edited = await message.edit_media(
                            InputMediaPhoto(
                                media=media,
                                caption=screen.text,
                                parse_mode=screen.parse_mode,
                            ),
                            reply_markup=screen.keyboard,
                        )
                        if edited.photo:
                            file_id = edited.photo[-1].file_id
                            _PHOTO_FILE_IDS[cache_key] = file_id
                            await _persist_file_id(path, file_id)
                        return message.message_id
                    except TelegramBadRequest as retry_exc:
                        if not unavailable_media(retry_exc):
                            raise
                media = None
            elif not any(
                fragment in reason
                for fragment in (
                    "message to edit not found",
                    "message can't be edited",
                    # Atalho do botão azul: a mensagem é do jogador, a tela sai como nova.
                    "message media can't be edited",
                    "message_id_invalid",
                    "there is no media in the message to edit",
                )
            ):
                raise
    # A missing/deleted/uneditable message cannot invalidate committed game state.
    if media:
        try:
            sent = await message.answer_photo(
                media,
                caption=screen.text,
                reply_markup=screen.keyboard,
                parse_mode=screen.parse_mode,
            )
            _remember_unique(cache_key, sent)
            if cache_key and isinstance(media, FSInputFile) and sent.photo:
                file_id = sent.photo[-1].file_id
                _PHOTO_FILE_IDS[cache_key] = file_id
                await _persist_file_id(path, file_id)
            return _sent_message_id(sent)
        except TelegramBadRequest as exc:
            if not unavailable_media(exc):
                raise
            if cache_key and path and isinstance(media, str):
                await _forget_file_id(path)
                try:
                    sent = await message.answer_photo(
                        FSInputFile(path),
                        caption=screen.text,
                        reply_markup=screen.keyboard,
                        parse_mode=screen.parse_mode,
                    )
                    if sent.photo:
                        file_id = sent.photo[-1].file_id
                        _PHOTO_FILE_IDS[cache_key] = file_id
                        await _persist_file_id(path, file_id)
                    return _sent_message_id(sent)
                except TelegramBadRequest as retry_exc:
                    if not unavailable_media(retry_exc):
                        raise
    sent = await message.answer(
        screen.text, reply_markup=screen.keyboard, parse_mode=screen.parse_mode
    )
    return _sent_message_id(sent)


async def edit_screen(
    message: Message, message_id: int, screen: Screen, images: dict[str, str]
) -> bool:
    """Edit an existing creation screen in place (photo caption included).

    Returns False when that message can no longer be edited; the caller then
    sends the screen as a new message, as ``present`` does.
    """
    media, cache_key, path = await _screen_media(screen, images, message.chat)
    chat_id = message.chat.id
    bot = message.bot
    try:
        if media is None:
            try:
                await bot.edit_message_text(
                    screen.text,
                    chat_id=chat_id,
                    message_id=message_id,
                    reply_markup=screen.keyboard,
                    parse_mode=screen.parse_mode,
                )
            except TelegramBadRequest as exc:
                # Mensagem com foto (tela anterior com arte): troca só a legenda e a foto fica.
                # Sem isso a tela seguinte virava mensagem nova, sem asset.
                if "there is no text in the message" not in exc.message.lower():
                    raise
                if len(screen.text) > 1024:
                    raise
                await bot.edit_message_caption(
                    caption=screen.text,
                    chat_id=chat_id,
                    message_id=message_id,
                    reply_markup=screen.keyboard,
                    parse_mode=screen.parse_mode,
                )
            return True
        try:
            edited = await bot.edit_message_media(
                media=InputMediaPhoto(
                    media=media, caption=screen.text, parse_mode=screen.parse_mode
                ),
                chat_id=chat_id,
                message_id=message_id,
                reply_markup=screen.keyboard,
            )
        except TelegramBadRequest as exc:
            if not (unavailable_media(exc) and cache_key and path and isinstance(media, str)):
                raise
            await _forget_file_id(path)
            edited = await bot.edit_message_media(
                media=InputMediaPhoto(
                    media=FSInputFile(path), caption=screen.text, parse_mode=screen.parse_mode
                ),
                chat_id=chat_id,
                message_id=message_id,
                reply_markup=screen.keyboard,
            )
        if cache_key and isinstance(media, FSInputFile) and getattr(edited, "photo", None):
            file_id = edited.photo[-1].file_id
            _PHOTO_FILE_IDS[cache_key] = file_id
            await _persist_file_id(path, file_id)
        return True
    except TelegramBadRequest as exc:
        reason = exc.message.lower()
        if "message is not modified" in reason:
            return True
        if any(
            fragment in reason
            for fragment in (
                "message to edit not found",
                "message can't be edited",
                # Atalho do botão azul: a mensagem é do jogador, a tela sai como nova.
                "message media can't be edited",
                "message_id_invalid",
                "there is no text in the message",
            )
        ):
            return False
        raise




def creation_router(
    service: CreationService,
    images: dict[str, str],
    prologue: PrologueService | None = None,
    world: WorldService | None = None,
    road: RoadService | None = None,
    class_trials: ClassTrialService | None = None,
    dungeons: DungeonService | None = None,
    tdo_explore: TdoExploreService | None = None,
    refuge_hud: RefugeHudLoader | None = None,
    community_url: str | None = None,
    instagram_url: str | None = None,
) -> Router:
    router = Router(name="character_creation")
    router.message.filter(F.chat.type == "private")
    router.callback_query.filter(F.message.chat.type == "private")

    async def tdo_refuge_screen(actor, world_view):
        if (
            world_view is None
            or world_view.location not in HUB_LABELS
        ):
            return None
        return await main_menu_dashboard(actor, world_view)

    async def main_menu_dashboard(actor, world_view):
        road_view = await road.resume(actor) if road is not None else None
        dungeon_view = await dungeons.known(actor) if dungeons is not None else None
        remaining = await tdo_explore.remaining(actor) if tdo_explore is not None else None
        routes = road_view.route_destinations if road_view is not None else ()
        return render_refuge_dashboard(
            world_view,
            route_destinations=routes,
            explore_remaining=len(remaining) if remaining is not None else None,
            can_hunt=bool(routes),
            known_dungeons=bool(dungeon_view and dungeon_view.known_dungeons),
            hud=await refuge_hud(actor) if refuge_hud is not None else None,
        )

    async def current_screen(actor, state, *, world_fallback: bool = True):
        dungeon_view = await dungeons.resume(actor) if dungeons is not None else None
        if dungeon_view is not None:
            return render_dungeons(dungeon_view)
        trial_view = (
            await class_trials.resume(actor) if class_trials is not None else None
        )
        if trial_view is not None and trial_view.kind == "active":
            return await render_class_trial_view(class_trials, actor, trial_view)
        road_view = None
        if road is not None:
            road_view = await road.resume(actor)
            if road_view is not None and road_view.location in HUB_LABELS:
                world_view = await world.resume(actor) if world is not None else None
                refuge_screen = await tdo_refuge_screen(actor, world_view)
                if refuge_screen is not None:
                    return refuge_screen
            if (
                not world_fallback
                and road_view is not None
                and road_view.kind in {"exploration", "hunt_victory", "hunt_defeat"}
            ):
                # /start com um resultado já encerrado (Vitória, Derrota ou evento do
                # Desbravar) abre o Menu Principal, não a tela de resultado. O resultado
                # continua pendente e é confirmado nos botões da própria tela.
                road_view = None
            if road_view is not None and (
                road_view.kind in {"combat", "exploration", "hunt_victory", "hunt_defeat"}
                or road_view.kind.startswith("pvpve_")
            ):
                from asterion.bot.road_ui import render_road

                return render_road(road_view)
        if road_view is not None:
            from asterion.bot.road_ui import render_road

            return render_road(road_view)
        if world is not None and world_fallback:
            world_view = await world.resume(actor)
            if world_view is not None:
                return await tdo_refuge_screen(actor, world_view) or render_world(world_view)
        if prologue is not None:
            view = await prologue.resume(actor)
            # /start only resumes a fight still in progress; a settled victory is not replayed.
            if view is not None and (world_fallback or view.combat.result is None):
                if world is not None and world_fallback:
                    world_view = await world.resume(actor)
                    if world_view is not None:
                        return render_world(world_view)
                return render_combat(view)
        if not world_fallback:
            return None
        return render(state)

    async def remember(actor: int, state, message_id: int | None) -> None:
        # Persist which message shows the draft's screen, but only when it changed.
        if message_id is not None and message_id != state.screen_message_id:
            await service.remember_screen(actor, state.id, message_id)

    @router.message(CommandStart())
    async def start(message: Message):
        if message.from_user:
            actor = message.from_user.id
            state = await service.start(actor)
            if await service.has_character(actor):
                # Finished character: /start resumes only real activities (combat, dungeon,
                # expedition...). Otherwise it shows the Menu Principal, never "Local Atual".
                screen = await current_screen(actor, state, world_fallback=False)
                if screen is None and state.step == PROLOGUE:
                    # Prologue not entered yet: keep its "Seguir pela Estrada" screen.
                    screen = render(state)
                if screen is None:
                    world_view = await world.resume(actor) if world is not None else None
                    screen = await main_menu_dashboard(actor, world_view) if world_view else None
                    screen = screen or render_adventure()
                message_id = await present(message, screen, images)
            else:
                message_id = await present(message, await current_screen(actor, state), images)
            await remember(actor, state, message_id)

    @router.callback_query(F.data.startswith("cc:"))
    async def callback(query: CallbackQuery):
        if not isinstance(query.message, Message):
            await query.answer()
            return
        try:
            data = CreationCallback.unpack(query.data or "")
            draft_id = data.draft_id
        except (ValueError, TypeError):
            await query.answer()
            return
        actor = query.from_user.id
        if data.action in ("community", "backintro"):
            # Só mostra a tela: o rascunho do personagem não muda.
            state = await service.resume(actor)
            await query.answer()
            if state is None or getattr(state, "step", None) != "intro" or state.id != draft_id:
                return
            screen = (
                render_community(
                    community_url,
                    instagram=instagram_url,
                    back=[
                        InlineKeyboardButton(
                            text="↩️ Retornar",
                            callback_data=CreationCallback(
                                draft=state.id.hex, version=state.version, action="backintro"
                            ).pack(),
                        )
                    ],
                )
                if data.action == "community"
                else render(state)
            )
            await present(query.message, screen, images, edit=True)
            return
        state = await service.callback(actor, draft_id, data.version, data.action)
        await query.answer()
        if state is not None:
            message_id = await present(
                query.message, await current_screen(actor, state), images, edit=True
            )
            await remember(actor, state, message_id)

    @router.message(F.text, ~F.text.startswith("/"))
    async def name(message: Message, event_update: Update):
        if message.from_user:
            actor = message.from_user.id
            state = await service.name(actor, message.text or "", event_update.update_id)
            screen = await current_screen(actor, state)
            # Unavailable name: edit the Nome screen already in the chat. If that
            # message is gone, fall through and show the screen as a new message.
            if (
                state.step == "name"
                and state.error == "unavailable"
                and state.screen_message_id is not None
                and await edit_screen(message, state.screen_message_id, screen, images)
            ):
                return
            message_id = await present(message, screen, images)
            await remember(actor, state, message_id)

    return router
