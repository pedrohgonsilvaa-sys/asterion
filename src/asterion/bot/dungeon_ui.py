"""Telas de Masmorras (ASTERION_MASMORRAS_VISUAL_E_DECISOES_v1.0)."""

from dataclasses import replace
from decimal import Decimal
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.dungeons import ALL_FAMILIES, DungeonView
from asterion.bot.asset_catalog import with_dungeon_art, with_dungeon_creature_art
from asterion.bot.combat_ui import (
    DungeonCombatCallback,
    class_trial_action_ids,
    dungeon_enemy_cards,
    dungeon_enemy_icon,
    dungeon_enemy_names,
    hp_bar,
    render_combat,
)
from asterion.bot.creation_ui import Screen
from asterion.bot.dungeon_texts import (
    combat_narration,
    defeat_brazier_text,
    family_text,
    is_solo,
    run_salt,
)
from asterion.bot.story_lair_texts import LAIR_CLOSED
from asterion.bot.tdo_navigation_labels import MAIN_MENU_CALLBACK, MAIN_MENU_LABEL
from asterion.bot.ui_format import (
    back,
    blocks,
    button,
    column,
    fallen_xp_notice,
    mono,
    narrative,
    reward_html,
    rewards,
)
from asterion.bot.ui_format import (
    keyboard as _kb,
)
from asterion.bot.world_ui import CLASS_EMOJI
from asterion.domain.combat import action_target_ids
from asterion.domain.dungeon_keys import DUNGEON_KEY_DAILY_BUY_LIMIT
from asterion.domain.item_names import (
    material_emoji,
    pluralize_item,
    recipe_before_codex,
    recipe_drop_line,
)
from asterion.domain.story_lair import (
    ARCONTE_LAIR_ID,
    BERCO_LAIR_ID,
    CAMARA_LAIR_ID,
    COLOSSO_LAIR_ID,
    LAIR_ACT,
    MATRIZ_LAIR_ID,
    REGENCIA_LAIR_ID,
    is_lair,
)

CB_LAIR = "story:lair"  # entrada do covil (``story_handlers``)
CB_NEXT = "story:next"


def _button(label: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=label, callback_data=callback)


