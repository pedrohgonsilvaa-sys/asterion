import re
from itertools import count
from pathlib import Path
from unittest.mock import AsyncMock
from uuid import UUID, uuid4

import pytest
from aiogram import Bot, Dispatcher
from aiogram.methods import EditMessageText, SendMessage
from aiogram.types import Chat, User
from aiogram.types import Message as TelegramMessage
from sqlalchemy import select

from asterion.application.guilds import (
    GuildApplicationView,
    GuildInviteView,
    GuildMemberView,
    GuildPage,
    GuildService,
    GuildView,
    PublicGuildView,
)
from asterion.bot.guilds_handlers import guilds_router
from asterion.bot.guilds_ui import (
    GUILD_ERROR_MESSAGES,
    error_text,
    pack,
    render_browse,
    render_guild_menu,
    render_inbox,
    render_manage,
    render_manage_members,
    render_my_applications,
    render_public_page,
    render_received_applications,
    unpack,
)
from asterion.bot.text_prompt import PromptResetMiddleware
from asterion.domain.guilds import GuildRole, Recruitment
from asterion.infrastructure.db.models import Character
from tests.test_character_surfaces_telegram import _last_screen, _message_update
from tests.test_creation_ui import callback_update
from tests.test_groups import _seed_characters


def _callbacks(screen):
    return [
        button.callback_data
        for row in screen.keyboard.inline_keyboard
        for button in row
    ]


# Fixed ids: a random uuid4 can encode to a callback that contains "AUR" by chance.
_ids = count(1)


def _uid():
    return UUID(int=next(_ids))


def _member(role, name="Alpha"):
    return GuildMemberView(
        character_id=_uid(),
        name=name,
        level=4,
        character_class="sentinela",
        role=role,
        joined_at=None,
    )


def _view(viewer_role, recruitment=Recruitment.OPEN):
    viewer = _member(viewer_role, "Alpha")
    others = [
        _member(GuildRole.OFFICER, "Bravo"),
        _member(GuildRole.MEMBER, "Cedar"),
    ]
    return GuildView(
        guild_id=_uid(),
        name="Aurora",
        tag="AUR",
        recruitment=recruitment,
        revision=0,
        member_count=3,
        capacity=5,
        over_cap=False,
        viewer_character_id=viewer.character_id,
        viewer_role=viewer_role,
        members=(viewer, *others),
    )


def _public(open_=True):
    return PublicGuildView(
        guild_id=_uid(),
        name="Aurora",
        tag="AUR",
        member_count=2,
        capacity=5,
        recruitment=Recruitment.OPEN if open_ else Recruitment.CLOSED,
        accepts_applications=open_,
    )


def test_public_page_has_the_base_description_and_recruitment():
    """Fase C3 §19 e Alterações 2 §3: descrição base, Líder, Membros e Recrutamento."""
    screen = render_public_page(_public())
    assert screen.text == (
        "🏰 <b>[AUR] Aurora</b>\n\n"
        "<i>Mais uma bandeira erguida contra as cinzas de Asterion. O que ela guarda, só os "
        "seus Membros sabem. Para descobrir, peça para entrar ou procure o Líder. Se o "
        "recrutamento estiver aberto, sua solicitação chega ao Líder e aos Oficiais, "
        "que decidem se você será aceito.</i>\n\n"
        "👥 <b>Membros</b> · <code>2/5</code>\n"
        "🚪 <b>Recrutamento</b> · <code>Aberto</code>\n"
        "🎖️ <b>Honra</b> · <code>Nível 1</code>"
    )
    labels = [b.text for row in screen.keyboard.inline_keyboard for b in row]
    assert labels == ["📨 Solicitar Entrada", "↩️ Retornar", "🏠 Menu Principal"]


