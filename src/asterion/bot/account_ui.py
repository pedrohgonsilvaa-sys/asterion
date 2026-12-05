"""Presentation for settings, help, and player account workflows."""

from __future__ import annotations

from datetime import UTC, datetime
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.account import (
    RENAME_COOLDOWN,
    RENAME_COST,
    AccountView,
    NotificationPreferenceView,
    RenameInputView,
)
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import back_home, field, number

# Ajuda/Wiki (decisão do autor 2026-11-26 §35.3): um assunto por botão, na ordem do molde.
# Os textos vêm das explicações já existentes, separadas por assunto.
HELP_TOPICS = (
    ("start", "📖", "Tutorial",
     "Use o Menu para abrir Aventura, Personagem, Códice e Configurações. "
     "O jogo salva seu progresso no servidor."),
    ("combat", "⚔️", "Combate",
     "Durante um combate, escolha uma ação disponível no painel. /menu e /start "
     "retomam a atividade ativa sem encerrá-la."),
    ("explore", "⛰️", "Desbravar",
     "A exploração revela informações e locais conforme as escolhas disponíveis. "
     "Descobertas podem aparecer no Mapa e no Códice."),
    ("character", "👤", "Personagem",
     "Atributos mostram os valores atuais. História guarda um relato opcional."),
    ("equipment", "🛡️", "Equipamentos",
     "Inventário e Equipamentos mostram itens adquiridos. Aprimoramentos alteram a "
     "configuração conforme as regras do jogo."),
    ("arts", "✨", "Artes", "Artes equipadas podem ser usadas em combate."),
    ("talents", "🌟", "Talentos",
     "Talentos têm requisitos próprios e podem ser configurados em locais permitidos."),
    ("path", "🧭", "Caminho",
     "O Caminho tem requisitos próprios e pode ser configurado em locais permitidos."),
    ("dungeon", "🗝️", "Masmorras",
     "Masmorras conhecidas podem ser iniciadas nas dificuldades liberadas. A run "
     "mantém seu estado ao reconectar."),
    ("group", "👥", "Grupo", "O Grupo reúne até 4 personagens."),
    ("professions", "⚒️", "Ofícios", "Ofícios liberam receitas."),
    ("craft", "🛠️", "Criação",
     "A Criação mostra custos e resultado antes da confirmação, e valida materiais e "
     "Coroas no commit."),
    ("runes", "🔮", "Runas",
     "Runas modificam Equipamentos. Consulte o detalhe do item para compatibilidade, "
     "custos e ações disponíveis."),
    ("enchantments", "✨", "Encantamentos",
     "Encantamentos modificam Equipamentos. Consulte o detalhe do item para "
     "compatibilidade, custos e ações disponíveis."),
    ("bestiary", "🐾", "Bestiário",
     "O Bestiário guarda apenas criaturas observadas durante a jornada."),
    ("codex", "📚", "Códice",
     "O Códice guarda apenas conhecimentos adquiridos durante a jornada."),
    ("doctrines", "⚜️", "Doutrinas",
     "Doutrinas salvam referências à configuração de combate e respeitam os bloqueios de "
     "atividade."),
    ("cosmetics", "🎨", "Cosméticos", "Cosméticos mudam a apresentação."),
    ("account", "👤", "Conta", "Na Conta você renomeia ou apaga o personagem."),
    ("settings", "⚙️", "Configurações", "Nas Configurações você ajusta as notificações."),
)  # fmt: skip


def _button(text: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=data)


