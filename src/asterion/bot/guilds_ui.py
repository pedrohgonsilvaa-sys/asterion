"""Telegram presentation for Guilds (GDD v1.7.1 §30; decisões do autor 2026-11-26 §9–§16).

Every button carries ids (never a Name or TAG) packed as 22-character urlsafe
base64 so the callback stays under Telegram's 64-byte limit. The server
revalidates each id on click. Telas seguem os moldes fechados pelo autor: título em
negrito, explicações em itálico, valores em monoespaçado e ``↩️ Retornar``.
"""

from __future__ import annotations

import base64
import hashlib
from collections.abc import Sequence
from dataclasses import replace
from datetime import UTC, datetime
from html import escape
from uuid import UUID
from zoneinfo import ZoneInfo

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.guilds import (
    CharacterCandidateView,
    GuildApplicationView,
    GuildFeat,
    GuildHonorView,
    GuildInviteView,
    GuildMemberView,
    GuildMuralView,
    GuildPage,
    GuildView,
    PublicGuildView,
    TreasuryEntryView,
)
from asterion.application.knowledge_catalog import MATERIAL_LABELS
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import BACK_LABEL, back_home, blocks, home, mono, narrative, number
from asterion.bot.world_ui import CLASS_EMOJI, CLASS_LABEL
from asterion.domain import conquest_shop
from asterion.domain.approved_texts import MATERIAL_TEXTS
from asterion.domain.conquest_shop import GUILD, shop_open
from asterion.domain.guild_honor import (
    BATTLE_HONOR,
    BATTLES_PER_WEEK,
    BENEFITS,
    DUNGEON_HONOR,
    EXCLUSIVE_SYMBOLS,
    EXPEDITION_FAILURE_HONOR,
    EXPEDITION_SUCCESS_HONOR,
    FLAGELO_HONOR,
    GUILD_WEEKLY_CAP,
    LEVEL_THRESHOLDS,
    MEMBER_WEEKLY_CAP,
    MURAL_DAYS,
    MURAL_LEVEL,
    NOTE_MAX,
    OATH_HONOR_BY_TIER,
    SYMBOL_LEVEL,
    HonorSource,
    level_for,
    next_threshold,
    rename_cost,
)
from asterion.domain.guild_works import (
    FORGE_ENHANCEMENT_DISCOUNT_PERCENT,
    HUNTERS_POST_CROWN_BONUS_PERCENT,
    TREASURY_MARKET_FEE_BPS,
    VEIL_ALTAR_RESPEC_DISCOUNT_PERCENT,
    VEIL_ARCHIVE_RECIPE_DISCOUNT_PERCENT,
    WAR_HALL_BATTLE_CROWNS,
    WORK_MATERIALS,
    work_material_quantity,
)
from asterion.domain.guilds import (
    GUILD_FOUNDING_COST,
    GUILD_INITIAL_LEVEL,
    GUILD_SYMBOLS,
    LODGING_CAPACITY,
    MAX_PROJECT_LEVEL,
    REJECTED_APPLICATION_VISIBLE,
    RENAME_COST,
    GuildRole,
    ProjectKind,
    Recruitment,
    project_build_time,
    project_cost,
)

# Todas as telas da Guilda mostram o asset da Guilda: editar a mesma mensagem com
# foto exige que a tela seguinte também tenha foto (sem ela, o Telegram abre outra).
IMAGE = "menu.guilda"
CANCEL_LABEL = "↩️ Cancelar"

GUILD_TEXT = (
    "Uma Guilda reúne aventureiros sob um mesmo nome e cria um espaço para enfrentar "
    "Asterion em conjunto. Daqui você cuida dos Membros, da Tesouraria e das Obras, e "
    "acompanha o Juramento, a Expedição e a Batalha de Guildas. Quanto mais a Guilda "
    "cresce, mais ela oferece a quem marcha sob a sua bandeira."
)
NO_GUILD_TEXT = (
    "Ninguém atravessa as Terras do Ocaso sozinho por muito tempo. Uma Guilda junta "
    "aventureiros sob um nome e um brasão, divide a Tesouraria, ergue Obras no Refúgio e "
    "marcha junta para as Expedições e as Batalhas de Guildas. Funde a sua, procure uma "
    "Guilda com recrutamento aberto, acompanhe suas inscrições ou leia os convites que "
    "você recebeu."
)
# Fase C3, Alterações 2 §3: descrição base de toda Guilda sem descrição própria.
PUBLIC_GUILD_TEXT = (
    "Mais uma bandeira erguida contra as cinzas de Asterion. O que ela guarda, só os seus "
    "Membros sabem. Para descobrir, peça para entrar ou procure o Líder. Se o recrutamento "
    "estiver aberto, sua solicitação chega ao Líder e aos Oficiais, que decidem se você "
    "será aceito."
)
FOUND_TEXT = (
    "Fundar uma Guilda é pôr o seu nome à frente de outros. Você será o Líder: decide quem "
    "entra, cuida da Tesouraria e escolhe as Obras que a Guilda vai erguer. Se mudar de "
    "ideia no caminho, nada é cobrado: o custo só é descontado na confirmação, depois de "
    "escolher nome, acrônimo e brasão."
)
MY_APPLICATIONS_TEXT = (
    "Estas são as Guildas para as quais você pediu para entrar. Enquanto a solicitação "
    "estiver Aguardando, o Líder ou um Oficial ainda vai decidir. Uma resposta chega "
    "assim que isso acontecer. Solicitações recusadas continuam visíveis por alguns dias, "
    "e você pode cancelar uma pendente a qualquer momento."
)
MEMBERS_TEXT = (
    "Estes são os aventureiros que marcham sob a bandeira da Guilda, do Líder ao Membro mais "
    "recente. Cada um mostra Classe, Nível e Legado, se houver. O Líder promove, rebaixa, "
    "expulsa e transfere a liderança. Os Oficiais só podem expulsar Membros comuns."
)
TREASURY_TEXT = (
    "Os recursos da Guilda são compartilhados entre seus membros e ficam guardados na "
    "Tesouraria. É dela que sai o dinheiro das Obras, e é para ela que vai parte das "
    "recompensas do Juramento e da Expedição. Qualquer membro pode depositar Coroas. "
    "Depósitos e contribuições são definitivos: não há devolução."
)
DEPOSIT_TEXT = (
    "Escolha quanto deseja contribuir para a Tesouraria da Guilda. As Coroas depositadas "
    "passam a pertencer à Guilda, ajudam a pagar as Obras e ficam registradas em seu nome "
    "no Histórico. O depósito é definitivo e não pode ser desfeito. Envie no chat o valor, "
    "usando apenas números."
)
HISTORY_TEXT = (
    "Aqui ficam os movimentos mais recentes da Tesouraria, do mais novo ao mais antigo: "
    "depósitos dos membros, Coroas entregues às Obras e recompensas do Juramento e da "
    "Expedição. Cada registro mostra quem fez o movimento, de que tipo ele foi, quanto "
    "valeu e quando aconteceu."
)
OBRAS_TEXT = (
    f"Obras são melhorias que a Guilda ergue com as Coroas de seus membros. Cada Obra tem "
    f"até {MAX_PROJECT_LEVEL} níveis, e cada nível traz um benefício maior para todos os "
    f"Membros. Escolha uma Obra para ver o que ela oferece e quanto custa o próximo nível. "
    f"Quem deixa a Guilda perde os benefícios das Obras."
)
HONOR_TEXT = (
    "Cada Masmorra vencida, cada fera abatida e cada promessa cumprida ficam gravadas na "
    "bandeira. Quem parte deixa a Honra para trás, e o nome erguido continua com a Guilda."
)
CREST_TEXT = (
    "Troque o símbolo que acompanha o nome da Guilda. Os brasões da Honra são das bandeiras "
    "que já provaram o seu valor."
)
MURAL_TEXT = (
    "Pregado à porta do salão, o mural guarda as ordens de hoje e as glórias que ninguém quer "
    "esquecer."
)
NOTE_WRITE_TEXT = "Poucas ordens, bem claras. Todos os Membros vão ler ao entrar no salão."
NOTE_WRITE_INPUT = (
    f"Envie no chat o recado, com até {NOTE_MAX} caracteres e sem links ou menções."
)
APPLICATION_STATUS = {"pending": ("⏳", "Aguardando"), "rejected": ("❌", "Recusada")}

# Obras: emoji e nome completo (listagem, botão e tela da Obra).
OBRAS = (
    (ProjectKind.LODGING, "🏠", "Alojamentos"),
    (ProjectKind.FORGE, "⚒️", "Forja"),
    (ProjectKind.VEIL_ALTAR, "🔥", "Altar do Véu"),
    (ProjectKind.TREASURY, "💰", "Tesouraria"),
    (ProjectKind.VEIL_ARCHIVE, "📚", "Arquivo do Véu"),
    (ProjectKind.HUNTERS_POST, "🏹", "Posto dos Caçadores"),
    (ProjectKind.WAR_HALL, "⚔️", "Salão de Guerra"),
)
OBRA_LABELS = {kind: label for kind, _emoji, label in OBRAS}
OBRA_EMOJI = {kind: emoji for kind, emoji, _label in OBRAS}