def test_my_applications_show_status_and_hide_old_rejections():
    """Fase C3 §18: Status em cada inscrição; recusadas somem depois de 7 dias."""
    from datetime import UTC, datetime, timedelta

    now = datetime(2026, 12, 4, 12, tzinfo=UTC)

    def application(name, status, resolved_at=None):
        return GuildApplicationView(
            application_id=_uid(),
            guild_id=_uid(),
            guild_name=name,
            guild_tag=name[:3].upper(),
            character_id=_uid(),
            character_name="Doran",
            character_level=3,
            status=status,
            closed_by=None,
            created_at=now,
            member_count=5,
            capacity=5,
            resolved_at=resolved_at,
        )

    screen = render_my_applications(
        [
            application("Aurora", "pending"),
            application("Lobos", "rejected", now - timedelta(days=6)),
            application("Velhos", "rejected", now - timedelta(days=7)),
            application("Saidos", "cancelled", now),
        ],
        now=now,
    )
    assert "👥 <b>Membros</b> · <code>5/5</code>\n⏳ <b>Status</b> · <code>Aguardando</code>" in (
        screen.text
    )
    assert "<b>[LOB] Lobos</b>" in screen.text
    assert "❌ <b>Status</b> · <code>Recusada</code>" in screen.text
    assert "Velhos" not in screen.text and "Saidos" not in screen.text
    labels = [b.text for row in screen.keyboard.inline_keyboard for b in row]
    assert labels[-2:] == ["↩️ Retornar", "🏠 Menu Principal"]


def test_pack_roundtrip_is_compact():
    value = uuid4()
    assert len(pack(value)) == 22
    assert unpack(pack(value)) == value
    with pytest.raises(ValueError):
        unpack("curto")


def test_every_guild_error_code_has_a_portuguese_message():
    source = Path("src/asterion/application/guilds.py").read_text(encoding="utf-8")
    codes = set(re.findall(r'GuildError\("([a-z_]+)"\)', source))
    codes |= {"invalid_name", "invalid_tag"}  # raised from the domain normalisers
    assert codes <= set(GUILD_ERROR_MESSAGES)
    assert all(error_text(code).endswith(".") for code in codes)
    assert error_text("codigo_inexistente") == "Não foi possível concluir essa ação."


def test_guild_screens_use_ids_only_and_fit_telegram_limit():
    leader, officer, member = (
        _view(GuildRole.LEADER),
        _view(GuildRole.OFFICER),
        _view(GuildRole.MEMBER),
    )
    application = GuildApplicationView(
        application_id=_uid(),
        guild_id=leader.guild_id,
        guild_name="Aurora",
        guild_tag="AUR",
        character_id=_uid(),
        character_name="Doran",
        character_level=3,
        status="pending",
        closed_by=None,
        created_at=None,
    )
    invite = GuildInviteView(
        invite_id=_uid(),
        guild_id=leader.guild_id,
        guild_name="Aurora",
        guild_tag="AUR",
        invitee_character_id=_uid(),
        invitee_name="Doran",
        invitee_telegram_id=1,
        inviter_name="Alpha",
        status="pending",
    )
    screens = [
        render_guild_menu(None),
        render_manage(leader),
        render_manage(officer),
        render_guild_menu(leader),
        render_guild_menu(officer),
        render_guild_menu(member),
        render_manage_members(leader),
        render_manage_members(officer),
        render_public_page(_public()),
        render_public_page(_public(open_=False)),
        render_public_page(None),
        render_browse(GuildPage(items=(_public(),), next_after=_uid()), first=False),
        render_my_applications([application]),
        render_inbox([invite]),
        render_received_applications(leader.guild_id, [application]),
    ]
    for screen in screens:
        for callback in _callbacks(screen):
            assert len(callback.encode("utf-8")) <= 64
            assert "Aurora" not in callback and "AUR" not in callback