# Callback de cada Masmorra: ``dungeon:m:{chave}`` (uma letra, cabe nos 64 bytes).
FAMILY_KEYS = {
    "dungeon.tdo.cripta_ocaso": "c",
    "dungeon.tdo.galerias_vigia": "g",
    "dungeon.vde.fosso_raizes": "f",
    "dungeon.vde.santuario_no_antigo": "s",
    "dungeon.nareth.galerias_meridiano": "n",
    "dungeon.nareth.observatorio_afundado": "o",
    "dungeon.varzeas.enfermaria_afundada": "i",
    "dungeon.varzeas.cisterna_transferencia": "t",
    "dungeon.altos.pedreira_contrapeso": "p",
    "dungeon.altos.bastilha_profunda": "b",
    "dungeon.confins.arquivo_retorno": "a",
    "dungeon.confins.camara_contradicoes": "v",
}
# Covis da história: fora da lista de Masmorras.
LAIR_KEYS = {
    CAMARA_LAIR_ID: "1",
    BERCO_LAIR_ID: "2",
    ARCONTE_LAIR_ID: "3",
    MATRIZ_LAIR_ID: "4",
    COLOSSO_LAIR_ID: "5",
    REGENCIA_LAIR_ID: "6",
}
FAMILY_BY_KEY = {key: family for family, key in (FAMILY_KEYS | LAIR_KEYS).items()}
FAMILY_CALLBACKS = {family: f"dungeon:m:{key}" for family, key in FAMILY_KEYS.items()}
FAMILY_EMOJI = {"dungeon.tdo.cripta_ocaso": "⛓️", "dungeon.tdo.galerias_vigia": "🏛️"}
DUNGEONS_TITLE = "🗝️ <b>Masmorras</b>"
# Fase C2 (moldes aprovados 2026-12-04): narração conforme as Masmorras conhecidas.
DUNGEONS_NONE_TEXT = (
    "Debaixo da cinza há portas que ninguém abre há muito tempo, mas você ainda não encontrou "
    "nenhuma. Elas não se mostram a quem só passa pela estrada: aparecem para quem desbrava, "
    "cedo ou tarde, quando o chão cede um pouco mais que o normal."
)
DUNGEONS_ONE_TEXT = (
    "Você já sabe onde fica uma das portas. Ela continua lá, fechada sob a cinza, guardando o "
    "que ninguém veio buscar. Outras devem existir, à espera de quem tenha coragem de procurar.\n\n"
    "Quem desce não encontra mapas nem promessas, só corredores que lembram de quem passou. "
    "Entre sozinho ou chame companhia, mas saiba que a escuridão lá embaixo cobra de todos."
)
DUNGEONS_TEXT = (
    "Você conhece mais de um caminho para baixo. Cada porta guarda um silêncio diferente, e "
    "nenhuma delas promete volta. Escolha qual escuridão vai enfrentar hoje.\n\n"
    "Do lado de baixo, o ar é frio e parado, e as paredes guardam o que a cinza não "
    "alcançou: ossos, marcas e nomes meio apagados. Quem desce pode ir só ou em Grupo, mas "
    "ninguém sobe igual ao que entrou."
)
DUNGEON_INTRO_TEXT = (
    "Uma passagem esquecida conduz para além das trilhas conhecidas. O ar muda à medida que "
    "avança. As paredes guardam marcas de quem esteve aqui antes — e nem todas parecem ter "
    "partido."
)
# Tela antes de entrar: narração própria de cada Masmorra (1 base; variantes na Fase D).
DUNGEON_ENTRY_TEXT = {
    "dungeon.tdo.cripta_ocaso": (
        "Uma escada de pedra desce para o escuro sob a cinza. Do fundo sobe um cheiro de "
        "fuligem velha e de nomes que alguém quis apagar. Lá embaixo, algo ainda revira as "
        "cinzas.\n\n"
        "Os degraus são largos e gastos, como se muitos tivessem descido e poucos voltado. "
        "Nas paredes, nichos abertos guardam ossos e velas que ninguém acendeu, e o silêncio "
        "tem o peso de uma cripta que ainda não terminou de enterrar seus mortos."
    ),
    "dungeon.tdo.galerias_vigia": (
        "Sob as Ruínas do Vigia, uma porta estreita espera fechada, limpa demais para um "
        "lugar abandonado. Do outro lado não há som nenhum, só a certeza de que tudo ali "
        "dentro continua em ordem, à espera de alguém para vigiar.\n\n"
        "Além dela, galerias longas e retas seguem sob arcos de pedra, com portas pesadas "
        "alinhadas como sentinelas. Nada ali apodreceu nem se perdeu, e é justamente isso que "
        "inquieta: alguém ainda cuida deste lugar, e não gosta de visitas."
    ),
    "dungeon.vde.fosso_raizes": (
        "A Mata Suspensa se abre num vazio sem fundo, cruzado por raízes esticadas como "
        "cordas. Uma passarela velha desce entre elas, marcada por quem passou antes. Nem "
        "todos deixaram marca na volta.\n\n"
        "O ar é úmido e pesa como musgo. Lá embaixo, as raízes se fecham em nós grossos e a "
        "luz some antes de tocar o chão. Algo se prende a elas, e não é apenas madeira."
    ),
    "dungeon.vde.santuario_no_antigo": (
        "No fundo do Claustro das Raízes, pedra lavrada e raiz viva disputam a mesma entrada, "
        "e nenhuma das duas cede. O que elas apertam lá dentro ainda tem quem o proteja.\n\n"
        "O musgo cobre o altar, mas as marcas de um culto antigo ainda aparecem sob ele. O "
        "que foi atado aqui já foi sagrado, e a raiz o guarda como quem teme que ele escape."
    ),
    "dungeon.nareth.galerias_meridiano": (
        "Uma comporta antiga nos Canais Secos guarda a descida. Abaixo da planície, trilhos e "
        "tubos correm em linhas retas demais, e quem entra percebe tarde que todo corredor "
        "volta ao ponto de partida.\n\n"
        "As paredes são lisas e as linhas, perfeitas. É justamente isso que inquieta: nada "
        "ali foi feito para quem anda, e cada curva devolve você a um lugar que já conhecia."
    ),
    "dungeon.nareth.observatorio_afundado": (
        "Uma escada inclinada desce do Observatório do Eixo para uma pedra que perdeu o "
        "prumo. Lá embaixo, marcas de medição cobrem as paredes, e nenhuma concorda com a "
        "outra.\n\n"
        "Lentes quebradas e réguas tortas cobrem o piso. Quem mediu o céu daqui perdeu a "
        "medida de si mesmo, e as paredes guardam o que sobrou de seus cálculos."
    ),
    "dungeon.varzeas.enfermaria_afundada": (
        "Nos Brejos do Pulso, uma porta baixa deixa escapar água parada e cheiro de remédio "
        "velho. Lá dentro, leitos de pedra esperam em fila. Ninguém que entrou ali recebeu "
        "alta.\n\n"
        "A água escorre entre os leitos e abafa os passos. Faixas, frascos e cartas de "
        "cuidado jazem esquecidos, e em algum canto uma voz ainda chama por quem ninguém "
        "curou."
    ),
    "dungeon.varzeas.cisterna_transferencia": (
        "Um duto largo nas Galerias de Transferência pulsa sob a sua mão. Do outro lado, "
        "bombas estalam dentro das paredes e um líquido rubro corre por canais que ninguém "
        "desligou.\n\n"
        "O calor sobe das tubulações e o chão vibra a cada batida distante. Algo bombeia a "
        "vida de um lado para o outro, e não parece saber quando parar."
    ),
    "dungeon.altos.pedreira_contrapeso": (
        "Uma rampa de arrasto desce das Pedreiras Suspensas até o corte. Guindastes rangem "
        "sobre o vazio, e cabos grossos ainda se movem, cumprindo um trabalho que ninguém "
        "mandou parar.\n\n"
        "Blocos de pedra pendem sobre o corte, presos por cabos que rangem ao vento. Cada "
        "passo sobre as plataformas lembra que o contrapeso foi feito para cair em algum "
        "momento."
    ),
    "dungeon.altos.bastilha_profunda": (
        "Uma escada fria desce da Bastilha de Carga. Nas paredes, placas de ordem mandam "
        "abrir e mandam fechar a mesma passagem. Nenhuma foi revogada, e lá embaixo algo "
        "ainda obedece a todas.\n\n"
        "Os corredores cheiram a ferro frio e a tinta de ordens antigas. Em cada porta há um "
        "selo, e cada selo contradiz o anterior. Quem ficou ali embaixo continua cumprindo "
        "todos eles."
    ),
    "dungeon.confins.arquivo_retorno": (
        "Nas Estradas Ausentes, uma porta de registro guarda os nomes de quem partiu e de "
        "quem voltou. Alguns nomes aparecem duas vezes. Antes de entrar, você se pergunta se "
        "o seu já está lá.\n\n"
        "Prateleiras sobem até onde a vista alcança, cheias de registros de entrada e de "
        "saída. Alguns volumes estão abertos, e as páginas parecem escritas com a sua letra."
    ),
    "dungeon.confins.camara_contradicoes": (
        "Do Nó Central, um corredor leva a uma câmara onde cada parede afirma uma coisa e a "
        "vizinha afirma o oposto. Lá dentro, toda certeza que você trouxer vai ser posta à "
        "prova.\n\n"
        "As paredes discutem em silêncio, cada uma com suas gravuras e suas certezas. Nenhuma "
        "está inteira, e atravessar o espaço entre elas exige escolher em qual delas "
        "acreditar."
    ),
}
# Feito de primeira conclusão de cada Masmorra (knowledge_catalog). Sem Feito: sem linha.
FIRST_CLEAR_FEATS = {
    "dungeon.tdo.cripta_ocaso": "Silêncio entre os Nomes",
    "dungeon.tdo.galerias_vigia": "A Ordem Interrompida",
    "dungeon.vde.fosso_raizes": "Aquilo que Pende",
    "dungeon.vde.santuario_no_antigo": "O Nó Antigo",
    "dungeon.nareth.galerias_meridiano": "O Que Retorna",
    "dungeon.nareth.observatorio_afundado": "Referência Afundada",
    "dungeon.varzeas.enfermaria_afundada": "Sem Paciente",
    "dungeon.varzeas.cisterna_transferencia": "Fluxo Contido",
}
EXIT_LABEL = "🚪 Sair da Masmorra"
ABANDON_LABEL = "🚪 Abandonar"
FLEE_LABEL = "🏃 Fugir"  # no meio da luta, Abandonar vira Fugir (penalidade de morte §6.3)
# Tela do abandono voluntário (só o jogador que confirmou; a derrota tem texto próprio).
ABANDONED_TITLE = "🚪 <b>Masmorra Abandonada</b>"
ABANDONED_TEXT = {
    "solo": (
        "<i>Você vira as costas para a Cripta, e ela não pede que fique. A cinza fecha o "
        "caminho atrás de seus passos, sem pressa e sem rancor. O que foi ganho lá dentro "
        "não sai com você. Mas você sai, e isso também é uma escolha.</i>"
    ),
    "group": (
        "<i>Você vira as costas para a Cripta, e ela não pede que fique. A cinza fecha o "
        "caminho atrás de seus passos, e os demais seguem sem você. O que foi ganho lá "
        "dentro não sai com você. Mas você sai, e isso também é uma escolha.</i>"
    ),
}
# Motivo de bloqueio no lobby da party (mesmo padrão da Caçada em Grupo: nome + motivo).
PARTY_BLOCK_TEXT = {
    "foreground": "está em outra atividade",
    "discovery": "ainda não descobriu esta Masmorra",
    "gate": "não cumpre os requisitos desta Masmorra",
    "location": "está sem posição no mundo",
    "eligibility": "não pode entrar agora",
    "key": "está sem Chave da Masmorra",
}
PARTY_NOTICE_TEXT = {
    "no_party": "🔒 Grupo · Crie ou entre em um Grupo para entrar com mais jogadores.",
    "party_leader": "🔒 Grupo · Só o Líder escolhe quem entra.",
    "stale": "⚠️ O Grupo mudou. Confira a seleção.",
    "selection": "⚠️ Escolha de 1 a 4 integrantes, incluindo você.",
}