def _keyboard(rows: list[list[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _base36(value: int) -> str:
    chars = "0123456789abcdefghijklmnopqrstuvwxyz"
    if value == 0:
        return "0"
    out = ""
    while value:
        value, digit = divmod(value, 36)
        out = chars[digit] + out
    return out


def _html(*parts: str | None) -> str:
    return "\n\n".join(part for part in parts if part)


def _back(data: str, label: str = "↩️ Retornar") -> list[InlineKeyboardButton]:
    return [_button(label, data)]


SETTINGS_TEXT = (
    "Os ajustes da sua conta: o que Asterion avisa no privado, as explicações de cada sistema "
    "e a identidade do seu personagem."
)
NOTIFICATIONS_TEXT = (
    "Escolha o que Asterion pode avisar no privado. Avisos de algo que você mesmo começou, "
    "como uma compra ou uma luta, sempre chegam."
)
# Fase C3, seção S: categoria → (emoji, nome), na ordem da tela.
NOTIFICATION_LABELS = {
    "events": ("🌌", "Eventos"),
    "competitive": ("🏆", "Competitivo"),
    "guild": ("🏰", "Guilda"),
    "market": ("🏪", "Mercado"),
    "chronicle": ("📜", "Crônica"),
    "essentials": ("🔔", "Essenciais"),
}


def render_settings() -> Screen:
    """Configurações (Fase C3 §33): botões um abaixo do outro."""
    return Screen(
        _html("⚙️ <b>Configurações</b>", f"<i>{escape(SETTINGS_TEXT)}</i>"),
        "menu.configuracoes",
        _keyboard(
            [
                [_button("🔔 Notificações", "settings:notifications")],
                [_button("🆘 Ajuda", "help:root")],
                [_button("👤 Conta", "account:root")],
                *back_home("menu:back"),
            ]
        ),
        parse_mode="HTML",
    )


def render_notifications(views: dict[str, NotificationPreferenceView]) -> Screen:
    """Notificações (Fase C3 §34 e seção S): uma linha e um botão por categoria.

    O botão mostra a ação: ``🔕`` silencia, ``🔔`` ativa.
    """
    lines = []
    rows = []
    for category, (emoji, label) in NOTIFICATION_LABELS.items():
        view = views.get(category)
        if view is None:
            continue
        mark, state = ("✅", "Ativas") if view.enabled else ("🚫", "Silenciadas")
        lines.append(f"{mark} {emoji} <b>{escape(label)}</b> · <code>{state}</code>")
        action = "🔕" if view.enabled else "🔔"
        rows.append(
            [
                _button(
                    f"{action} {label}",
                    f"settings:n:{category}:{_base36(view.revision)}:{int(view.enabled)}",
                )
            ]
        )
    return Screen(
        _html("🔔 <b>Notificações</b>", f"<i>{escape(NOTIFICATIONS_TEXT)}</i>", "\n".join(lines)),
        "menu.configuracoes",
        _keyboard([*rows, *back_home("settings:root")]),
        parse_mode="HTML",
    )


def render_help_root() -> Screen:
    """Ajuda/Wiki (§35.3): cada assunto em um botão, duas colunas."""
    buttons = [_button(f"{emoji} {title}", f"help:{key}") for key, emoji, title, _ in HELP_TOPICS]
    rows = [buttons[index : index + 2] for index in range(0, len(buttons), 2)]
    return Screen(
        _html(
            "🆘 <b>Ajuda</b>",
            "<i>Consulte os sistemas de Asterion e encontre explicações rápidas sobre cada "
            "parte da sua jornada.</i>",
        ),
        "menu",
        _keyboard([*rows, _back("settings:root")]),
        parse_mode="HTML",
    )


def render_help_topic(key: str) -> Screen:
    topic = next((item for item in HELP_TOPICS if item[0] == key), None)
    if topic is None:
        return render_help_root()
    _key, emoji, title, body = topic
    return Screen(
        _html(f"{emoji} <b>{escape(title)}</b>", f"<i>{escape(body)}</i>"),
        "menu",
        _keyboard([_back("help:root")]),
        parse_mode="HTML",
    )


ACCOUNT_TEXT = (
    "Aqui você cuida da identidade do personagem: o nome pelo qual Asterion o conhece e, se "
    "for o caso, o fim da sua jornada."
)
RENAME_TEXT = (
    "Um nome novo não apaga o que foi feito com o antigo, mas é ele que os outros vão ler "
    "daqui em diante."
)


def render_account(view: AccountView, identity=None, stats=None) -> Screen:
    """Conta (Fase C3 §36): descrição e botões um abaixo do outro."""
    if view.deletion_pending:
        return Screen(
            _html(
                "👤 <b>Conta</b>",
                f"{escape(view.name)} · <code>Nv. {view.level}</code>",
                f"⏳ <b>Exclusão Pendente</b> · <code>{_remaining(view.deletion_due_at)}</code>",
            ),
            "menu.configuracoes",
            _keyboard(
                [[_button("⏳ Exclusão", "account:d:pending")], *back_home("settings:root")]
            ),
            parse_mode="HTML",
        )
    return Screen(
        _html("👤 <b>Conta</b>", f"<i>{escape(ACCOUNT_TEXT)}</i>"),
        "menu.configuracoes",
        _keyboard(
            [
                [_button("✏️ Renomear", "account:rename")],
                [_button("🗑️ Apagar Personagem", "account:delete")],
                *back_home("settings:root"),
            ]
        ),
        parse_mode="HTML",
    )


def _rename_lines(name: str | None) -> str:
    lines = [field("🏷️", "Nome Atual", name)] if name else []
    lines.append(field("🪙", "Custo", f"{number(RENAME_COST)} Coroas"))
    lines.append(field("⏳", "Recarga", f"{RENAME_COOLDOWN.days} Dias"))
    return "\n".join(lines)


def render_rename_prompt(error: str | None = None, *, name: str | None = None) -> Screen:
    """Renomear (Fase C3 §36, seção U e 2ª revisão §9): sem reserva do nome antigo.

    Com erro, o aviso toma o lugar do pedido e o jogo continua esperando (seção A).
    """
    return Screen(
        _html(
            "✏️ <b>Renomear</b>",
            f"<i>{escape(RENAME_TEXT)}</i>",
            _rename_lines(name),
            f"⚠️ {escape(error)}" if error else "✏️ Envie no chat o novo nome do personagem.",
        ),
        "menu.configuracoes",
        _keyboard(back_home("account:root")),
        parse_mode="HTML",
    )


def render_rename_start(view: AccountView) -> Screen:
    """Renome em recarga: mostra quando volta a ficar disponível."""
    available = _date(view.rename_available_at) if view.rename_available_at else "—"
    return Screen(
        _html(
            "✏️ <b>Renomear</b>",
            f"<i>{escape(RENAME_TEXT)}</i>",
            _rename_lines(view.name) + "\n" + field("🔒", "Disponível em", available),
        ),
        "menu.configuracoes",
        _keyboard(back_home("account:root")),
        parse_mode="HTML",
    )


def render_rename_preview(view: RenameInputView) -> Screen:
    if view.status != "preview" or not view.new_name:
        message = {
            "format": "O nome deve seguir as mesmas regras usadas na criação do personagem.",
            "same": "Escolha um nome diferente do atual.",
            "unavailable": "Este nome está em uso ou reservado.",
        }.get(view.error or "", "O nome não está disponível.")
        return Screen(
            _html("✏️ <b>Renomear</b>", f"⚠️ {escape(message)}"),
            "menu.configuracoes",
            _keyboard([[_button("✏️ Alterar", "account:rename")], *back_home("account:root")]),
            parse_mode="HTML",
        )
    return Screen(
        _html(
            "✏️ <b>Renomear</b>",
            field("🏷️", "Nome Atual", view.current_name)
            + "\n"
            + field("✨", "Novo Nome", view.new_name),
            _rename_lines(None),
        ),
        "menu.configuracoes",
        _keyboard(
            [
                [_button("✅ Confirmar", f"account:r:confirm:{_base36(view.revision)}")],
                [_button("✏️ Alterar", "account:rename")],
                *back_home("account:root"),
            ]
        ),
        parse_mode="HTML",
    )


def render_delete_confirmation(view: AccountView, identity=None, stats=None) -> Screen:
    """Apagar Personagem (§35.6). O aviso ⚠️ é texto normal, sem negrito."""
    if view.deletion_preview_id is None:
        return render_expired_action()
    return Screen(
        _html(
            "🗑️ <b>Apagar Personagem</b>",
            "<i>Apagar o personagem encerra a jornada dele em Asterion. Itens, Coroas, Guilda "
            "e progresso se perdem na hora.</i>",
            "⚠️ Essa ação não pode ser desfeita.",
        ),
        "menu.configuracoes",
        _keyboard(
            [
                [_button("🗑️ Apagar", "account:d:now"), _button("❌ Cancelar", "account:root")],
                *back_home("account:root"),
            ]
        ),
        parse_mode="HTML",
    )


def render_deletion_pending(view: AccountView) -> Screen:
    due = view.deletion_due_at
    remaining = _remaining(due) if due else "—"
    return Screen(
        "⏳ Exclusão Pendente\n\n"
        f"{escape(view.name)}\n\n"
        f"⏳ Tempo Restante · {remaining}\n"
        "🔄 Recuperação · Disponível",
        "menu.configuracoes",
        _keyboard(
            [
                [
                    _button(
                        "Cancelar Exclusão",
                        f"account:d:cancel:{_base36(view.deletion_revision or 0)}",
                    )
                ],
                [_button("Excluir agora (digitar o nome)", "account:d:input")],
                [_button("↩️ Retornar", "account:root")],
            ]
        ),
        parse_mode="HTML",
    )


def render_deleted(name: str) -> Screen:
    return Screen(
        f"🗑️ <b>Apagar Personagem</b>\n\n<i>{escape(name)} foi apagado. Use /start para "
        "criar um novo personagem.</i>",
        "menu",
        None,
        parse_mode="HTML",
    )


def render_expired_action() -> Screen:
    return Screen(
        "⏳ Ação Expirada\n\nEsta ação não está mais disponível. Atualize a tela para continuar.",
        "menu",
        _keyboard([[_button("🔄 Atualizar", "account:root")], *back_home("menu:back")]),
    )


def _date(value: datetime) -> str:
    return value.astimezone(UTC).strftime("%d/%m/%Y %H:%M UTC")


def _remaining(value: datetime) -> str:
    seconds = max(0, int((value - datetime.now(UTC)).total_seconds()))
    days, rem = divmod(seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes = rem // 60
    return f"{days}d {hours}h {minutes}min"