def test_menu_buttons_follow_the_closed_layout():
    def rows(screen):
        return [[button.text for button in row] for row in screen.keyboard.inline_keyboard]

    # §9.1: sem Guilda, sem frase "ainda não faz parte" e Convites sem contagem.
    without = render_guild_menu(None)
    assert rows(without) == [
        ["👑 Fundar", "🏰 Guildas"],
        ["📝 Inscrições", "✉️ Convites"],
        ["🏠 Menu Principal"],
    ]
    assert "ainda não faz parte" not in without.text
    assert without.text.startswith(
        "🏰 <b>Guilda</b>\n\n<i>Ninguém atravessa as Terras do Ocaso sozinho"
    )

    # §9.2: com Guilda, TAG antes do nome e botões em duas colunas.
    member = render_guild_menu(_view(GuildRole.MEMBER))
    assert "🏰 <b>[AUR] Aurora</b>" in member.text
    assert "👥 <b>Membros</b> · <code>3/5</code>" in member.text
    assert rows(member) == [
        ["👥 Gerenciar", "💰 Tesouraria"],
        ["🏗️ Obras", "⚔️ Batalha"],
        ["⚜️ Juramento", "🚩 Expedição"],
        ["🎖️ Honra", "🏪 Loja"],
        ["🏠 Menu Principal"],
    ]

    # §9.3: o Líder vê o Gerenciar completo; Oficial sem Renomear/Dissolver.
    assert rows(render_manage(_view(GuildRole.LEADER))) == [
        ["📨 Convidar", "📢 Recrutar"],
        ["📝 Inscrições", "👥 Membros"],
        ["✏️ Renomear", "🗑️ Dissolver"],
        ["↩️ Retornar"],
    ]
    officer = " ".join(" ".join(r) for r in rows(render_manage(_view(GuildRole.OFFICER))))
    assert "Renomear" not in officer and "Dissolver" not in officer

    def manage(view):
        return " ".join(
            button.callback_data
            for row in render_manage_members(view).keyboard.inline_keyboard
            for button in row
        )

    leader_actions = manage(_view(GuildRole.LEADER))
    officer_actions = manage(_view(GuildRole.OFFICER))
    assert "guild:pro:" in leader_actions and "guild:dem:" in leader_actions
    assert "guild:lead:" in leader_actions
    assert "guild:pro:" not in officer_actions and "guild:lead:" not in officer_actions
    assert "guild:leave:" in officer_actions and "guild:leave:" not in leader_actions


class _Client:
    def __init__(self, database):
        self.service = GuildService(database[1], "ocaso")
        self.dispatcher = Dispatcher(disable_fsm=True)
        self.dispatcher.callback_query.outer_middleware(PromptResetMiddleware())
        self.dispatcher.include_router(guilds_router(self.service, {}))
        self.bot = Bot("123456:local-test-token")
        self.update_id = 0
        self.ids = iter(range(5000, 6000))
        self.sent_to_others = []

        async def respond(_bot, method, **_kwargs):
            if isinstance(method, (SendMessage, EditMessageText)):
                chat_id = getattr(method, "chat_id", None)
                if isinstance(method, SendMessage) and chat_id is not None:
                    self.sent_to_others.append((chat_id, method.text))
                return TelegramMessage(
                    message_id=getattr(method, "message_id", None) or next(self.ids),
                    date=1,
                    chat=Chat(id=chat_id or 1, type="private"),
                    from_user=User(id=123456, is_bot=True, first_name="Asterion"),
                    text=method.text,
                )
            return True

        self.bot.session.make_request = AsyncMock(side_effect=respond)

    async def click(self, actor, data):
        self.update_id += 1
        await self.dispatcher.feed_raw_update(
            self.bot, callback_update(data, actor=actor, update_id=self.update_id)
        )
        return _last_screen(self.bot)

    async def say(self, actor, text, reply_prompt=None):
        self.update_id += 1
        reply = None
        if reply_prompt is not None:
            reply = {
                "message_id": 700,
                "date": 1,
                "chat": {"id": actor, "type": "private"},
                "from": {"id": 123456, "is_bot": True, "first_name": "Asterion"},
                "text": reply_prompt,
            }
        await self.dispatcher.feed_raw_update(
            self.bot,
            _message_update(text, actor=actor, update_id=self.update_id, reply_to=reply),
        )
        return _last_screen(self.bot)