def _main_menu() -> list[InlineKeyboardButton]:
    return [button(MAIN_MENU_LABEL, MAIN_MENU_CALLBACK)]


LAIR_EMOJI = {
    CAMARA_LAIR_ID: "🚪",
    BERCO_LAIR_ID: "🌳",
    ARCONTE_LAIR_ID: "🧭",
    MATRIZ_LAIR_ID: "⚙️",
    COLOSSO_LAIR_ID: "🏔️",
    REGENCIA_LAIR_ID: "⌛",
}


def _emoji(family_id: str) -> str:
    return LAIR_EMOJI.get(family_id) or FAMILY_EMOJI.get(family_id, "🗝️")


def _lair_entry(family_id: str) -> str:
    """Botão que volta ao covil; sem número é o do Ato 1, como nos botões já enviados."""
    act = LAIR_ACT[family_id]
    return CB_LAIR if act == 1 else f"{CB_LAIR}:{act}"


def _dungeon_title(view: DungeonView) -> str:
    return f"{_emoji(view.family_id)} <b>{escape(view.dungeon_name)}</b>"


KEY_NOTICE_TEXT = {
    "key": "🔒 Chave · Você precisa de 1 Chave da Masmorra para entrar.",
    "key_bought": "✅ Chave comprada.",
    "key_limit": "⚠️ Limite de compra de hoje atingido.",
    "key_crowns": "⚠️ Coroas insuficientes.",
    "key_space": "⚠️ Inventário cheio.",
}