ROLE_LABELS = {
    GuildRole.LEADER: "Líder",
    GuildRole.OFFICER: "Oficial",
    GuildRole.MEMBER: "Membro",
}
# Emoji do nível atual das Obras (tela da Obra).
LEVEL_EMOJI = "📊"
BRASILIA = ZoneInfo("America/Sao_Paulo")
ROLE_EMOJI = {GuildRole.LEADER: "👑", GuildRole.OFFICER: "🎖️", GuildRole.MEMBER: "👤"}

TREASURY_KINDS = {
    "deposit": "Depósito",
    "project_funding": "Obra",
    "rename": "Renome",
    "forfeit": "Encerramento",
    "oath": "Juramento",
    "expedition": "Expedição",
}

# One Portuguese message per GuildError code (the two name codes come from the
# domain's normalisers and are raised through GuildError as well).
GUILD_ERROR_MESSAGES = {
    "character_missing": "Personagem indisponível.",
    "invalid_name": "O Nome da Guilda precisa ter de 3 a 16 letras, sem espaços ou números.",
    "invalid_tag": "O acrônimo precisa ter exatamente 3 letras de A–Z.",
    "invalid_symbol": "Escolha um dos brasões da lista.",
    "invalid_note": f"O recado precisa ter de 1 a {NOTE_MAX} caracteres.",
    "text_has_link": "Não use links nem menções.",
    "honor_level": "A Guilda ainda não tem o nível de Honra necessário.",
    "name_or_tag_taken": "Já existe uma Guilda com esse Nome ou essa TAG.",
    "already_in_guild": "Este personagem já está em uma Guilda.",
    "not_in_guild": "Você não está em uma Guilda.",
    "switch_cooldown": "Você saiu de uma Guilda há pouco. Aguarde a recarga de 12 horas.",
    "no_permission": "Você não tem permissão para fazer isso.",
    "guild_missing": "Essa Guilda não existe mais.",
    "guild_full": "A Guilda está cheia.",
    "recruitment_closed": "Essa Guilda está com o recrutamento fechado.",
    "character_not_found": "Não encontrei esse personagem neste servidor.",
    "cannot_invite_self": "Você não pode convidar o próprio personagem.",
    "invite_refused": "Esse personagem não pode receber o convite.",
    "cannot_target_self": "Você não pode fazer isso com o próprio personagem.",
    "target_in_guild": "Esse personagem já está em uma Guilda.",
    "target_not_member": "Esse personagem não é membro da sua Guilda.",
    "invite_unusable": "Esse convite expirou, foi cancelado ou já foi respondido.",
    "application_pending": "Você já tem uma inscrição pendente nessa Guilda.",
    "application_missing": "Essa inscrição não existe mais.",
    "application_closed": "Essa inscrição já foi encerrada.",
    "application_rate_limited": (
        "Você enviou inscrições demais em pouco tempo. Aguarde um pouco para tentar de novo."
    ),
    "too_many_pending": "Você já tem 3 inscrições pendentes. Cancele uma para enviar outra.",
    "leader_must_transfer": "O Líder não pode sair. Transfira a liderança antes.",
    "guild_battle_roster_locked": (
        "Esse personagem está no roster travado de uma Batalha de Guildas. "
        "Espere a Batalha terminar."
    ),
    "wrong_server": "Isso pertence a outro servidor.",
    "invalid_amount": "A quantia precisa ser um número inteiro de Coroas maior que zero.",
    "not_enough_crowns": "Você não tem Coroas suficientes.",
    "treasury_insufficient": "A Tesouraria não tem Coroas suficientes.",
    "insufficient_funds": "Recursos insuficientes.",
    "material_missing": "Você não tem esse material não vinculado.",
    "material_stock_full": "O estoque da Guilda para este material está cheio.",
    "material_insufficient": "Você não tem essa quantidade de material não vinculado.",
    "guild_dissolving": "A Guilda está em dissolução. Tesouraria e Obras estão congeladas.",
    "project_active": "Essa Obra já está em Financiamento ou Construção.",
    "too_many_projects": "A Guilda já tem 2 Obras em andamento.",
    "project_max_level": "Essa Obra já está no nível máximo.",
    "project_missing": "Essa Obra não existe mais.",
    "project_not_funding": "Essa Obra não está mais recebendo contribuições.",
    "rename_unchanged": "O novo Nome e a nova TAG são iguais aos atuais.",
    "rename_cooldown": "O Renome está em recarga. Ele pode ser usado uma vez a cada 30 dias.",
    "name_or_tag_reserved": "Esse Nome ou TAG foi usado há pouco por outra Guilda e está reservado.",  # noqa: E501
    "dissolve_has_members": "A Guilda não pode ser dissolvida enquanto houver outros membros.",
    "dissolve_commitment": (
        "A Guilda tem Batalha de Guildas, Juramento ou Expedição em andamento. "
        "Conclua o compromisso antes de dissolver."
    ),
}
GUILD_ERROR_FALLBACK = "Não foi possível concluir essa ação."


def error_text(code: str) -> str:
    return GUILD_ERROR_MESSAGES.get(code, GUILD_ERROR_FALLBACK)


def pack(value: UUID) -> str:
    return base64.urlsafe_b64encode(value.bytes).decode("ascii").rstrip("=")


def unpack(token: str) -> UUID:
    if len(token) != 22:
        raise ValueError("invalid id token")
    return UUID(bytes=base64.urlsafe_b64decode(token + "=="))


def _button(text: str, data: str) -> InlineKeyboardButton:
    assert len(data.encode("utf-8")) <= 64, data
    return InlineKeyboardButton(text=text, callback_data=data)