def _button(screen, label):
    for row in screen.reply_markup.inline_keyboard:
        for button in row:
            if button.text == label:
                return button.callback_data
    shown = [b.text for r in screen.reply_markup.inline_keyboard for b in r]
    raise AssertionError(f"{label!r} not in {shown}")


async def _give_crowns(database, name: str, amount: int) -> None:
    async with database[1].begin() as session:
        character = await session.scalar(select(Character).where(Character.name == name))
        character.crowns = amount


@pytest.mark.asyncio
async def test_found_search_apply_approve_and_manage_flow(database):
    actors = await _seed_characters(database)
    alpha, bravo, cedar = actors["Alpha"], actors["Bravo"], actors["Cedar"]
    client = _Client(database)

    screen = await client.say(alpha, "/guilda")
    assert "👑 Fundar" in str(screen.reply_markup)
    assert "Procurar" not in str(screen.reply_markup)
    # fundação: apresentação, Nome, Acrônimo, Brasão e Confirmação, sempre na mesma tela
    screen = await client.click(alpha, "guild:found")
    assert "👑 <b>Fundar Guilda</b>" in screen.text
    assert "<code>500 Coroas</code>" in screen.text
    assert "👥 <b>Capacidade Inicial</b> · <code>5 Membros</code>" in screen.text
    assert "o custo só é descontado na confirmação" in screen.text
    screen = await client.click(alpha, _button(screen, "👑 Iniciar Fundação"))
    assert "👑 <b>Definir Nome</b>" in screen.text
    assert screen.text.endswith(
        "Envie no chat o nome da Guilda, com 3 a 16 letras, de A a Z, sem espaços, números ou "
        "acentos.</i>"
    )
    screen = await client.say(alpha, "Au")
    # Fase C3 §A: o erro do texto digitado fica no lugar do pedido ✏️.
    assert screen.text.endswith(
        "<i>O Nome da Guilda precisa ter de 3 a 16 letras, sem espaços ou números.</i>"
    )
    assert "✏️" not in screen.text
    assert await client.service.my_guild(alpha) is None
    screen = await client.say(alpha, "Aurora")
    assert "👑 <b>Definir Acrônimo</b>" in screen.text
    screen = await client.say(alpha, "aur")
    assert "👑 <b>Brasão da Guilda</b>" in screen.text
    screen = await client.click(alpha, _button(screen, "🌌"))
    assert "🌌 <b>[AUR] Aurora</b>" in screen.text
    assert "<code>500 Coroas</code>" in screen.text
    # sem saldo: nada é criado nem cobrado
    await client.click(alpha, "guild:foundok")
    assert await client.service.my_guild(alpha) is None
    await _give_crowns(database, "Alpha", 500)
    await client.click(alpha, "guild:foundok")
    guild = await client.service.my_guild(alpha)
    assert guild.symbol == "🌌" and guild.viewer_role is GuildRole.LEADER
    assert guild.viewer_crowns == 0

    # a closed Guild shows no application button on its public page
    screen = await client.click(bravo, f"guild:page:{pack(guild.guild_id)}")
    assert "Solicitar Entrada" not in str(screen.reply_markup)

    screen = await client.click(alpha, f"guild:recr:o:{pack(guild.guild_id)}")
    assert "🚪 <b>Recrutamento</b> · <code>Aberto</code>" in screen.text
    assert _button(screen, "🔴 Fechar")

    # a Guilda aberta aparece em Guildas; abre a página pública e solicita entrada
    screen = await client.click(bravo, "guild:browse:0")
    screen = await client.click(bravo, _button(screen, "🌌 Aurora"))
    assert "👑 <b>Líder</b> · <code>[AUR] Alpha</code>" in screen.text
    screen = await client.click(bravo, _button(screen, "📨 Solicitar Entrada"))
    assert "🌌 <b>[AUR] Aurora</b>" in screen.text

    # the Leader sees and accepts it
    screen = await client.click(alpha, f"guild:recv:{pack(guild.guild_id)}")
    assert "👤 <b>Bravo</b>" in screen.text
    screen = await client.click(alpha, _button(screen, "🛡️ Bravo"))
    screen = await client.click(alpha, _button(screen, "✅ Aceitar"))
    assert "Bravo" not in screen.text
    assert (await client.service.my_guild(bravo)).viewer_role is GuildRole.MEMBER

    # invite Cedar by name; Cedar accepts the single invite directly
    await client.click(alpha, f"guild:invite:{pack(guild.guild_id)}")
    screen = await client.say(alpha, "Cedar")
    assert "👤 <b>Cedar</b>" in screen.text
    await client.click(alpha, _button(screen, "📨 Convidar"))
    assert any("convidou você" in text for _chat, text in client.sent_to_others)
    screen = await client.click(cedar, "guild:inbox")
    assert "Convite para Guilda" in screen.text
    screen = await client.click(cedar, _button(screen, "✅ Aceitar"))
    assert "<code>3/5</code>" in screen.text

    # promote, demote and a guarded kick
    bravo_id = (await client.service.my_guild(bravo)).viewer_character_id
    gid = pack(guild.guild_id)
    await client.click(alpha, f"guild:pro:{gid}:{pack(bravo_id)}")
    assert (await client.service.my_guild(bravo)).viewer_role is GuildRole.OFFICER
    await client.click(alpha, f"guild:dem:{gid}:{pack(bravo_id)}")
    assert (await client.service.my_guild(bravo)).viewer_role is GuildRole.MEMBER
    screen = await client.click(alpha, f"guild:kick:{gid}:{pack(bravo_id)}")
    assert "Remover Bravo" in screen.text
    assert await client.service.my_guild(bravo) is not None  # still only a confirmation
    await client.click(alpha, f"guild:kickok:{gid}:{pack(bravo_id)}")
    assert await client.service.my_guild(bravo) is None

    # the Leader cannot leave; transfer first, then the old Leader leaves
    await client.click(alpha, f"guild:leave:{gid}")
    assert await client.service.my_guild(alpha) is not None
    cedar_id = (await client.service.my_guild(cedar)).viewer_character_id
    await client.click(alpha, f"guild:leadok:{gid}:{pack(cedar_id)}")
    assert (await client.service.my_guild(cedar)).viewer_role is GuildRole.LEADER
    await client.click(alpha, f"guild:leaveok:{gid}")
    assert await client.service.my_guild(alpha) is None