def _key_line(view: DungeonView) -> str | None:
    if is_lair(view.family_id):
        return None
    return f"🗝 Chaves da Masmorra · {view.keys}"


def _buy_key_row(view: DungeonView, key: str) -> list[InlineKeyboardButton]:
    if is_lair(view.family_id):
        return []
    limit = DUNGEON_KEY_DAILY_BUY_LIMIT
    label = f"🗝 Comprar Chave · {view.key_price} Coroas ({view.keys_bought}/{limit})"
    return [button(label, f"dungeon:key:{key}")]


def _notice(view: DungeonView) -> str | None:
    if view.reason == "foreground":
        return "🔒 Atividade · Conclua o primeiro plano atual"
    reason = view.reason or ""
    return KEY_NOTICE_TEXT.get(reason) or PARTY_NOTICE_TEXT.get(reason)


def _members(view: DungeonView) -> str | None:
    """Membros da run: classe, [TAG] Nome, ❤️ e barra; derrotado com 💀 e barra vazia."""
    lines = []
    for index, (name, _level, hp, max_hp, _vigor, status) in enumerate(view.party_members):
        character_class, tag = (
            view.party_identity[index] if index < len(view.party_identity) else ("", None)
        )
        defeated = status != "active"
        emoji = "💀" if defeated else CLASS_EMOJI.get(character_class, "👤")
        label = f"[{tag}] {name}" if tag else name
        current = Decimal(0) if defeated else Decimal(hp)
        lines.append(
            f"{emoji} <b>{escape(label)}</b>\n"
            f"❤️ {mono(f'{_number(current)}/{_number(Decimal(max_hp))}')}\n"
            f"{hp_bar(current, Decimal(max_hp))}"
        )
    return "\n\n".join(lines) or None


def _number(value: Decimal) -> str:
    return str(int(value))


def _reward(line: str, view: DungeonView) -> str:
    family = ALL_FAMILIES.get(view.family_id)
    if family is not None and line.startswith(f"📦 {family.core_name} · "):
        quantity = line.rsplit("· ", 1)[-1]
        count = int(quantity) if quantity.isdigit() else 1
        shown = pluralize_item(family.core_name, count)
        return f"{material_emoji(family.core_name)} {mono(f'{quantity} {shown}')}"
    if line.startswith("🛡️ "):
        # "🛡️ Nome · Raridade" -> "🟣 `1 Nome`": emoji da raridade, quantidade e nome; sem nível
        # (pedido do autor 2027-01-01). Linhas antigas ainda trazem "Nv.N": é ignorado.
        from asterion.bot.item_lines import RARITY_EMOJI

        name, *rest = line.removeprefix("🛡️ ").split(" · ")
        rarity = rest[0] if rest else ""
        return f"{RARITY_EMOJI.get(rarity, '🛡️')} {mono(f'1 {name}')}"
    if line.startswith("📜 Receita · "):
        name = line.removeprefix("📜 Receita · ").removesuffix(" · Revelada")
        return recipe_drop_line(name)
    return reward_html(line)