def _keyboard(rows: Sequence[Sequence[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[list(row) for row in rows if row])


def _back(data: str, label: str = BACK_LABEL) -> list[InlineKeyboardButton]:
    return [_button(label, data)]


def _ask(prompt: str, error: str | None) -> str:
    """Erro de texto digitado (Fase C3 §A): o aviso ⚠️ fica no lugar do pedido ✏️."""
    return f"<i>{escape(error)}</i>" if error else prompt


def _screen(text: str, rows: Sequence[Sequence[InlineKeyboardButton]]) -> Screen:
    return Screen(text, IMAGE, _keyboard(rows), "HTML")


def _pairs(buttons: list[InlineKeyboardButton]) -> list[list[InlineKeyboardButton]]:
    return [buttons[index : index + 2] for index in range(0, len(buttons), 2)]


def _crowns(value: int) -> str:
    return number(value)


def _brasilia(moment: datetime) -> datetime:
    """Horário de Brasília (o servidor guarda em UTC; sem fuso, tratamos como UTC)."""
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    return moment.astimezone(BRASILIA)


def coins(value: int) -> str:
    """``1 Coroa`` no singular, ``2 Coroas`` no plural (com separador de milhar)."""
    return f"{_crowns(value)} {'Coroa' if value == 1 else 'Coroas'}"


def tagged(tag: str | None, name: str) -> str:
    """``[ROS] Malethra``: a TAG da Guilda sempre antes do nome do jogador."""
    return f"[{tag}] {name}" if tag else name


def _b(text: str) -> str:
    return f"<b>{escape(text)}</b>"


def _field(emoji: str, label: str, value: str) -> str:
    return f"{emoji} {_b(label)} · {mono(value)}"


def guild_title(symbol: str, tag: str, name: str) -> str:
    """``🥀 **[RSN] Rosas Negras**`` (TAG sempre antes do nome)."""
    return f"{symbol} {_b(f'[{tag}] {name}')}"


def _members(count: int, capacity: int) -> str:
    return _field("👥", "Membros", f"{count}/{capacity}")


def _leader(name: str | None) -> str | None:
    return _field("👑", "Líder", name) if name else None


def _recruitment_label(recruitment: Recruitment) -> str:
    return "Aberto" if recruitment is Recruitment.OPEN else "Fechado"


def character_card(name: str, level: int, character_class: str) -> str:
    """``👤 **Cael** · `Nv. 10` `` e, abaixo, ``🛡️ **Sentinela**`` (emoji só na Classe)."""
    emoji = CLASS_EMOJI.get(character_class, "👤")
    label = CLASS_LABEL.get(character_class, character_class.title())
    return f"👤 {_b(name)} · {mono(f'Nv. {level}')}\n{emoji} {_b(label)}"


def _class_button(name: str, character_class: str, data: str) -> InlineKeyboardButton:
    return _button(f"{CLASS_EMOJI.get(character_class, '👤')} {name}", data)


def _guild_button(symbol: str, name: str, data: str) -> InlineKeyboardButton:
    return _button(f"{symbol} {name}", data)


def _nav(prev_data: str | None, next_data: str | None) -> list[InlineKeyboardButton]:
    row: list[InlineKeyboardButton] = []
    if prev_data:
        row.append(_button("◀️ Anterior", prev_data))
    if next_data:
        row.append(_button("▶️ Próxima", next_data))
    return row


def _can_manage(guild: GuildView) -> bool:
    return guild.viewer_role in (GuildRole.LEADER, GuildRole.OFFICER)


# ------------------------------------------------------------------ §9.1 / §9.2


def render_guild_menu(guild: GuildView | None, **_ignored) -> Screen:
    """Menu da Guilda, com a arte de botão do menu principal (assets/menu)."""
    return replace(_render_guild_menu(guild), image_key="menu.guilda")


def _render_guild_menu(guild: GuildView | None) -> Screen:
    if guild is None:
        return _screen(
            blocks("🏰 <b>Guilda</b>", narrative(NO_GUILD_TEXT)),
            [
                [_button("👑 Fundar", "guild:found"), _button("🏰 Guildas", "guild:browse:0")],
                [_button("📝 Inscrições", "guild:myapps"), _button("✉️ Convites", "guild:inbox")],
                home(),
            ],
        )
    gid = pack(guild.guild_id)
    info = "\n".join(
        (
            _members(guild.member_count, guild.capacity),
            _field("🚪", "Recrutamento", _recruitment_label(guild.recruitment)),
            _field("🪙", "Tesouraria", coins(guild.treasury_crowns)),
            _field("🎖️", "Honra", honor_summary(guild.honor)),
        )
    )
    level = level_for(guild.honor)
    note = guild.leader_note if level >= MURAL_LEVEL else None
    return _screen(
        blocks(
            guild_title(guild.symbol, guild.tag, guild.name),
            narrative(GUILD_TEXT),
            info,
            blocks("📌 <b>Recado do Líder</b>", narrative(note)) if note else None,
        ),
        [
            [_button("👥 Gerenciar", f"guild:mgmt:{gid}"), _button("💰 Tesouraria", f"guild:works:{gid}")],  # noqa: E501
            [_button("🏗️ Obras", f"guild:obras:{gid}"), _button("⚔️ Batalha", "gb:hub")],
            [_button("⚜️ Juramento", "oath:hub"), _button("🚩 Expedição", "exp:hub")],
            [
                _button("🎖️ Honra", f"guild:honor:{gid}"),
                *([_button("🏪 Loja", "cshop:g")] if shop_open(GUILD) else []),
            ],
            *([[_button("📜 Mural", f"guild:mural:{gid}:0")]] if level >= MURAL_LEVEL else []),
            home(),
        ],
    )


def honor_summary(honor: int) -> str:
    needed = next_threshold(honor)
    progress = f"{_crowns(honor)}/{_crowns(needed)}" if needed else _crowns(honor)
    return f"Nível {level_for(honor)} ({progress})"


def render_honor(view: GuildHonorView) -> Screen:
    needed = next_threshold(view.total)
    level = level_for(view.total)
    total = [
        _field("📊", "Nível", str(level)),
        _field("🎖️", "Honra", _crowns(view.total)),
    ]
    if needed:
        total.append(_field("⬆️", f"Nível {level + 1}", f"faltam {_crowns(needed - view.total)}"))
    week = (
        _b("📅 Nesta semana"),
        _field("🏰", "Guilda", f"{view.guild_week}/{GUILD_WEEKLY_CAP}"),
        _field("👤", "Você", f"{view.member_week}/{MEMBER_WEEKLY_CAP}"),
    )
    benefits = [_b("🎁 Benefícios")]
    pairs = zip(BENEFITS, LEVEL_THRESHOLDS, strict=True)
    for position, (benefit, threshold) in enumerate(pairs, start=1):
        unlocked = position <= level
        suffix = "" if unlocked else f" ({_crowns(threshold)})"
        benefits.append(f"{'✅' if unlocked else '🔒'} {position}. {escape(benefit)}{suffix}")
    battle = BATTLE_HONOR
    sources = (
        _b("📜 Como ganhar"),
        f"🗝️ Masmorra da sua faixa: {DUNGEON_HONOR}",
        f"🔥 Flagelo e Ruptura: {FLAGELO_HONOR}",
        f"⚔️ Batalha: vitória {battle['win']}, empate {battle['draw']}, derrota "
        f"{battle['loss']} ({BATTLES_PER_WEEK} por semana)",
        f"🚩 Expedição: sucesso {EXPEDITION_SUCCESS_HONOR}, fracasso {EXPEDITION_FAILURE_HONOR}",
        f"⚜️ Juramento: marcos 1 a 4 valem {', '.join(map(str, OATH_HONOR_BY_TIER))}",
    )
    return _screen(
        blocks(
            "🎖️ <b>Honra da Guilda</b>",
            narrative(HONOR_TEXT),
            "\n".join(total),
            "\n".join(week),
            "\n".join(benefits),
            "\n".join(sources),
        ),
        [_back("guild:root"), home()],
    )


# ------------------------------------------------------- Brasão e Mural (Honra)


def render_crest(guild: GuildView) -> Screen:
    buttons = [
        _button(symbol, f"guild:symc:{index}")
        for index, symbol in enumerate(GUILD_SYMBOLS + EXCLUSIVE_SYMBOLS)
    ]
    rows = [buttons[index : index + 4] for index in range(0, len(buttons), 4)]
    return _screen(
        blocks(f"{guild.symbol} <b>Brasão da Guilda</b>", narrative(CREST_TEXT)),
        [*rows, _back(f"guild:mgmt:{pack(guild.guild_id)}"), home()],
    )


def _feat_block(feat: GuildFeat) -> str:
    day = f"🗓️ <b>{_brasilia(feat.created_at):%d/%m/%Y}</b>"
    if feat.source is HonorSource.OATH:
        return f"{day}\n⚜️ <b>Juramento</b> · {mono(f'Marco {feat.mark}')}"
    if feat.source is HonorSource.EXPEDITION:
        return f"{day}\n{mono('🚩 Expedição Concluída')}"
    versus = f" vs. {feat.opponent}" if feat.opponent else ""
    return f"{day}\n{mono(f'⚔️ Vitória{versus}')}"


def render_mural(view: GuildMuralView) -> Screen:
    gid = pack(view.guild_id)
    feats = [_feat_block(feat) for feat in view.feats]
    paged = view.pages > 1
    rows: list[list[InlineKeyboardButton]] = []
    if paged:
        rows.append(
            _nav(
                f"guild:mural:{gid}:{view.page - 1}" if view.page else None,
                f"guild:mural:{gid}:{view.page + 1}" if view.page + 1 < view.pages else None,
            )
        )
    if view.viewer_role is GuildRole.LEADER:
        rows.append([_button("✍️ Escrever Recado", f"guild:notew:{gid}")])
    return _screen(
        blocks(
            "📜 <b>Mural da Guilda</b>",
            narrative(MURAL_TEXT),
            "📌 <b>Recado do Líder</b>",
            narrative(view.note or "Nenhum recado por enquanto."),
            "🕯️ <b>Histórico</b>",
            narrative(f"Os feitos da Guilda nos últimos {MURAL_DAYS} dias."),
            f"📄 <b>Página</b> · {mono(f'{view.page + 1}/{view.pages}')}" if paged else None,
            *(feats or [narrative("Nenhum feito por enquanto.")]),
        ),
        [*rows, _back("guild:root"), home()],
    )


def render_note_write(guild: GuildView, *, error: str | None = None) -> Screen:
    return _screen(
        blocks(
            "📌 <b>Escrever Recado</b>",
            narrative(NOTE_WRITE_TEXT),
            _ask(narrative(NOTE_WRITE_INPUT), error),
        ),
        [_back(f"guild:mural:{pack(guild.guild_id)}:0"), home()],
    )


# ---------------------------------------------------------------------- §9.3


def render_manage(guild: GuildView) -> Screen:
    gid = pack(guild.guild_id)
    leader = guild.viewer_role is GuildRole.LEADER
    buttons: list[InlineKeyboardButton] = []
    if _can_manage(guild):
        buttons += [
            _button("📨 Convidar", f"guild:invite:{gid}"),
            _button("📢 Recrutar", f"guild:recruit:{gid}"),
            _button("📝 Inscrições", f"guild:recv:{gid}"),
        ]
    buttons.append(_button("👥 Membros", f"guild:mem:{gid}"))
    if leader:
        buttons += [
            _button("✏️ Renomear", f"guild:ren:{gid}"),
            _button("🗑️ Dissolver", f"guild:diss:{gid}"),
        ]
        if level_for(guild.honor) >= SYMBOL_LEVEL:
            buttons.append(_button(f"{guild.symbol} Brasão", f"guild:crest:{gid}"))
    return _screen(
        blocks(
            "⚙️ <b>Gerenciar</b>",
            narrative(
                "Aqui ficam as ferramentas de quem cuida da Guilda. Convide aventureiros, abra "
                "ou feche o recrutamento, analise as inscrições recebidas e acompanhe os "
                "Membros. O Líder ainda pode renomear a Guilda ou dissolvê-la. Os botões "
                "mudam conforme o seu cargo."
            ),
        ),
        [*_pairs(buttons), _back("guild:root")],
    )


_ROLE_ORDER = {GuildRole.LEADER: 0, GuildRole.OFFICER: 1, GuildRole.MEMBER: 2}
_ROMAN_LEGACY = ("", "I", "II", "III", "IV", "V")


def render_members(guild: GuildView) -> Screen:
    """Membros da Guilda; Líder e Oficial veem os botões de gerência."""
    gid = pack(guild.guild_id)
    manager = _can_manage(guild)
    ordered = sorted(guild.members, key=lambda m: _ROLE_ORDER[m.role])
    cards = []
    for rank, m in enumerate(ordered, start=1):
        emoji = CLASS_EMOJI.get(m.character_class, "👤")
        label = CLASS_LABEL.get(m.character_class, m.character_class.title())
        lines = [
            f"#{rank} {ROLE_EMOJI[m.role]} {_b(tagged(guild.tag, m.name))} · "
            f"{mono(ROLE_LABELS[m.role])}",
            f"{emoji} {_b(label)} · {mono(f'Nv. {m.level}')}",
        ]
        if m.legacy_level:
            lines.append(f"🏛️ {_b(f'Legado {_ROMAN_LEGACY[min(m.legacy_level, 5)]}')}")
        cards.append("\n".join(lines))
    rows: list[list[InlineKeyboardButton]] = []
    if manager:
        for rank, m in enumerate(ordered, start=1):
            rows.append(_member_row(guild, gid, rank, m))
    if guild.viewer_role is not GuildRole.LEADER:
        rows.append([_button("🚪 Sair", f"guild:leave:{gid}")])
    rows.append(_back(f"guild:mgmt:{gid}"))
    return _screen(blocks("👥 <b>Membros</b>", narrative(MEMBERS_TEXT), "\n\n".join(cards)), rows)


def _member_row(
    guild: GuildView, gid: str, rank: int, member: GuildMemberView
) -> list[InlineKeyboardButton]:
    """``[#2 🎖️] [⬇️] [🚪]``: cargo, promover/rebaixar e expulsar.

    O que o cargo de quem olha não permite vira um botão que só abre um aviso
    (``guild:deny:<motivo>``); o servidor revalida toda ação de verdade.
    """
    cid = pack(member.character_id)
    leader_view = guild.viewer_role is GuildRole.LEADER
    own = member.character_id == guild.viewer_character_id
    cargo = f"#{rank} {ROLE_EMOJI[member.role]}"
    shift = "⬆️" if member.role is GuildRole.MEMBER else "⬇️"
    shift_action = "pro" if member.role is GuildRole.MEMBER else "dem"

    def denied(text: str, code: str) -> InlineKeyboardButton:
        return _button(text, f"guild:deny:{code}")

    if member.role is GuildRole.LEADER:
        code = DENY_LEADER if leader_view else DENY_TARGET_LEADER
        return [denied(cargo, code), denied(shift, code), denied("🚪", code)]
    if own:
        return [denied(cargo, DENY_SELF), denied(shift, DENY_SELF), denied("🚪", DENY_SELF)]
    if leader_view:
        return [
            _button(cargo, f"guild:lead:{gid}:{cid}"),
            _button(shift, f"guild:{shift_action}:{gid}:{cid}"),
            _button("🚪", f"guild:kick:{gid}:{cid}"),
        ]
    # Oficial: só expulsa Membro comum; cargo e promoção são do Líder.
    kick = (
        _button("🚪", f"guild:kick:{gid}:{cid}")
        if member.role is GuildRole.MEMBER
        else denied("🚪", DENY_KICK_VICE)
    )
    return [denied(cargo, DENY_LEADER_ONLY), denied(shift, DENY_LEADER_ONLY), kick]


DENY_LEADER = "l"
DENY_TARGET_LEADER = "t"
DENY_SELF = "s"
DENY_LEADER_ONLY = "o"
DENY_KICK_VICE = "v"
DENY_MESSAGES = {
    DENY_LEADER: "Ação proibida: o Líder não pode ser rebaixado nem expulso.",
    DENY_TARGET_LEADER: "Ação proibida: só o Líder pode alterar o cargo do Líder, e ninguém o expulsa.",  # noqa: E501
    DENY_SELF: "Ação inválida: você não pode fazer isso com o seu próprio cargo.",
    DENY_LEADER_ONLY: "Ação proibida: só o Líder pode promover, rebaixar ou transferir a liderança.",  # noqa: E501
    DENY_KICK_VICE: "Ação proibida: um Oficial não pode expulsar outro Oficial.",
}


# Compatibilidade com chamadores antigos.
render_manage_members = render_members


# ---------------------------------------------------------------------- §9.4


def render_invite_prompt(guild: GuildView, *, error: str | None = None) -> Screen:
    return _screen(
        blocks(
            "📨 <b>Convidar</b>",
            _ask(
                "<i>Uma Guilda cresce com quem escolhe caminhar ao lado dela. Convide um "
                "aventureiro que você queira ver sob a bandeira da Guilda: ele receberá o "
                "convite em Convites e poderá aceitar ou recusar. Envie no chat o nome do "
                "personagem que deseja convidar, escrito como ele aparece em Asterion.</i>",
                error,
            ),
        ),
        [_back(f"guild:mgmt:{pack(guild.guild_id)}")],
    )


def render_invite_candidates(
    guild: GuildView, candidates: Sequence[CharacterCandidateView]
) -> Screen:
    gid = pack(guild.guild_id)
    if len(candidates) == 1:
        only = candidates[0]
        return _screen(
            blocks(
                "📨 <b>Convidar</b>",
                character_card(only.name, only.level, only.character_class),
            ),
            [
                [_button("📨 Convidar", f"guild:invc:{gid}:{pack(only.character_id)}")],
                _back(f"guild:mgmt:{gid}"),
            ],
        )
    cards = [character_card(c.name, c.level, c.character_class) for c in candidates]
    rows = [
        [_class_button(c.name, c.character_class, f"guild:invp:{gid}:{pack(c.character_id)}")]
        for c in candidates
    ]
    return _screen(
        blocks(
            "👤 <b>Personagem</b>",
            narrative("Foram encontrados vários personagens com esse nome."),
            "\n\n".join(cards),
        ),
        [*rows, _back(f"guild:mgmt:{gid}")],
    )


# ---------------------------------------------------------------------- §9.5


def render_recruit(guild: GuildView) -> Screen:
    gid = pack(guild.guild_id)
    open_ = guild.recruitment is Recruitment.OPEN
    toggle = (
        _button("🔴 Fechar", f"guild:recr:c:{gid}")
        if open_
        else _button("🟢 Abrir", f"guild:recr:o:{gid}")
    )
    return _screen(
        blocks(
            "📢 <b>Recrutar</b>",
            narrative(
                "Defina se a sua Guilda estará disponível para receber solicitações de entrada. "
                "Com o recrutamento aberto, ela aparece na lista de Guildas e qualquer aventureiro "
                "livre pode pedir para entrar; o Líder e os Oficiais decidem quem é aceito. "
                "Com ele fechado, a Guilda só recebe quem for convidado."
            ),
            _field("🚪", "Recrutamento", _recruitment_label(guild.recruitment)),
        ),
        [[toggle], _back(f"guild:mgmt:{gid}")],
    )


# ---------------------------------------------------------------------- §9.6


def render_received_applications(
    guild_id: UUID, applications: Sequence[GuildApplicationView]
) -> Screen:
    gid = pack(guild_id)
    cards = [
        character_card(a.character_name, a.character_level, a.character_class)
        for a in applications
    ]
    rows = [
        [
            _class_button(
                a.character_name, a.character_class, f"guild:appv:{gid}:{pack(a.application_id)}"
            )
        ]
        for a in applications
    ]
    return _screen(
        blocks(
            "📝 <b>Inscrições</b>",
            narrative(
                "Aqui estão os aventureiros que pediram para entrar na Guilda. Escolha um deles "
                "para ver Classe e Nível e decidir se será aceito ou recusado. Quem for aceito "
                "entra como Membro na hora; quem for recusado é avisado da decisão. A Guilda só "
                "aceita novos Membros enquanto houver vagas."
            ),
            "\n\n".join(cards) if cards else None,
        ),
        [*rows, _back(f"guild:mgmt:{gid}")],
    )


def render_application(guild_id: UUID, application: GuildApplicationView) -> Screen:
    gid = pack(guild_id)
    token = pack(application.application_id)
    return _screen(
        blocks(
            "📝 <b>Inscrição</b>",
            character_card(
                application.character_name,
                application.character_level,
                application.character_class,
            ),
            narrative(
                "Este aventureiro deseja entrar para a Guilda. Confira a Classe e o Nível "
                "antes de decidir. Se você aceitar, ele entra imediatamente como Membro e passa "
                "a contar nas vagas da Guilda. Se recusar, ele é avisado da decisão e a "
                "solicitação é encerrada."
            ),
        ),
        [
            [
                _button("✅ Aceitar", f"guild:app:a:{gid}:{token}"),
                _button("❌ Recusar", f"guild:app:r:{gid}:{token}"),
            ],
            _back(f"guild:recv:{gid}"),
        ],
    )


# ---------------------------------------------------------------------- §9.7


HISTORY_PAGE_SIZE = 5


TREASURY_RESOURCES_PAGE_SIZE = 6
MATERIALS_PAGE_SIZE = 8


def _page_count(total: int, size: int) -> int:
    return max(1, -(-total // size))


def _material_text(material_id: str) -> tuple[str, str, str]:
    """(emoji, nome, descrição) do material, com o rótulo de reserva se faltar texto."""
    name, emoji, description = MATERIAL_TEXTS.get(
        material_id, (MATERIAL_LABELS.get(material_id, material_id), "🧱", "")
    )
    return emoji, name, description


# Região de cada material, pelo prefixo do identificador (ex.: material.altos.*).
# Sem emoji próprio na fonte: as regiões sem ícone usam 📍.
MATERIAL_REGIONS = {
    "tdo": ("Terras do Ocaso", "🌘"),
    "vde": ("Vales dos Enforcados", "🪢"),
    "nareth": ("Planícies de Nareth", "🌾"),
    "altos": ("Altos Cinéreos", "📍"),
    "varzeas": ("Várzeas Carmesins", "📍"),
    "confins": ("Confins do Véu", "📍"),
}


def _material_region(material_id: str) -> tuple[str, str] | None:
    parts = material_id.split(".")
    if len(parts) < 2 or parts[0] != "material":
        return None
    return MATERIAL_REGIONS.get(parts[1])


def render_treasury(guild: GuildView, *, page: int = 0) -> Screen:
    gid = pack(guild.guild_id)
    stock = [(mid, qty) for mid, qty in guild.material_stock if qty > 0]
    pages = _page_count(len(stock), TREASURY_RESOURCES_PAGE_SIZE)
    page = min(max(0, page), pages - 1)
    chunk = stock[page * TREASURY_RESOURCES_PAGE_SIZE : (page + 1) * TREASURY_RESOURCES_PAGE_SIZE]
    resources = []
    if page == 0:
        resources.append(f"🪙 {mono(coins(guild.treasury_crowns))}")
    for mid, qty in chunk:
        emoji, name, _ = _material_text(mid)
        resources.append(f"{emoji} {number(qty)} {escape(name)}")
    body = [narrative(TREASURY_TEXT)]
    if pages > 1:
        body.append(f"📄 {_b('Página')} · {mono(f'{page + 1}/{pages}')}")
    body.append(f"🪎 {_b('Recursos Depositados:')}\n\n" + "\n".join(resources))
    rows: list[list[InlineKeyboardButton]] = [
        [_button("🪙 Depositar Coroas", f"guild:dep:{gid}")],
        [_button("🧱 Depositar Material", f"guild:mat:{gid}:0")],
        [_button("📜 Histórico", f"guild:hist:{gid}:0")],
    ]
    nav = _nav(
        f"guild:tre:{gid}:{page - 1}" if page > 0 else None,
        f"guild:tre:{gid}:{page + 1}" if page + 1 < pages else None,
    )
    if nav:
        rows.append(nav)
    rows.extend(back_home("guild:root"))
    return _screen(blocks("💰 <b>Tesouraria</b>", *body), rows)


def material_key(material_id: str) -> str:
    """Chave curta do material no botão (cabe no limite de 64 bytes do Telegram)."""
    return hashlib.sha1(material_id.encode("utf-8")).hexdigest()[:10]


def render_material_deposit(
    guild: GuildView, items: Sequence[tuple[str, int]], *, page: int = 0
) -> Screen:
    gid = pack(guild.guild_id)
    pages = _page_count(len(items), MATERIALS_PAGE_SIZE)
    page = min(max(0, page), pages - 1)
    chunk = items[page * MATERIALS_PAGE_SIZE : (page + 1) * MATERIALS_PAGE_SIZE]
    rows: list[list[InlineKeyboardButton]] = []
    entries: list[str] = []
    for mid, qty in chunk:
        emoji, name, _ = _material_text(mid)
        rows.append([_button(f"{emoji} {name}", f"guild:matk:{gid}:{material_key(mid)}")])
        lines = [f"{emoji} {_b(name)}"]
        region = _material_region(mid)
        if region:
            lines.append(f"{region[1]} {escape(region[0])}")
        lines.append(f"📦 {_b('Quantidade')} · {mono(number(qty))}")
        entries.append("\n".join(lines))
    if items:
        body = [
            narrative(
                "Leve parte do que a sua mochila guarda para a Tesouraria. Só entram "
                "materiais não vinculados. Escolha um material e diga quanto deseja doar."
            ),
            "\n\n".join(entries),
        ]
        if pages > 1:
            body.append(f"📄 {_b('Página')} · {mono(f'{page + 1}/{pages}')}")
        rows.append(_nav(
            f"guild:mat:{gid}:{page - 1}" if page > 0 else None,
            f"guild:mat:{gid}:{page + 1}" if page + 1 < pages else None,
        ))
    else:
        body = [narrative("Você não tem materiais não vinculados para levar para a Tesouraria.")]
    rows.append(_back(f"guild:works:{gid}"))
    return _screen(blocks("🧱 <b>Depositar Material</b>", *body), rows)


def render_material_quantity(
    guild: GuildView, material_id: str, available: int, *, error: str | None = None
) -> Screen:
    gid = pack(guild.guild_id)
    emoji, name, description = _material_text(material_id)
    return _screen(
        blocks(
            f"{emoji} <b>{escape(name)}</b>",
            narrative(description),
            f"📦 {_b('Quantidade')} · {mono(number(available))}\n"
            f"🏷️ {_b('Tipo')} · {mono('Material')}",
            _ask(
                narrative(
                    "Quanto você quer doar deste material? Envie no chat a quantidade "
                    "desejada, usando apenas números."
                ),
                error,
            ),
        ),
        back_home(f"guild:mat:{gid}:0"),
    )


# Compatibilidade: a antiga tela "Tesouraria e Obras" virou a Tesouraria.
render_works = render_treasury


def render_deposit(guild: GuildView, *, error: str | None = None) -> Screen:
    """Depositar: a quantia é só enviada no chat, sem botões de valor."""
    return _screen(
        blocks(
            "🪙 <b>Depositar</b>",
            _ask(narrative(DEPOSIT_TEXT), error),
        ),
        [_back(f"guild:works:{pack(guild.guild_id)}")],
    )


render_deposit_prompt = render_deposit

TREASURY_KIND_EMOJI = {
    "deposit": "🪙",
    "project_funding": "🏗️",
    "rename": "✏️",
    "forfeit": "🗑️",
    "oath": "⚜️",
    "expedition": "🚩",
}


def render_treasury_history(
    guild: GuildView, entries: Sequence[TreasuryEntryView], *, page: int = 0, total: int = 0
) -> Screen:
    gid = pack(guild.guild_id)
    pages = max(1, -(-total // HISTORY_PAGE_SIZE))
    cards = []
    for entry in entries:
        sign = "+" if entry.amount > 0 else "−"
        if entry.character_name:
            emoji = CLASS_EMOJI.get(entry.character_class or "", "👤")
            who = f"{emoji} {_b(tagged(guild.tag, entry.character_name))}\n"
        else:
            who = f"🏰 {_b('Guilda')}\n"
        kind = TREASURY_KINDS.get(entry.kind, entry.kind)
        cards.append(
            f"{who}"
            f"{TREASURY_KIND_EMOJI.get(entry.kind, '🪙')} {_b(kind)} "
            f"({mono(f'{sign}{coins(abs(entry.amount))}')})\n"
            f"📅 {_brasilia(entry.created_at):%d/%m/%Y, %H:%M}"
        )
    body = ["📜 <b>Histórico</b>", narrative(HISTORY_TEXT)]
    if pages > 1:
        body.append(f"📄 {_b('Página')} · {mono(f'{page + 1}/{pages}')}")
    body.append("\n\n".join(cards) if cards else "❌ " + mono("Vazio."))
    nav = _nav(
        f"guild:hist:{gid}:{page - 1}" if page > 0 else None,
        f"guild:hist:{gid}:{page + 1}" if page + 1 < pages else None,
    )
    rows = [nav] if nav else []
    rows.append(_back(f"guild:works:{gid}"))
    return _screen(blocks(*body), rows)


# ---------------------------------------------------------------------- §9.8


def _levels(guild: GuildView) -> dict[ProjectKind, int]:
    return dict(guild.obra_levels)


def render_obras(guild: GuildView) -> Screen:
    gid = pack(guild.guild_id)
    levels = _levels(guild)
    cards = []
    for kind, emoji, label in OBRAS:
        level = levels.get(kind, 0)
        lines = [f"{emoji} {_b(label)}", f"{LEVEL_EMOJI} {mono(f'Nível {level}')}"]
        if level >= MAX_PROJECT_LEVEL:
            lines.append(f"⭐ {_b('Nível Máximo')}")
        cards.append("\n".join(lines))
    buttons = [
        [_button(f"{emoji} {label}", f"guild:obra:{gid}:{kind.value}")]
        for kind, emoji, label in OBRAS
    ]
    return _screen(
        blocks("🏗️ <b>Obras</b>", narrative(OBRAS_TEXT), "\n\n".join(cards)),
        [*buttons, *back_home("guild:root")],
    )


def _hours(level: int) -> str:
    return f"{int(project_build_time(level).total_seconds() // 3600)}h"


def _percent(value: int) -> str:
    return f"{value}%"


def _fee(bps: int) -> str:
    return f"{bps / 100:g}%".replace(".", ",")


_LOSE_ON_LEAVE = " Os efeitos valem para quem é membro: quem sai da Guilda os perde na hora."

# kind -> (descrição, rótulo atual, rótulo do próximo nível, valor por nível)
OBRA_EFFECTS = {
    ProjectKind.LODGING: (
        "Os Alojamentos abrigam os aventureiros da Guilda. Cada nível construído aumenta o "
        "número de vagas, e é só com mais vagas que a Guilda pode receber novos Membros. "
        "Sem eles, ela não passa da capacidade inicial.",
        "Vagas",
        "Novas Vagas",
        None,
    ),
    ProjectKind.FORGE: (
        "A Forja da Guilda barateia o trabalho do ferreiro. Cada nível reduz o custo em Coroas "
        "do Aprimoramento para todos os Membros: "
        f"{FORGE_ENHANCEMENT_DISCOUNT_PERCENT[1]}% no Nv. 1, chegando a "
        f"{FORGE_ENHANCEMENT_DISCOUNT_PERCENT[-1]}% no Nv. {MAX_PROJECT_LEVEL}."
        + _LOSE_ON_LEAVE,
        "Desconto",
        "Novo Desconto",
        lambda n: _percent(FORGE_ENHANCEMENT_DISCOUNT_PERCENT[n]),
    ),
    ProjectKind.VEIL_ALTAR: (
        "O Altar do Véu ajuda quem quer mudar de rumo. Cada nível reduz o custo em Coroas da "
        "Troca de Caminho e do Respec de Talentos para todos os Membros: "
        f"{VEIL_ALTAR_RESPEC_DISCOUNT_PERCENT[1]}% no Nv. 1, chegando a "
        f"{VEIL_ALTAR_RESPEC_DISCOUNT_PERCENT[-1]}% no Nv. {MAX_PROJECT_LEVEL}."
        + _LOSE_ON_LEAVE,
        "Desconto",
        "Novo Desconto",
        lambda n: _percent(VEIL_ALTAR_RESPEC_DISCOUNT_PERCENT[n]),
    ),
    ProjectKind.TREASURY: (
        "A Obra Tesouraria faz o dinheiro dos Membros render mais. Cada nível reduz a taxa que "
        "o Mercado cobra nos anúncios criados por Membros da Guilda: de "
        f"{_fee(TREASURY_MARKET_FEE_BPS[0])} sem a Obra a {_fee(TREASURY_MARKET_FEE_BPS[-1])} "
        f"no Nv. {MAX_PROJECT_LEVEL}." + _LOSE_ON_LEAVE,
        "Taxa do Mercado",
        "Nova Taxa",
        lambda n: _fee(TREASURY_MARKET_FEE_BPS[n]),
    ),
    ProjectKind.VEIL_ARCHIVE: (
        "O Arquivo do Véu guarda o saber dos antigos ofícios. Cada nível reduz o custo em "
        "Coroas das Receitas de Ofício para todos os Membros: "
        f"{VEIL_ARCHIVE_RECIPE_DISCOUNT_PERCENT[1]}% no Nv. 1, chegando a "
        f"{VEIL_ARCHIVE_RECIPE_DISCOUNT_PERCENT[-1]}% no Nv. {MAX_PROJECT_LEVEL}. "
        "Em alguns itens Épicos, o desconto é um pouco menor."
        + _LOSE_ON_LEAVE,
        "Desconto",
        "Novo Desconto",
        lambda n: _percent(VEIL_ARCHIVE_RECIPE_DISCOUNT_PERCENT[n]),
    ),
    ProjectKind.HUNTERS_POST: (
        "O Posto dos Caçadores recompensa quem vive de caçar. Cada nível aumenta as Coroas "
        "ganhas em cada encontro de uma Caçada, para todos os Membros: "
        f"+{HUNTERS_POST_CROWN_BONUS_PERCENT[1]}% no Nv. 1, chegando a "
        f"+{HUNTERS_POST_CROWN_BONUS_PERCENT[-1]}% no Nv. {MAX_PROJECT_LEVEL}."
        + _LOSE_ON_LEAVE,
        "Bônus de Coroas",
        "Novo Bônus",
        lambda n: f"+{HUNTERS_POST_CROWN_BONUS_PERCENT[n]}%",
    ),
    ProjectKind.WAR_HALL: (
        "O Salão de Guerra premia quem luta pela Guilda. Cada nível dá Coroas extras a cada "
        "combatente ao fim de cada Batalha de Guildas real: "
        f"{WAR_HALL_BATTLE_CROWNS[1]} Coroas no Nv. 1, chegando a "
        f"{WAR_HALL_BATTLE_CROWNS[-1]} no Nv. {MAX_PROJECT_LEVEL}." + _LOSE_ON_LEAVE,
        "Coroas por Batalha",
        "Novas Coroas",
        lambda n: str(WAR_HALL_BATTLE_CROWNS[n]),
    ),
}


def obra_accepts_funding(guild: GuildView, kind: ProjectKind) -> bool:
    """Há como contribuir agora? Só o Líder abre o financiamento; todos contribuem depois."""
    level = _levels(guild).get(kind, 0)
    if level >= MAX_PROJECT_LEVEL:
        return False
    project = next((p for p in guild.active_projects if p.kind is kind), None)
    if project is None:
        return guild.viewer_role is GuildRole.LEADER
    return project.status == "funding" and project.funded < project.cost


def render_obra(guild: GuildView, kind: ProjectKind, *, error: str | None = None) -> Screen:
    gid = pack(guild.guild_id)
    level = _levels(guild).get(kind, 0)
    emoji = OBRA_EMOJI[kind]
    label = OBRA_LABELS[kind]
    description, now_label, _next_label, value = OBRA_EFFECTS[kind]
    project = next((p for p in guild.active_projects if p.kind is kind), None)
    parts: list[str | None] = [f"{emoji} <b>{escape(label)}</b>", narrative(description)]
    if level >= MAX_PROJECT_LEVEL:
        parts.append(narrative("Esta Obra já alcançou o nível máximo."))
        return _screen(blocks(*parts), back_home(f"guild:obras:{gid}"))
    upcoming = level + 1
    if kind is ProjectKind.LODGING:
        now_value = str(LODGING_CAPACITY[level])
        next_value = str(LODGING_CAPACITY[upcoming])
        stat_emoji, stat_label = "👥", "Vagas"
    else:
        now_value = value(level)
        next_value = value(upcoming)
        stat_emoji, stat_label = emoji, now_label
    parts.append(
        "\n".join(
            (
                _field(LEVEL_EMOJI, "Nível", f"{level} ➞ {upcoming}"),
                _field(stat_emoji, stat_label, f"{now_value} ➞ {next_value}"),
                _field("⏱️", "Tempo", _hours(upcoming)),
            )
        )
    )
    cost = project.cost if project is not None else project_cost(upcoming)
    # A Tesouraria paga só o que as doações ainda não cobriram.
    missing = cost - (project.funded if project is not None else 0)
    lines = [
        "📜 <b>Recursos Necessários:</b>",
        "",
        _field("🪙", "Coroas", f"{number(guild.treasury_crowns)}/{number(missing)}"),
    ]
    if project is not None and project.status == "funding":
        lines.append(_field("📥", "Doado", f"{number(project.funded)}/{number(cost)}"))
    work = WORK_MATERIALS.get(kind)
    if work is not None:
        stock = dict(guild.material_stock).get(work[0], 0)
        lines.append(_field("🧱", work[1], f"{stock}/{work_material_quantity(upcoming)}"))
    parts.append("\n".join(lines))
    if project is not None and project.status == "building":
        done = (
            _brasilia(project.completes_at).strftime("%d/%m/%Y às %H:%M")
            if project.completes_at
            else ""
        )
        parts.append(narrative(f"A Obra está em construção e fica pronta em {done}."))
    rows = back_home(f"guild:obras:{gid}")
    if guild.viewer_role in (GuildRole.LEADER, GuildRole.OFFICER) and (
        project is None or project.status == "funding"
    ):
        rows = [[_button("🔨 Aprimorar", f"guild:apr:{gid}:{kind.value}")], *rows]
    if obra_accepts_funding(guild, kind):
        rows = [[_button("🪙 Doar Coroas", f"guild:doar:{gid}:{kind.value}")], *rows]
    return _screen(blocks(*parts), rows)


def render_donation(guild: GuildView, kind: ProjectKind, *, error: str | None = None) -> Screen:
    """Doar para a Obra: a quantia é só enviada no chat, sem botões de valor."""
    gid = pack(guild.guild_id)
    text = (
        "As Coroas saem do seu próprio bolso e vão direto para esta Obra. A doação é definitiva "
        "e não pode ser desfeita. Se passar do que falta, só o necessário é cobrado."
    )
    if conquest_shop.shop_open(conquest_shop.GUILD):
        numbers = conquest_shop.NUMBERS
        text += (
            f" Cada {numbers.crowns_per_insignia} Coroas doadas rendem 1 Insígnia, até "
            f"{numbers.guild_weekly_cap} Insígnias por semana, somadas às da Batalha de Guilda."
        )
    return _screen(
        blocks(
            f"🪙 <b>Doar · {escape(OBRA_LABELS[kind])}</b>",
            _ask(narrative(text + " Envie no chat o valor, usando apenas números."), error),
        ),
        [_back(f"guild:obra:{gid}:{kind.value}")],
    )


def parse_crowns(text: str) -> int | None:
    """Accept `20000` or `20.000`; anything else is not an amount."""
    digits = text.strip().replace(".", "")
    if not digits.isdigit() or len(digits) > 12:
        return None
    return int(digits)


# --------------------------------------------------------------------- §9.11


def render_rename_name(guild: GuildView, *, error: str | None = None) -> Screen:
    return _screen(
        blocks(
            "✏️ <b>Renomear Guilda</b>",
            narrative(
                "Escolha um novo nome para sua Guilda. O nome será usado para identificar sua "
                "Guilda em Asterion: ele aparece na lista de Guildas, nos convites e nas telas "
                "de todos os Membros. O Renome só pode ser usado uma vez a cada 30 dias, então "
                "pense bem antes de escolher."
            ),
            _ask(
                "<i>O novo nome substituirá o atual para todos os Membros. Envie no chat o "
                "novo nome da Guilda, com 3 a 16 letras, de A a Z, sem espaços, números ou "
                "acentos.</i>",
                error,
            ),
        ),
        [_back(f"guild:mgmt:{pack(guild.guild_id)}")],
    )


def render_rename_tag(guild: GuildView, new_name: str, *, error: str | None = None) -> Screen:
    return _screen(
        blocks(
            "🏷️ <b>Renomear Guilda</b>",
            "\n".join((_field("🏰", "Nome", new_name), _field("🏷️", "TAG Atual", guild.tag))),
            narrative(
                "Escolha uma nova TAG para identificar sua Guilda de forma abreviada. A TAG "
                "aparece entre colchetes antes do nome de cada Membro, como [ROS] Malethra, e "
                "é a primeira coisa que os outros jogadores leem. Troque-a apenas se tiver "
                "certeza: ela muda para todos os Membros de uma vez."
            ),
            _ask(
                "<i>A TAG é a forma curta pela qual a Guilda será reconhecida ao lado dos "
                "nomes de seus membros. Envie no chat a nova TAG da Guilda, com exatamente "
                "3 letras, de A a Z.</i>",
                error,
            ),
        ),
        [_back(f"guild:mgmt:{pack(guild.guild_id)}")],
    )


def render_rename_confirm(guild: GuildView, new_name: str, new_tag: str) -> Screen:
    gid = pack(guild.guild_id)
    return _screen(
        blocks(
            "✏️ <b>Renomear Guilda</b>",
            "\n".join(
                (
                    _field("🏰", "Nome", new_name),
                    _field("🏷️", "TAG", new_tag),
                    _field(
                        "🪙",
                        "Custo",
                        f"{coins(rename_cost(guild.honor, RENAME_COST))} Coroas da Tesouraria",
                    ),
                )
            ),
            narrative(
                "Confira os novos dados da Guilda antes de confirmar a alteração. Depois da "
                "confirmação, o novo Nome e a nova TAG passam a valer para todos os Membros, "
                "e o Renome entra em recarga: ele só poderá ser usado de novo daqui a 30 dias."
            ),
        ),
        [
            [_button("✅ Confirmar", f"guild:renok:{gid}"), _button(CANCEL_LABEL, f"guild:mgmt:{gid}")],  # noqa: E501
        ],
    )


# --------------------------------------------------------------------- §9.12


def render_dissolve(guild: GuildView) -> Screen:
    gid = pack(guild.guild_id)
    header = f"{guild_title(guild.symbol, guild.tag, guild.name)} · " + _members(
        guild.member_count, guild.capacity
    )
    if guild.member_count > 1:
        return _screen(
            blocks(
                "🗑️ <b>Dissolver Guilda</b>",
                header,
                narrative(
                    "Uma Guilda só pode ser dissolvida quando o Líder for o único Membro. "
                    "Remova os demais Membros antes de continuar. Se preferir manter a Guilda, "
                    "você também pode transferir a liderança para um Oficial e sair. "
                    "Nada é apagado enquanto a Guilda tiver outros Membros."
                ),
                "⚠️ A Guilda não pode ser dissolvida enquanto houver outros membros.",
            ),
            [[_button("👥 Gerenciar", f"guild:mgmt:{gid}")], _back(f"guild:mgmt:{gid}")],
        )
    return _screen(
        blocks(
            "🗑️ <b>Dissolver Guilda</b>",
            header,
            narrative(
                "Ao dissolver a Guilda, ela será encerrada imediatamente. A Tesouraria e todas "
                "as Obras serão perdidas e não será possível desfazer. A Guilda não pode ser "
                "dissolvida com Batalha de Guildas, Juramento ou Expedição em andamento."
            ),
            "⚠️ Essa ação é definitiva.",
        ),
        [[_button("🗑️ Dissolver", f"guild:dissok:{gid}")], _back(f"guild:mgmt:{gid}", CANCEL_LABEL)],
    )


# ---------------------------------------------------------------------- §10


def render_browse(page: GuildPage, *, first: bool = True, page_index: int = 0) -> Screen:
    blocks_ = [
        "\n".join(
            line
            for line in (
                guild_title(item.symbol, item.tag, item.name),
                _leader(item.leader_name),
                _members(item.member_count, item.capacity),
            )
            if line
        )
        for item in page.items
    ]
    rows = [
        [_guild_button(item.symbol, item.name, f"guild:page:{pack(item.guild_id)}")]
        for item in page.items
    ]
    nav = _nav(
        f"guild:browse:{page_index - 1}" if page_index > 0 else None,
        f"guild:browse:{page_index + 1}" if page.next_after is not None else None,
    )
    return _screen(
        blocks(
            "🏰 <b>Guildas</b>",
            narrative(
                "Encontre Guildas com inscrições abertas e escolha uma para conhecer melhor. "
                "Cada card mostra o brasão, o nome, o Líder e quantos Membros ela já tem. Abra "
                "a página da Guilda para pedir para entrar. Você pode ter até 3 inscrições "
                "pendentes ao mesmo tempo."
            ),
            "\n\n".join(blocks_) if blocks_ else None,
        ),
        [*rows, nav, _back("guild:root")],
    )


# ---------------------------------------------------------------------- §11


def render_public_page(
    page: PublicGuildView | None,
    *,
    can_apply: bool = True,
    pending_application: UUID | None = None,
    back: str = "guild:root",
) -> Screen:
    if page is None:
        return _screen(
            blocks("🏰 <b>Guilda</b>", narrative("Essa Guilda não existe mais.")),
            [_back(back)],
        )
    info = "\n".join(
        line
        for line in (
            _leader(page.leader_name),
            _members(page.member_count, page.capacity),
            _field("🚪", "Recrutamento", _recruitment_label(page.recruitment)),
            _field("🎖️", "Honra", f"Nível {level_for(page.honor)}"),
        )
        if line
    )
    rows: list[list[InlineKeyboardButton]] = []
    if pending_application is not None:
        rows.append([_button("❌ Cancelar", f"guild:cancelapp:{pack(pending_application)}")])
    elif can_apply and page.accepts_applications:
        rows.append([_button("📨 Solicitar Entrada", f"guild:apply:{pack(page.guild_id)}")])
    rows.extend([_back(back), home()])
    return _screen(
        blocks(
            guild_title(page.symbol, page.tag, page.name),
            narrative(PUBLIC_GUILD_TEXT),
            info,
        ),
        rows,
    )


# ---------------------------------------------------------------------- §13


def render_inbox(invites: Sequence[GuildInviteView]) -> Screen:
    if not invites:
        return _screen(
            blocks(
                "✉️ <b>Convites</b>",
                narrative(
                    "Você não possui convites de Guilda pendentes no momento. Quando o Líder ou "
                    "um Oficial de uma Guilda convidar o seu personagem, o convite aparece "
                    "aqui e você pode aceitar ou recusar. Enquanto isso, você também pode "
                    "procurar uma Guilda aberta e pedir para entrar."
                ),
            ),
            [_back("guild:root")],
        )
    if len(invites) == 1:
        return render_invite(invites[0], back="guild:root")
    rows = [
        [_guild_button(i.guild_symbol, i.guild_name, f"guild:invv:{pack(i.invite_id)}")]
        for i in invites
    ]
    return _screen(
        blocks(
            "✉️ <b>Convites</b>",
            narrative(
                "Você recebeu convites de outras Guildas. Cada convite vem de uma Guilda que "
                "quer ver o seu personagem entre os seus Membros. Escolha uma Guilda para "
                "visualizar o convite, conhecer o Líder e a quantidade de Membros e decidir se "
                "aceita ou recusa."
            ),
        ),
        [*rows, _back("guild:root")],
    )


def render_invite(invite: GuildInviteView, *, back: str = "guild:inbox") -> Screen:
    token = pack(invite.invite_id)
    info = "\n".join(
        line
        for line in (_leader(invite.leader_name), _members(invite.member_count, invite.capacity))
        if line
    )
    return _screen(
        blocks(
            "✉️ <b>Convite para Guilda</b>",
            narrative(
                "Você recebeu um convite para se juntar à seguinte Guilda. Ao aceitar, você "
                "entra como Membro, passa a usar a TAG dela ao lado do seu nome e pode "
                "participar da Tesouraria, das Obras, do Juramento, da Expedição e da Batalha "
                "de Guildas. Ao recusar, o convite é encerrado."
            ),
            guild_title(invite.guild_symbol, invite.guild_tag, invite.guild_name),
            info,
            narrative(
                "Faça parte da Guilda e atravesse Asterion ao lado de outros aventureiros. "
                "Depois de entrar, sair e ingressar em outra Guilda exige uma espera de 12 horas."
            ),
        ),
        [
            [_button("✅ Aceitar", f"guild:inv:a:{token}"), _button("❌ Recusar", f"guild:inv:d:{token}")],  # noqa: E501
            _back(back),
        ],
    )


# ---------------------------------------------------------------------- §14

APPLICATIONS_PAGE = 5


def visible_applications(
    applications: Sequence[GuildApplicationView], now: datetime | None = None
) -> list[GuildApplicationView]:
    """Pendentes e, por 7 dias, as recusadas (Fase C3 §18, decisão do autor)."""
    now = now or datetime.now(UTC)
    return [
        a
        for a in applications
        if a.status == "pending"
        or (
            a.status == "rejected"
            and a.resolved_at is not None
            and now - a.resolved_at < REJECTED_APPLICATION_VISIBLE
        )
    ]


def render_my_applications(
    applications: Sequence[GuildApplicationView],
    *,
    page_index: int = 0,
    now: datetime | None = None,
) -> Screen:
    pending = visible_applications(applications, now)
    start = page_index * APPLICATIONS_PAGE
    shown = pending[start : start + APPLICATIONS_PAGE]
    cards = [
        f"{guild_title(a.guild_symbol, a.guild_tag, a.guild_name)}\n"
        f"{_members(a.member_count, a.capacity)}\n"
        f"{APPLICATION_STATUS[a.status][0]} {_b('Status')} · "
        f"{mono(APPLICATION_STATUS[a.status][1])}"
        for a in shown
    ]
    rows = [
        [_guild_button(a.guild_symbol, a.guild_name, f"guild:mapp:{pack(a.application_id)}")]
        for a in shown
    ]
    nav = _nav(
        f"guild:myapps:{page_index - 1}" if page_index > 0 else None,
        f"guild:myapps:{page_index + 1}" if start + APPLICATIONS_PAGE < len(pending) else None,
    )
    return _screen(
        blocks(
            "📝 <b>Inscrições</b>",
            narrative(MY_APPLICATIONS_TEXT),
            "\n\n".join(cards) if cards else None,
        ),
        [*rows, nav, _back("guild:root"), home()],
    )


# ------------------------------------------------------------------ §15 / §16


def render_found_intro() -> Screen:
    return _screen(
        blocks(
            "👑 <b>Fundar Guilda</b>",
            narrative(FOUND_TEXT),
            "\n".join(_founding_facts()),
        ),
        [[_button("👑 Iniciar Fundação", "guild:foundname")], _back("guild:root"), home()],
    )


def _founding_facts() -> tuple[str, ...]:
    return (
        _field("📈", "Nível Inicial", f"Nv. {GUILD_INITIAL_LEVEL}"),
        _field("👥", "Capacidade Inicial", f"{LODGING_CAPACITY[0]} Membros"),
        _field("🪙", "Custo", coins(GUILD_FOUNDING_COST)),
    )


def render_found_name(*, error: str | None = None) -> Screen:
    return _screen(
        blocks(
            "👑 <b>Definir Nome</b>",
            narrative(
                "Escolha o nome oficial da sua Guilda. Ele será exibido para outros "
                "aventureiros e usado para identificar sua Guilda em Asterion: na lista de "
                "Guildas, nos convites e nas telas dos Membros. Dois passos ainda virão: "
                "o acrônimo e o brasão. Nada é cobrado antes da confirmação final."
            ),
            _ask(
                "<i>O nome será a primeira coisa que os aventureiros vão ler sobre a sua "
                "Guilda, então escolha algo que represente o grupo. Envie no chat o nome "
                "da Guilda, com 3 a 16 letras, de A a Z, sem espaços, números ou "
                "acentos.</i>",
                error,
            ),
        ),
        [_back("guild:found")],
    )


def render_found_tag(name: str = "", *, error: str | None = None) -> Screen:
    return _screen(
        blocks(
            "👑 <b>Definir Acrônimo</b>",
            narrative(
                "Escolha um acrônimo para identificar sua Guilda de forma abreviada. Ele será "
                "exibido para outros aventureiros e usado para identificar sua Guilda em "
                "Asterion. Ele aparece entre colchetes antes do nome de cada Membro, como "
                "[ROS] Malethra, e não pode repetir o de outra Guilda."
            ),
            _ask(
                "<i>O acrônimo aparece ao lado do nome dos membros e dá identidade rápida à "
                "Guilda. Envie no chat o acrônimo da Guilda, com exatamente 3 letras, "
                "de A a Z.</i>",
                error,
            ),
        ),
        [_back("guild:foundname")],
    )


def render_symbol_picker() -> Screen:
    buttons = [
        _button(symbol, f"guild:sym:{index}") for index, symbol in enumerate(GUILD_SYMBOLS)
    ]
    rows = [buttons[index : index + 4] for index in range(0, len(buttons), 4)]
    return _screen(
        blocks(
            "👑 <b>Brasão da Guilda</b>",
            narrative(
                "Escolha o brasão que representará sua Guilda. Ele será exibido junto ao nome "
                "da Guilda em seus principais espaços de identificação. O brasão representa a "
                "identidade visual da Guilda: é o símbolo que os outros aventureiros veem ao "
                "lado do nome, nas listas, nos convites e nas telas dos Membros."
            ),
        ),
        [*rows, _back("guild:foundtag")],
    )


def render_found_confirm(name: str, tag: str, symbol: str) -> Screen:
    return _screen(
        blocks(
            "👑 <b>Fundar Guilda</b>",
            narrative(
                "Confira os dados da Guilda antes de confirmar a fundação. Após a confirmação, "
                "o custo de fundação é cobrado, a Guilda será criada e você se tornará seu "
                "Líder, com a capacidade inicial de Membros. Para mudar algo, volte e corrija "
                "antes de confirmar."
            ),
            "\n".join((guild_title(symbol, tag, name), *_founding_facts_confirm())),
        ),
        [[_button("✅ Confirmar", "guild:foundok")], _back("guild:foundsym")],
    )


def _founding_facts_confirm() -> tuple[str, ...]:
    return (
        _field("📈", "Nível Inicial", f"Nv. {GUILD_INITIAL_LEVEL}"),
        _field("👥", "Capacidade Inicial", f"{LODGING_CAPACITY[0]} Membros"),
        _field("🪙", "Custo de Fundação", coins(GUILD_FOUNDING_COST)),
    )


# -------------------------------------------------------------------- comuns


def render_confirm(text: str, confirm_data: str, cancel_data: str = "guild:root") -> Screen:
    return _screen(
        escape(text),
        [[_button("✅ Confirmar", confirm_data), _button(CANCEL_LABEL, cancel_data)]],
    )


def render_expired() -> Screen:
    return _screen(
        blocks(
            "⏳ <b>Ação Expirada</b>",
            narrative("Esta ação não está mais disponível. Atualize a tela para continuar."),
        ),
        [[_button("🔄 Atualizar", "guild:root")], _back("menu:back")],
    )


def when(value: datetime) -> str:
    return value.strftime("%d/%m/%Y às %H:%M")