@pytest.mark.asyncio
async def test_stale_or_foreign_guild_id_is_rejected_by_the_server(database):
    actors = await _seed_characters(database)
    alpha, bravo, cedar = actors["Alpha"], actors["Bravo"], actors["Cedar"]
    client = _Client(database)
    await client.service.create_guild(alpha, "Aurora", "AUR")
    other = await client.service.create_guild(bravo, "Brasa", "BRA")
    mine = await client.service.my_guild(alpha)

    # Alpha tries to act with Brasa's id: stale, and nothing changes
    screen = await client.click(alpha, f"guild:recr:o:{pack(other.guild_id)}")
    assert "Ação Expirada" in screen.text
    assert (await client.service.my_guild(bravo)).recruitment is Recruitment.CLOSED

    # a common Member cannot reach Leader/Officer actions even with the right id
    await client.service.set_recruitment(alpha, Recruitment.OPEN)
    app = await client.service.apply(cedar, mine.guild_id)
    await client.service.approve_application(alpha, app.application_id)
    await client.click(cedar, f"guild:recr:c:{pack(mine.guild_id)}")
    assert (await client.service.my_guild(alpha)).recruitment is Recruitment.OPEN
    assert "permissão" in error_text("no_permission")

    # a malformed token does not crash the handler
    screen = await client.click(alpha, "guild:kick:xx:yy")
    assert "Ação Expirada" in screen.text