def _list(view: DungeonView) -> Screen:
    if not view.known_dungeons:
        return _none()
    buttons = [
        button(f"{_emoji(family_id)} {name}", FAMILY_CALLBACKS.get(family_id, "dungeon:known"))
        for family_id, name, *_ in view.known_dungeons
        if family_id in FAMILY_CALLBACKS
    ]
    text = DUNGEONS_ONE_TEXT if len(buttons) == 1 else DUNGEONS_TEXT
    return Screen(
        blocks(DUNGEONS_TITLE, narrative(text)),
        "menu.masmorras",
        _kb(*column(*buttons), back("adv:hub"), _main_menu()),
        "HTML",
    )


def _party_class(view: DungeonView, index: int) -> str:
    character_class = view.party_identity[index][0] if index < len(view.party_identity) else ""
    return CLASS_EMOJI.get(character_class, "👤")


def _party_roster(view: DungeonView) -> Screen:
    """Ninguém do Grupo pôde ser chamado (ou quem olha não é o Líder).

    O motivo de cada um chega ao Líder no aviso curto; aqui só ``🔒 Bloqueado.``.
    """
    key = family_key(view.family_id)
    description = (
        "As portas não se abrem para o seu grupo agora. Entre sozinho ou espere os "
        "companheiros ficarem prontos."
        if view.lobby_leader
        else "Só o líder do grupo abre estas portas. Quando ele entrar, você será chamado."
    )
    lines = [_dungeon_title(view), "", f"<i>{description}</i>"]
    for index, (name, level, blocker, is_leader) in enumerate(view.roster):
        crown = "👑" if is_leader else ""
        lines.extend(
            [
                "",
                f"{crown}{_party_class(view, index)} <b>{escape(name)}</b> · "
                f"{mono(f'Nv. {level}')}",
            ]
        )
        if blocker:
            lines.append(f"🔒 {mono('Bloqueado.')}")
    notice = PARTY_NOTICE_TEXT.get(view.reason or "")
    if notice:
        lines.extend(["", notice])
    rows = [[button("👤 Continuar Sozinho", f"dungeon:solo:{key}")]] if view.lobby_leader else []
    return Screen(
        "\n".join(lines),
        "dungeon_crypt",
        _kb(*rows, _family_back(view.family_id), _main_menu()),
        "HTML",
    )


def _no_party(view: DungeonView) -> Screen:
    """Masmorra em Grupo sem Grupo: convidar alguém ou ver os convites recebidos."""
    return Screen(
        blocks(
            _dungeon_title(view),
            "<i>Você ainda não tem um grupo. Convide outro jogador ou aceite um convite que "
            "você recebeu.</i>",
        ),
        "dungeon_lobby",
        _kb(
            [button("👥 Convidar", "group:pick")],
            [button("📩 Convites", "group:inbox")],
            _family_back(view.family_id),
            _main_menu(),
        ),
        "HTML",
    )


def render_party_invite(
    family_id: str, dungeon_name: str, leader_name: str, invite_id_hex: str
) -> Screen:
    """Convite enviado a quem não segue o Líder (texto puro, sem HTML)."""
    from asterion.bot.groups_ui import answer_keyboard

    return Screen(
        f"{_emoji(family_id)} {leader_name} chamou você para {dungeon_name}. "
        "Responda em até 10 minutos.",
        "dungeon_lobby",
        answer_keyboard(f"dungeon:inv:{invite_id_hex}:y", f"dungeon:inv:{invite_id_hex}:n"),
    )


