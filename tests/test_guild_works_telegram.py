"""Telegram screens for Treasury, Obras, Rename and Dissolution; activity middleware."""

from types import SimpleNamespace

import pytest
from sqlalchemy import select, update

from asterion.application.guilds import GuildProjectView
from asterion.bot.guild_activity import GuildActivityMiddleware
from asterion.bot.guilds_ui import (
    pack,
    parse_crowns,
    render_dissolve,
    render_obra,
    render_obras,
    render_treasury,
)
from asterion.domain.guilds import GuildRole, ProjectKind
from asterion.infrastructure.db.models import Character, ConquestWallet
from tests.test_groups import _seed_characters
from tests.test_guilds_telegram import _button, _callbacks, _Client, _uid, _view


def _with(view, **changes):
    fields = {name: getattr(view, name) for name in view.__dataclass_fields__}
    fields.update(changes)
    return type(view)(**fields)


def _project(kind=ProjectKind.LODGING, status="funding"):
    return GuildProjectView(
        project_id=_uid(),
        kind=kind,
        level=1,
        status=status,
        cost=20_000,
        funded=5_000,
        completes_at=None,
    )


def test_amount_parsing():
    assert parse_crowns("20000") == 20_000
    assert parse_crowns(" 20.000 ") == 20_000
    for bad in ("", "-5", "20,5", "dez", "1" * 13):
        assert parse_crowns(bad) is None