def _lobby(view: DungeonView) -> Screen:
    """Espera da Masmorra em Grupo: quem já entrou, e o Líder pode começar sem os outros."""
    from asterion.bot.groups_ui import life_line

    lines = [
        _dungeon_title(view),
        "",
        "<i>O chamado chegou ao grupo. As portas se abrem assim que todos responderem, ou "
        "quando o líder decidir começar.</i>",
        "",
        f"👥 <b>Membros</b> · {mono(f'{len(view.party_members)}/4')}",
    ]
    for index, (name, level, hp, max_hp, _vigor, status) in enumerate(view.party_members):
        tag = view.party_identity[index][1] if index < len(view.party_identity) else None
        label = escape(f"[{tag}] {name}" if tag else name)
        icon = "✅" if status == "confirmed" else "⏳"
        leader = index == 0
        lines.extend(
            [
                "",
                f"{'👑' if leader else icon}{_party_class(view, index)} <b>{label}</b> · "
                f"{mono(f'Nv. {level}')}",
                life_line(hp, max_hp),
            ]
        )
        if leader:
            lines.append(icon)
    if view.reason and view.reason != "pending_invites" and not view.reason.startswith("invited:"):
        lines.extend(["", "⚠️ Alguém do grupo não pode entrar agora."])
    rows = []
    if view.lobby_id is not None:
        lobby = f"{view.lobby_id.hex}:{view.lobby_version}"
        if view.lobby_leader:
            rows.append([button("⚔️ Começar Agora", f"dungeon:now:{view.lobby_id.hex}")])
        elif view.lobby_member_status != "confirmed":
            rows.append([button("✅ Confirmar", f"dungeon:conf:{lobby}")])
        rows.append(
            [button("❌ Cancelar" if view.lobby_leader else "🚪", f"dungeon:cancel:{lobby}")]
        )
    rows.append(_main_menu())
    return Screen("\n".join(lines), "dungeon_crypt", _kb(*rows), "HTML")


def _story(view: DungeonView, key: str) -> str:
    """Texto da Masmorra (já em HTML itálico) na variante Solo/Grupo da run."""
    return family_text(view.family_id, key, solo=is_solo(view), salt=run_salt(view))


def _closed(view: DungeonView, title: str, key: str) -> Screen:
    return Screen(
        blocks(title, _story(view, key), fallen_xp_notice(view.fallen_xp, view.dungeon_name)),
        "dungeon_crypt",
        _kb([button(EXIT_LABEL, "dungeon:known")], _main_menu()),
        "HTML",
    )


def _none() -> Screen:
    return Screen(
        blocks(DUNGEONS_TITLE, narrative(DUNGEONS_NONE_TEXT)),
        "dungeon_crypt",
        _kb(back("adv:hub"), _main_menu()),
        "HTML",
    )


def family_key(family_id: str) -> str:
    return LAIR_KEYS.get(family_id) or FAMILY_KEYS.get(family_id, "c")


def _family_back(family_id: str) -> list[InlineKeyboardButton]:
    """Retornar para a tela de entrada da Masmorra ou do covil."""
    if is_lair(family_id):
        return back(_lair_entry(family_id))
    return back(f"dungeon:m:{family_key(family_id)}")


def _lair_closed(view: DungeonView, title: str, key: str) -> Screen:
    return Screen(
        blocks(title, _story(view, key), fallen_xp_notice(view.fallen_xp, view.dungeon_name)),
        "dungeon_crypt",
        _kb(back(_lair_entry(view.family_id)), _main_menu()),
        "HTML",
    )


def _render_lair(view: DungeonView) -> Screen | None:
    """Telas do covil que não podem falar de Masmorra; None usa a tela comum."""
    title = _dungeon_title(view)
    if view.kind == "hidden":
        return Screen(
            blocks(title, narrative(LAIR_CLOSED[view.family_id])),
            "dungeon_crypt",
            _kb(back("adv:hub"), _main_menu()),
            "HTML",
        )
    if view.kind == "detail" and view.reason != "no_party":
        return Screen(
            blocks(title, _notice(view) or narrative(LAIR_CLOSED[view.family_id])),
            "dungeon_crypt",
            _kb(back(_lair_entry(view.family_id)), _main_menu()),
            "HTML",
        )
    if view.kind == "failed" or (view.kind == "expired" and view.run_id is not None):
        lost = view.kind == "failed"
        return _lair_closed(
            view, "💀 <b>Derrota</b>" if lost else title, "defeat_final" if lost else "expired"
        )
    if view.kind == "abandoned":
        text = family_text(view.family_id, "left", solo=view.reason != "left")
        return Screen(
            blocks(title, text),
            "dungeon_crypt",
            _kb(back(_lair_entry(view.family_id)), _main_menu()),
            "HTML",
        )
    if view.kind == "completed":
        follow = [button("👣 Continuar", CB_NEXT)] if view.first_clear else back("adv:hub")
        return Screen(
            blocks(
                "🏆 <b>Vitória</b>",
                _story(view, "completed"),
                rewards(
                    recipe_before_codex([_reward(line, view) for line in view.reward_lines])
                )
                or None,
            ),
            "dungeon_crypt",
            _kb(follow, _main_menu()),
            "HTML",
        )
    return None


def _render_dungeons(view: DungeonView) -> Screen:
    if is_lair(view.family_id) and (screen := _render_lair(view)) is not None:
        return screen
    if view.kind == "known":
        return _list(view)
    if view.kind in {"empty", "hidden"}:
        return _none()
    if view.kind == "detail" and view.reason == "no_party":
        return _no_party(view)
    if view.kind == "detail":
        key = FAMILY_KEYS.get(view.family_id)
        if key is None:
            return Screen(
                "⛓️ Masmorra indisponível\n\nEsta Masmorra não está disponível.",
                "dungeon_crypt",
                _kb(back("dungeon:known")),
            )
        return Screen(
            blocks(
                _dungeon_title(view),
                narrative(DUNGEON_ENTRY_TEXT.get(view.family_id, DUNGEON_INTRO_TEXT)),
                _key_line(view),
                _notice(view),
            ),
            "dungeon_crypt",
            _kb(
                # Decisão do autor 2026-12-23: um abaixo do outro, como no covil da história.
                [button("👤 Solo", f"dungeon:solo:{key}")],
                [button("👥 Grupo", f"dungeon:group:{key}")],
                *([row] if (row := _buy_key_row(view, key)) else []),
                back("dungeon:known"),
                _main_menu(),
            ),
            "HTML",
        )
    if view.kind == "invite":
        callback_id = view.invite_id.hex if view.invite_id else ""
        return Screen(
            f"{_dungeon_title(view)}\n\n"
            "<i>O grupo chamou você para esta luta.</i>"
            if is_lair(view.family_id)
            else "<i>O grupo chamou você para esta Masmorra.</i>",
            "dungeon_lobby",
            _kb(
                [
                    button("✅ Aceitar", f"dungeon:inv:{callback_id}:y"),
                    button("❌ Recusar", f"dungeon:inv:{callback_id}:n"),
                ]
            ),
            "HTML",
        )
    if view.kind == "lobby":
        return _lobby(view)
    if view.kind == "party_roster":
        return _party_roster(view)
    if view.kind in {"invite_declined", "cancelled"} or (
        view.kind == "expired" and view.run_id is None
    ):
        return Screen(
            f"{_dungeon_title(view)}\n\n<i>A chamada do grupo foi encerrada.</i>",
            "dungeon_lobby",
            _kb(
                back("adv:hub" if is_lair(view.family_id) else "dungeon:known"), _main_menu()
            ),
            "HTML",
        )
    run = f"{view.run_id.hex}:{view.state_version}" if view.run_id is not None else ""
    if view.kind == "combat" and view.combat is not None:
        screen = render_combat(view)
        if (
            view.consumable_screen is None
            and view.member_status == "active"
            and run
        ):
            abandon_row = [button(FLEE_LABEL, f"dungeon:confirm:{run}")]
            rows = [*(screen.keyboard.inline_keyboard if screen.keyboard else []), abandon_row]
            screen = replace(screen, keyboard=InlineKeyboardMarkup(inline_keyboard=rows))
        return screen
    active = view.member_status == "active"
    abandon = [button(ABANDON_LABEL, f"dungeon:confirm:{run}")] if active else []
    if view.kind == "brazier":
        text = blocks(
            "🔥 <b>Braseiro da Masmorra</b>",
            _story(view, "brazier"),
            _members(view),
        )
        rows = (
            [
                [button("🔥 Descansar", f"dungeon:b:{run}")],
                [button("⚔️ Prosseguir", f"dungeon:p:{run}")],
            ]
            if view.run_leader
            else []
        )
        return Screen(text, "dungeon_crypt", _kb(*rows, abandon), "HTML")
    if view.kind == "retry":
        # Derrota com Braseiro ativo: a incursão continua no mesmo run_id.
        text = blocks(
            "💀 <b>Derrota</b>",
            defeat_brazier_text(view.family_id, view.brazier_defeats, solo=is_solo(view)),
            _members(view),
        )
        rows = [[button("🔄 Retornar ao Braseiro", f"dungeon:r:{run}")]] if view.run_leader else []
        return Screen(text, "dungeon_crypt", _kb(*rows, abandon), "HTML")
    if view.kind == "ready":
        story = _story(view, "entry") if view.ordinal <= 1 else combat_narration(view)
        rows = [[button("⚔️ Avançar", f"dungeon:e:{run}")]] if view.run_leader else []
        return Screen(
            blocks(_dungeon_title(view), story or None, _members(view)),
            "dungeon_crypt",
            _kb(*rows, abandon),
            "HTML",
        )
    if view.kind == "abandoned":
        text = ABANDONED_TEXT["group" if view.reason == "left" else "solo"]
        return Screen(
            blocks(ABANDONED_TITLE, text),
            "dungeon_crypt",
            _kb([button("🗝️ Masmorras", "dungeon:known")], _main_menu()),
            "HTML",
        )
    if view.kind == "failed":
        return _closed(view, "💀 <b>Masmorra Fracassada</b>", "defeat_final")
    if view.kind == "expired":
        return _closed(view, "⌛ <b>Masmorra Expirada</b>", "expired")
    if view.kind == "completed":
        feat = FIRST_CLEAR_FEATS.get(view.family_id) if view.first_clear else None
        text = blocks(
            "🏆 <b>Masmorra Concluída</b>",
            _story(view, "completed"),
            rewards(
                [
                    *recipe_before_codex([_reward(line, view) for line in view.reward_lines]),
                    f"🏆 {mono(feat)}" if feat else None,
                ]
            ),
        )
        return Screen(
            text,
            "dungeon_crypt",
            _kb([button("🗝️ Masmorras", "dungeon:known")], _main_menu()),
            "HTML",
        )
    if view.kind == "confirm_abandon" and view.run_id is not None:
        return Screen(
            blocks(_dungeon_title(view), _story(view, "abandon")),
            "dungeon_crypt",
            _kb(
                [button(ABANDON_LABEL, f"dungeon:a:{run}")],
                [button("↩️ Retornar", f"dungeon:back:{run}")],
            ),
            "HTML",
        )
    text = f"⛓️ {escape(view.dungeon_name)}\n\nA execução atual não está disponível."
    return Screen(text, "dungeon_crypt", _kb(back("dungeon:known"), _main_menu()))