def test_treasury_obras_and_dissolve_screens_follow_the_closed_layout():
    leader = _with(_view(GuildRole.LEADER), treasury_crowns=40_000)
    treasury = render_treasury(leader)
    assert treasury.text.startswith("💰 <b>Tesouraria</b>\n\n<i>")
    assert "Saldo" not in treasury.text  # o saldo fica só no menu principal da Guilda
    assert treasury.text.startswith("💰 <b>Tesouraria</b>")
    assert "🪎 <b>Recursos Depositados:</b>\n\n🪙 <code>40.000 Coroas</code>" in treasury.text
    assert [[b.text for b in r] for r in treasury.keyboard.inline_keyboard] == [
        ["🪙 Depositar Coroas"],
        ["🧱 Depositar Material"],
        ["📜 Histórico"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    obras = render_obras(leader)
    # v1.71: a lista de Obras mostra só o nome e o nível (em monoespaçado), sem Custo.
    assert "🏠 <b>Alojamentos</b>\n📊 <code>Nível 0</code>" in obras.text
    assert "Custo" not in obras.text
    assert "Vagas" not in obras.text
    assert [[b.text for b in r] for r in obras.keyboard.inline_keyboard] == [
        ["🏠 Alojamentos"],
        ["⚒️ Forja"],
        ["🔥 Altar do Véu"],
        ["💰 Tesouraria"],
        ["📚 Arquivo do Véu"],
        ["🏹 Posto dos Caçadores"],
        ["⚔️ Salão de Guerra"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    lodging = render_obra(leader, ProjectKind.LODGING)
    assert "📊 <b>Nível</b> · <code>0 ➞ 1</code>" in lodging.text
    assert "👥 <b>Vagas</b> · <code>5 ➞ 7</code>" in lodging.text
    assert "📜 <b>Recursos Necessários:</b>\n\n🪙 <b>Coroas</b>" in lodging.text
    # O saldo da Tesouraria aparece sempre, contra o custo da Obra.
    assert "🪙 <b>Coroas</b> · <code>40.000/200</code>" in lodging.text
    assert "⏱️ <b>Tempo</b> · <code>6h</code>" in lodging.text
    # A quantia só é pedida depois de tocar em Doar Coroas.
    # Líder vê Aprimorar; membro comum não (ver o fluxo abaixo).
    assert [[b.text for b in r] for r in lodging.keyboard.inline_keyboard] == [
        ["🪙 Doar Coroas"],
        ["🔨 Aprimorar"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    assert "envie no chat" not in lodging.text
    # §9.12: com outros membros a dissolução fica bloqueada; sozinho, é imediata.
    blocked = render_dissolve(leader)
    assert "⚠️ A Guilda não pode ser dissolvida enquanto houver outros membros." in blocked.text
    assert "guild:dissok:" not in str(blocked.keyboard)
    alone = render_dissolve(_with(leader, member_count=1))
    assert "⚠️ Essa ação é definitiva." in alone.text
    assert [[b.text for b in r] for r in alone.keyboard.inline_keyboard] == [
        ["🗑️ Dissolver"],
        ["↩️ Cancelar"],
    ]
    for screen in (treasury, obras, lodging, blocked, alone):
        for callback in _callbacks(screen):
            assert len(callback.encode("utf-8")) <= 64
            assert "Aurora" not in callback and "AUR" not in callback


@pytest.mark.asyncio
async def test_activity_middleware_throttles_and_never_breaks_the_update():
    calls = []

    class Service:
        async def record_activity(self, actor):
            calls.append(actor)
            if actor == 2:
                raise RuntimeError("database down")

    clock = iter([0.0, 10.0, 61.0, 0.0])
    middleware = GuildActivityMiddleware(Service(), clock=lambda: next(clock))

    async def handler(_event, _data):
        return "handled"

    user = SimpleNamespace(id=1, is_bot=False)
    for _ in range(3):
        assert await middleware(handler, object(), {"event_from_user": user}) == "handled"
    assert calls == [1, 1]  # the second update came within 60s
    failing = SimpleNamespace(id=2, is_bot=False)
    assert await middleware(handler, object(), {"event_from_user": failing}) == "handled"
    assert await middleware(handler, object(), {}) == "handled"


@pytest.mark.asyncio
async def test_member_donates_to_the_obra_from_the_own_wallet(database):
    actors = await _seed_characters(database)
    alpha, bravo = actors["Alpha"], actors["Bravo"]
    async with database[1].begin() as session:
        await session.execute(update(Character).values(crowns=1_000))
    client = _Client(database)
    await client.service.create_guild(alpha, "Aurora", "AUR", symbol="🌌")
    guild = await client.service.my_guild(alpha)
    invite = await client.service.invite(alpha, "Bravo")
    await client.service.respond_invite(bravo, invite.invite_id, accept=True)
    gid, kind = pack(guild.guild_id), ProjectKind.LODGING.value

    async def crowns(actor):
        async with database[1]() as session:
            return await session.scalar(
                select(Character.crowns).where(Character.telegram_id == actor)
            )

    # Sem financiamento aberto, só o Líder pode começar.
    screen = await client.click(bravo, f"guild:obra:{gid}:{kind}")
    assert "Doar Coroas" not in str(screen.reply_markup)
    await client.click(alpha, f"guild:doar:{gid}:{kind}")
    before = await crowns(alpha)
    await client.say(alpha, "50")
    assert await crowns(alpha) == before - 50  # o Líder também doa do próprio bolso

    screen = await client.click(bravo, f"guild:obra:{gid}:{kind}")
    assert "<code>50/200</code>" in screen.text
    screen = await client.click(bravo, _button(screen, "🪙 Doar Coroas"))
    assert "10 Coroas doadas rendem 1 Insígnia" in screen.text
    screen = await client.say(bravo, "900")
    assert await crowns(bravo) == 850  # só o que faltava é cobrado
    assert "Doar Coroas" not in str(screen.reply_markup)  # arrecadação completa
    async with database[1]() as session:
        wallets = (await session.scalars(select(ConquestWallet.balance))).all()
    assert sorted(wallets) == [5, 15]


@pytest.mark.asyncio
async def test_treasury_obra_rename_and_dissolution_flow(database):
    actors = await _seed_characters(database)
    alpha, bravo = actors["Alpha"], actors["Bravo"]
    async with database[1].begin() as session:
        await session.execute(update(Character).values(crowns=60_000))
    client = _Client(database)
    await client.service.create_guild(alpha, "Aurora", "AUR", symbol="🌌")
    guild = await client.service.my_guild(alpha)
    invite = await client.service.invite(alpha, "Bravo")
    await client.service.respond_invite(bravo, invite.invite_id, accept=True)
    gid = pack(guild.guild_id)

    screen = await client.click(bravo, f"guild:works:{gid}")
    assert "Saldo" not in screen.text  # o saldo fica só no menu principal da Guilda
    screen = await client.click(bravo, f"guild:dep:{gid}")
    # Depositar não tem botões de valor: só Retornar, e a quantia vai no chat.
    assert [b.text for row in screen.reply_markup.inline_keyboard for b in row] == ["↩️ Retornar"]
    screen = await client.say(bravo, "1")
    assert "Saldo" not in screen.text
    await client.click(bravo, f"guild:dep:{gid}")
    screen = await client.say(bravo, "29.999")
    assert "Saldo" not in screen.text
    screen = await client.click(bravo, f"guild:hist:{gid}")
    assert "🪙 <b>Depósito</b> (<code>+29.999 Coroas</code>)" in screen.text
    assert "🪙 <b>Depósito</b> (<code>+1 Coroa</code>)" in screen.text
    assert "<b>[AUR] Bravo</b>" in screen.text and "📅 " in screen.text

    # The Leader opens the Obra; the Arrecadado comes from the Treasury (200 of 30.000 offered).
    await client.service.start_project(alpha, ProjectKind.LODGING)
    lodging_id = next(
        p.project_id
        for p in (await client.service.my_guild(alpha)).active_projects
        if p.kind is ProjectKind.LODGING
    )
    await client.service.contribute(alpha, lodging_id, 30_000, from_treasury=True)
    guild_id = (await client.service.my_guild(alpha)).guild_id
    async with client.service.sessions() as session, session.begin():
        from asterion.infrastructure.db.models import GuildMaterialStack

        session.add(
            GuildMaterialStack(
                guild_id=guild_id,
                material_id="material.special.altos.core.pedreira_contrapeso",
                quantity=5,
            )
        )
    assert (await client.service.my_guild(alpha)).treasury_crowns == 29_800
    screen = await client.click(alpha, f"guild:obra:{gid}:{ProjectKind.LODGING.value}")
    assert "🔨 Aprimorar" in str(screen.reply_markup)
    screen = await client.click(alpha, f"guild:apr:{gid}:{ProjectKind.LODGING.value}")
    assert "construção" in screen.text
    # Membro comum não vê Aprimorar.
    screen = await client.click(bravo, f"guild:obra:{gid}:{ProjectKind.FORGE.value}")
    assert "🔨 Aprimorar" not in str(screen.reply_markup)
    # Membro comum não vê o botão de arrecadar (ele saiu da Tesouraria).
    screen = await client.click(bravo, f"guild:works:{gid}")
    assert "Arrecadar" not in str(screen.reply_markup)

    await client.service.deposit(bravo, 5_000)
    # Rename: Nome, TAG e Confirmação. The TAG is kept.
    await client.click(alpha, f"guild:ren:{gid}")
    screen = await client.say(alpha, "Brasa")
    assert "🏷️ <b>TAG Atual</b> · <code>AUR</code>" in screen.text
    screen = await client.say(alpha, "AUR")
    screen = await client.click(alpha, _button(screen, "✅ Confirmar"))
    assert "🌌 <b>[AUR] Brasa</b>" in screen.text
    assert (await client.service.my_guild(alpha)).treasury_crowns == 33_800  # sem puxada para Obra

    # Dissolution is blocked while another member stays.
    screen = await client.click(alpha, f"guild:diss:{gid}")
    assert "guild:dissok:" not in str(screen.reply_markup)
    await client.click(alpha, f"guild:dissok:{gid}")
    assert await client.service.my_guild(alpha) is not None
    # Members cannot dissolve, even with a forged button.
    await client.click(bravo, f"guild:dissok:{gid}")
    assert await client.service.my_guild(alpha) is not None
    # Alone, the Leader dissolves at once.
    bravo_id = (await client.service.my_guild(bravo)).viewer_character_id
    await client.click(alpha, f"guild:kickok:{gid}:{pack(bravo_id)}")
    screen = await client.click(alpha, f"guild:dissok:{gid}")
    assert await client.service.my_guild(alpha) is None
    assert "👑 Fundar" in str(screen.reply_markup)