def render_dungeon_targets(view: DungeonView, action_index: int) -> Screen:
    state = view.combat
    actor_key = view.combat_actor_key
    actions = class_trial_action_ids(state, actor_key=actor_key)
    if not 0 <= action_index < len(actions):
        return render_combat(view)
    action_id = actions[action_index]
    targets = action_target_ids(state, action_id, actor_key=actor_key or "player")
    if not targets:
        return render_combat(view)
    # action_target_ids returns canonical entity IDs (fighter.id), while
    # Combat.fighters is keyed by internal resolver keys such as "spider".
    # Keep those identities distinct: multiple instances of one creature must
    # remain individually selectable by the callback's versioned target index.
    fighters_by_id = {fighter.id: fighter for fighter in state.fighters.values()}
    target_fighters = [fighters_by_id.get(target_id) for target_id in targets]
    if (
        len(fighters_by_id) != len(state.fighters)
        or len(set(targets)) != len(targets)
        or any(fighter is None or fighter.hp <= 0 for fighter in target_fighters)
    ):
        return Screen(
            "🎯 A lista de alvos ficou indisponível. Atualize o combate antes de escolher.",
            "dungeon",
            InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        _button(
                            "← Combate",
                            DungeonCombatCallback.for_intent(
                                view.run_id,
                                view.activity_id,
                                state.version,
                                action_index,
                                "b",
                            ).pack(),
                        )
                    ]
                ]
            ),
        )
    key_by_id = {fighter.id: key for key, fighter in state.fighters.items()}
    target_keys = [key_by_id[target_id] for target_id in targets]
    viewer = actor_key if actor_key in state.fighters else "player"
    names = dungeon_enemy_names(state)
    rows = []
    for index, fighter in enumerate(target_fighters):
        callback = DungeonCombatCallback.for_intent(
            view.run_id, view.activity_id, state.version, action_index, f"d{index:x}"
        ).pack()
        icon = dungeon_enemy_icon(fighter, view.family_id) if fighter.side == "enemy" else "✨"
        label = (
            names.get(key_by_id.get(fighter.id), fighter.name)
            if fighter.side == "enemy"
            else fighter.name
        )
        rows.append((fighter, [_button(f"{icon} {label}", callback)]))
    # Só a ordem de exibição muda (mais forte primeiro); o índice do callback não.
    rows.sort(key=lambda item: -item[0].stats.hp)
    rows = [row for _fighter, row in rows]
    rows.append(
        [
            _button(
                "↩️ Retornar",
                DungeonCombatCallback.for_intent(
                    view.run_id, view.activity_id, state.version, action_index, "b"
                ).pack(),
            )
        ]
    )
    # v1.23: a tela de alvo não repete a narração; só título e cartões dos oponentes.
    target_keys = sorted(target_keys, key=lambda key: -state.fighters[key].stats.hp)
    cards = dungeon_enemy_cards(
        state, viewer, with_effects=True, keys=target_keys, family_id=view.family_id
    )
    text = "\n".join(
        [
            "🎯 <i>Os inimigos fecham o cerco, cada um esperando o seu descuido. Escolha em "
            "quem o golpe vai cair.</i>",
            "",
            *cards,
        ]
    ).rstrip()
    screen = Screen(text, "dungeon", InlineKeyboardMarkup(inline_keyboard=rows), "HTML")
    return with_dungeon_creature_art(screen, state, view.family_id)


def render_dungeons(view: DungeonView) -> Screen:
    """Dungeon screen with the art of its family (see asset_catalog)."""
    return with_dungeon_art(_render_dungeons(view), view.family_id)
