"""Player-facing Talents and Active Arts screens."""

import re
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.active_arts import ActiveArtCharacterView
from asterion.application.talents import TalentView
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import KEYCAPS, back_home, page_nav
from asterion.bot.world_ui import CLASS_EMOJI
from asterion.domain.art_texts import ART_DESCRIPTIONS
from asterion.domain.arts import (
    ACTIVE_ART_IDS_BY_CLASS,
    ORACULO_ART_IDS,
    active_art_definition,
    weapon_requirement_label,
)
from asterion.domain.class_resources import (
    CLASS_RESOURCES,
    LUMINAR_BONUS_BASE,
    LUMINAR_BONUS_MAJOR,
    LUMINAR_BONUS_MINOR,
    PRESSAGIO_BONUS_AGOUREIRO,
    PRESSAGIO_BONUS_BASE,
    TRAMA_BONUS_BASE,
    TRAMA_BONUS_MAJOR,
    TRAMA_BONUS_MINOR,
    URDIDURA_LABEL,
    signed_percent,
)
from asterion.domain.class_trials import class_player_actions
from asterion.domain.combat import DOT_DURATIONS
from asterion.domain.path_arts import (
    AGOUREIRO_CONDENACAO_CHAIN,
    CARRASCO_MARCA_DA_MORTE_CHAIN,
)
from asterion.domain.paths import PATH_DEFINITIONS
from asterion.domain.talent_texts import TALENT_EMOJI, TALENT_TEXTS
from asterion.domain.talents import (
    IMPLEMENTED_TALENT_LEVELS,
    TALENT_DEFINITIONS,
    TalentDefinition,
)


def _base36(value: int) -> str:
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    if value == 0:
        return "0"
    result = ""
    while value:
        value, remainder = divmod(value, 36)
        result = digits[remainder] + result
    return result


def _keyboard(rows: list[list[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _button(label: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=label, callback_data=callback)


def _character_lines(name: str, character_class: str, selected_path: str | None) -> list[str]:
    class_label = _class_label(character_class)
    path_name = PATH_DEFINITIONS[selected_path].name if selected_path in PATH_DEFINITIONS else None
    return [
        escape(name),
        class_label + (f" · {escape(path_name)}" if path_name else ""),
    ]


def _class_label(character_class: str) -> str:
    return {
        "sentinela": "Sentinela",
        "errante": "Errante",
        "vigia": "Vigia",
        "tecelao": "Tecelão",
        "oraculo": "Oráculo",
        "luminar": "Luminar",
    }.get(character_class, character_class.title())


TALENTS_PER_PAGE = 6
# v2.0: um emoji neutro e igual para todas as Categorias de Talento.
TALENT_CATEGORY_EMOJI = "📂"
TALENTS_TEXT = (
    "Cada luta deixa uma marca no corpo: um reflexo mais rápido, uma pele mais resistente, "
    "um instinto que aprende a reconhecer o perigo antes que ele chegue. Talentos são essas "
    "marcas transformadas em habilidade."
)
TALENT_ACQUIRED_MIN_LINES = 3
TALENT_TIER_SIZE = 3
TALENT_RESPEC_TEXT = (
    "Desaprender custa caro. Você esquece o que o corpo aprendeu e recupera os pontos "
    "para escolher de novo, mas a estrada cobra pela segunda chance."
)


def talent_emoji(talent: TalentDefinition) -> str:
    """Emoji próprio do Talento (Fase C1): lista, detalhe, botões e Doutrinas."""
    return TALENT_EMOJI.get(talent.talent_id, "🌿")


_TALENT_STAT_EMOJI = {
    "HP": "❤️",
    "ATQ": "⚔️",
    "DEF": "🛡️",
    "AGI": "💨",
    "PRE": "🎯",
    "CRIT": "💥",
    "Esquiva": "⚡️",
}
_TALENT_STAT_GAIN = re.compile(r"\+\d+(?:,\d+)?% (HP|ATQ|DEF|AGI|PRE|CRIT|Esquiva)\b")
# Sem atributo ganho: o emoji vem do que o Talento mexe (v1.4). A ordem importa.
_TALENT_EFFECT_KEYWORDS = (
    (re.compile(r"recebido|dano de DoT|magnitude"), "🛡️"),
    (re.compile(r"Barreira"), "🔰"),
    (re.compile(r"Cura"), "❤️‍🩹"),
    (re.compile(r"Dano Direto|potência"), "⚔️"),
    (re.compile(r"Defender"), "🛡️"),
    (re.compile(r"Retaliação"), "🗡️"),
    (re.compile(r"Oportunismo"), "🔪"),
    (re.compile(r"Mira"), "🎯"),
    (re.compile(r"Presságio"), "🔮"),
    (re.compile(r"Trama|janela"), "🪄"),
    (re.compile(r"Fulgor|Julgamento"), "☀️"),
)


def talent_effect_emoji(effect: str) -> str:
    """Emoji da linha Efeito do Talento: o do atributo que ele aumenta."""
    if re.search(r"recebido|dano de DoT|magnitude", effect) and not _TALENT_STAT_GAIN.search(effect):  # noqa: E501
        return "🛡️"
    if match := _TALENT_STAT_GAIN.search(effect):
        return _TALENT_STAT_EMOJI[match.group(1)]
    for pattern, emoji in _TALENT_EFFECT_KEYWORDS:
        if pattern.search(effect):
            return emoji
    return "✨"


def _talent_state(view: TalentView, talent: TalentDefinition) -> tuple[str, str]:
    choice = next((item for item in view.choices if item.talent_id == talent.talent_id), None)
    if choice is not None and choice.active:
        return "✅", "Adquirido"
    if choice is not None:
        if talent.level > view.level:
            return "🕰️", f"Adquirido · Retorna no Nv.{talent.level}"
        return "🕰️", "Adquirido · Ponto ainda inativo"
    if talent.level not in IMPLEMENTED_TALENT_LEVELS:
        return "🔒", f"Requer Nv. {talent.level}"
    if view.level < talent.level:
        return "🔒", f"Requer Nv. {talent.level}"
    if view.available_points > 0:
        return "✨", "Disponível"
    return "🔒", "Sem Ponto disponível"


def _talent_status_text(view: TalentView, talent: TalentDefinition) -> str:
    """Status do cartão, no mesmo padrão das Artes: Desbloqueada, Bloqueada ou Retorna.

    "Retorna no Nv. X" só aparece para Talento já adquirido (legado) que ainda não
    chegou ao nível dele; sem o campo Requisito separado.
    """
    choice = next((item for item in view.choices if item.talent_id == talent.talent_id), None)
    if choice is not None and talent.level > view.level:
        return f"Retorna no Nv. {talent.level}"
    if choice is not None or view.level >= talent.level:
        return "Desbloqueada"
    return "Bloqueada"


def talent_page_of(view: TalentView, talent: TalentDefinition) -> int:
    index = next(i for i, item in enumerate(view.talents) if item.talent_id == talent.talent_id)
    return index // TALENTS_PER_PAGE


def render_talent_list(view: TalentView, page: int = 0) -> Screen:
    """Lista paginada (6 por página, 2 faixas de nível); é a primeira tela de Talentos.

    Cada Talento ocupa uma linha, como nas Artes: cadeado se bloqueado, emoji se liberado.
    """
    talents = view.talents
    pages = max(1, -(-len(talents) // TALENTS_PER_PAGE))
    page = min(max(page, 0), pages - 1)
    start = page * TALENTS_PER_PAGE
    version = _base36(view.combat_configuration_version)
    lines, rows = [], []
    for offset, talent in enumerate(talents[start : start + TALENTS_PER_PAGE]):
        # v1.65: o botão e o nome usam sempre o emoji do Talento, sem cadeado.
        state = talent_emoji(talent)
        # v1.63: cada Talento ocupa 4 linhas, no molde: nome, Nv. X, Status e Desbloqueio.
        status = _talent_status_text(view, talent)
        # v1.66: a linha Desbloqueio some quando o Talento já está desbloqueado.
        card = [
            f"{state} <b>{escape(talent.name)}</b>",
            f"📊 <code>Nv. {talent.level}</code>",
            f"🏷️ <b>Status</b> · <code>{escape(status)}</code>",
        ]
        if status != "Desbloqueada":
            card.append(f"🔓 <b>Desbloqueio</b> · <code>Nv. {talent.level}</code>")
        lines.append("\n".join(card))
        rows.append(
            [_button(f"{state} {talent.name}", f"tal:d:{_base36(start + offset)}:{version}")]
        )
    acquired = []
    for choice in sorted(view.choices, key=lambda item: item.point_slot):
        definition = TALENT_DEFINITIONS.get(choice.talent_id)
        if definition is not None:
            acquired.append(f"{talent_emoji(definition)} <code>{escape(definition.name)}</code>")
    # v1.69: Talentos Adquiridos em monoespaçado; no máximo 3 linhas de Vazio.
    acquired.extend(
        "🚫 <code>Vazio</code>"
        for _ in range(max(0, TALENT_ACQUIRED_MIN_LINES - len(acquired)))
    )
    rows.append([_button("🌿 Redistribuição de Talentos", f"tal:respec:{version}")])
    rows.append(page_nav(page, pages, lambda target: f"tal:p:{target}"))
    rows.extend(back_home("character:root"))
    parts = [
        "🌳 <b>Talentos</b>",
        f"<i>{escape(TALENTS_TEXT)}</i>",
        *([f"📄 <b>Página</b> · <code>{page + 1}/{pages}</code>"] if pages > 1 else []),
        f"🌿 <b>Pontos de Talento</b> · <code>{view.available_points}</code>",
        "\n\n".join(lines),
        "📜 <b>Talentos Adquiridos:</b>\n\n" + "\n".join(acquired),
    ]
    if view.foreground:
        parts.append("🔒 <b>Configuração</b> · <code>Bloqueada durante a atividade</code>")
    return Screen(
        "\n\n".join(parts),
        "character",
        _keyboard([row for row in rows if row]),
        parse_mode="HTML",
    )


_TALENT_SIMPLE_GAIN = re.compile(r"^\+\d+(?:,\d+)?% (?:HP|ATQ|DEF|AGI|PRE|CRIT|Esquiva|Bloqueio)$")
# Efeitos curtos e objetivos que cabem no cartão (v1.5); o resto fica na descrição.
TALENT_CARD_EFFECTS = {
    "talent.tecelao.trama_duradoura": "Duração da Trama (2T → 3T)",
    "talent.sentinela.retaliacao_persistente": "Duração da Retaliação (+1T)",
    "talent.vigia.mira_estavel": "Duração da Mira (+1T)",
    "talent.oraculo.sinal_persistente": "Duração do Presságio (+1T)",
    "talent.luminar.contraluz_persistente": "Duração de Fulgor e Julgamento (+1T)",
    "talent.errante.oportunismo_ampliado": "Bônus do Oportunismo (8% → 12%)",
    "talent.sentinela.barreira_densa": "Barreiras recebidas (+8%)",
    "talent.tecelao.protecao_tecida": "Barreiras recebidas (+8%)",
    "talent.luminar.egide_densa": "Barreiras aplicadas (+8%)",
    "talent.sentinela.postura_de_ferro": "Defender (+2%)",
    "talent.errante.pele_endurecida": "Dano de DoT recebido (−8%)",
    "talent.vigia.couro_de_campo": "Dano de DoT recebido (−8%)",
    "talent.vigia.antecipacao": "Primeiro Dano Direto recebido (−7%)",
    "talent.errante.primeiro_desvio": "Primeiro Dano Direto recebido (−8%)",
    "talent.oraculo.destino_adiado": "Primeiro Dano Direto recebido (−7%)",
}


def _talent_description_html(effect: str, narrative: str) -> str:
    """Parágrafo em itálico, com o efeito em negrito: da primeira frase com número até o fim."""
    if not narrative:
        return f"<i><b>{escape(effect)}</b></i>"
    sentences = re.split(r"(?<=\.) ", narrative)
    start = next(
        (i for i, sentence in enumerate(sentences) if any(ch.isdigit() for ch in sentence)),
        None,
    )
    if start is None:
        return f"<i>{escape(narrative)}</i>"
    flavor = " ".join(sentences[:start])
    bold = f"<b>{escape(' '.join(sentences[start:]))}</b>"
    return f"<i>{escape(flavor)} {bold}</i>" if flavor else f"<i>{bold}</i>"


def render_talent_detail(view: TalentView, talent: TalentDefinition) -> Screen:
    _icon, state = _talent_state(view, talent)
    effect, narrative = TALENT_TEXTS.get(talent.talent_id, (talent.description, ""))
    category = TALENT_CATEGORY_EMOJI
    parts = [f"{talent_emoji(talent)} <b>{escape(talent.name)}</b>"]
    # Mesmo molde das Artes: Nv. X em linha própria, logo abaixo do nome.
    # v2.0: o efeito não tem mais linha própria; fica em negrito na descrição.
    parts.append(_talent_description_html(effect, narrative))
    # Mesmo molde das Artes: Categoria, depois Status e Desbloqueio (sem Requisito duplicado).
    status = _talent_status_text(view, talent)
    detail_lines = [
        f"{category} <b>Categoria</b> · <code>{escape(talent.category)}</code>",
        f"🏷️ <b>Status</b> · <code>{escape(status)}</code>",
    ]
    # v1.68: o detalhe sempre mostra Desbloqueio; só a lista do menu esconde quando liberado.
    detail_lines.append(f"🔓 <b>Desbloqueio</b> · <code>Nv. {talent.level}</code>")
    parts.append("\n".join(detail_lines))
    rows = []
    index = next(i for i, item in enumerate(view.talents) if item.talent_id == talent.talent_id)
    if state == "Disponível" and not view.foreground:
        rows.append(
            [
                _button(
                    "✅ Adquirir",
                    f"tal:a:{_base36(index)}:{_base36(view.combat_configuration_version)}",
                )
            ]
        )
    rows.extend(back_home(f"tal:p:{index // TALENTS_PER_PAGE}"))
    return Screen("\n\n".join(parts), "character", _keyboard(rows), parse_mode="HTML")


def render_talent_respec(view: TalentView) -> Screen:
    cost = view.respec_cost
    can_confirm = bool(view.choices) and not view.foreground and view.crowns >= cost
    cost_text = f"{cost:,} Coroas".replace(",", ".")
    parts = [
        "🌿 <b>Redistribuição de Talentos</b>",
        f"<i>{escape(TALENT_RESPEC_TEXT)}</i>",
        f"🌿 <b>Pontos Recuperados</b> · <code>{len(view.choices)}</code>\n"
        f"🪙 <b>Custo</b> · <code>{escape(cost_text)}</code>",
    ]
    # Um aviso só, quando não dá para confirmar (molde C1 §6.3).
    if view.foreground:
        parts.append("⚠️ Você não pode mudar os Talentos durante uma atividade.")
    elif not view.choices:
        parts.append("⚠️ Você ainda não adquiriu nenhum Talento.")
    elif view.crowns < cost:
        parts.append("⚠️ Você não tem Coroas suficientes.")
    cancel = _button("❌ Cancelar", "tal:p:0")
    rows = [
        [
            _button("✅ Confirmar", f"tal:rc:{_base36(view.combat_configuration_version)}"),
            cancel,
        ]
        if can_confirm
        else [cancel]
    ]
    rows.extend(back_home("tal:p:0"))
    return Screen("\n\n".join(parts), "character", _keyboard(rows), parse_mode="HTML")


def _actions_for_view(view: ActiveArtCharacterView) -> dict:
    actions = {}
    for art_id in ACTIVE_ART_IDS_BY_CLASS[view.character_class]:
        try:
            definition = active_art_definition(art_id)
            actions.update(
                class_player_actions(
                    view.character_class,
                    (art_id,),
                    selected_path=(
                        definition.path_id
                        if definition is not None and definition.path_id is not None
                        else view.selected_path
                    ),
                )
            )
        except ValueError:
            # Arts owned by another Path remain outside this character's catalog.
            continue
    return actions


def _art_ids(view: ActiveArtCharacterView) -> tuple[str, ...]:
    all_arts = ACTIVE_ART_IDS_BY_CLASS[view.character_class]
    return tuple(art_id for art_id in all_arts if art_id in view.available_art_ids)


def _art_index(view: ActiveArtCharacterView, art_id: str) -> int:
    return ACTIVE_ART_IDS_BY_CLASS[view.character_class].index(art_id)


def _weapon_requirement_notice(view: ActiveArtCharacterView, art_id: str) -> str | None:
    if art_id not in view.weapon_incompatible_art_ids:
        return None
    definition = active_art_definition(art_id)
    if definition is None or not definition.weapon_requirement:
        return "🔒 Requisito de arma não atendido."
    return f"🔒 Requer {weapon_requirement_label(definition)} equipada."


def _eligibility_notice(view: ActiveArtCharacterView, art_id: str) -> str | None:
    if art_id not in view.ineligible_art_ids:
        return None
    definition = active_art_definition(art_id)
    if definition is None:
        return "🔒 Arte indisponível nesta configuração."
    if view.level < definition.min_level:
        return f"🔒 Requer Nv.{definition.min_level}; remova a Arte antes de combater."
    if definition.path_id is not None and definition.path_id != view.selected_path:
        path_name = PATH_DEFINITIONS.get(definition.path_id)
        label = path_name.name if path_name is not None else definition.path_id
        return f"🔒 Requer Caminho {escape(label)}; remova a Arte antes de combater."
    return "🔒 Arte indisponível nesta configuração."


def _art_category(action) -> str:
    if action.manifestation_kind == "triade_encarnada":
        return "Manifestação"
    if any(effect.stat == "interpor_next_direct" for effect in action.target_effects):
        return "Suporte"
    if (
        action.heal_coefficient
        or action.self_barrier_coefficient
        or action.target_barrier_coefficient
    ):
        return "Suporte"
    if action.target_mode == "self":
        return "Preparação"
    if (
        action.native_dot_kind
        or action.attack_debuff
        or action.effect_stat
        or action.target_effects
    ):
        return "Efeito"
    return "Ataque"


def _percent(value) -> str:
    return format((value * 100).normalize(), "f")


def _action_has_support(action) -> bool:
    return bool(
        action.heal_coefficient
        or action.self_barrier_coefficient
        or action.self_barrier_hp_fraction
        or action.target_barrier_coefficient
    )


def _action_applies_negative(action) -> bool:
    """Arte que aplica DoT ou Debuff normal (gera Brecha ou Presságio Ofensivo)."""
    return bool(
        action.native_dot_kind
        or action.attack_debuff
        or any(effect.kind == "debuff" for effect in action.target_effects)
    )


def _trama_bonus_label(selected_path: str | None, component: str) -> str:
    if selected_path == "conjurador":
        value = TRAMA_BONUS_MAJOR if component == "damage" else TRAMA_BONUS_MINOR
    elif selected_path == "runico":
        value = TRAMA_BONUS_MINOR if component == "damage" else TRAMA_BONUS_MAJOR
    else:
        value = TRAMA_BONUS_BASE
    return signed_percent(value)


def _luminar_bonus_label(selected_path: str | None, kind: str) -> str:
    if selected_path == "guardiao":
        value = LUMINAR_BONUS_MAJOR if kind == "fulgor" else LUMINAR_BONUS_MINOR
    elif selected_path == "inquisidor":
        value = LUMINAR_BONUS_MINOR if kind == "fulgor" else LUMINAR_BONUS_MAJOR
    else:
        value = LUMINAR_BONUS_BASE
    return signed_percent(value)


def _art_resource_line(action, character_class: str, selected_path: str | None) -> str | None:
    """Linha única de Recurso de Classe da Arte: o que ela gera e o que consome.

    Os números vêm das constantes de ``class_resources`` (as mesmas do combate).
    O bônus mostrado é o do Caminho atual do personagem (sem Caminho, o base).
    """
    direct = bool(action.coefficient)
    support = _action_has_support(action)
    if character_class == "tecelao":
        if not (direct or support):
            return None
        component = "damage" if direct else "healing" if action.heal_coefficient else "barrier"
        chain_key = action.consumes_chain or action.prepares_chain
        name = URDIDURA_LABEL if chain_key == "trama_encadeada" else "Trama"
        bonus = _trama_bonus_label(selected_path, component)
        return f"🪄 Recurso · Gera {name}, ou consome uma {name} ativa: {bonus}"
    if character_class == "errante":
        generates = _action_applies_negative(action)
        if not (generates or direct):
            return None
        bonus = CLASS_RESOURCES["errante"].bonus_for(selected_path).split(" (")[0]
        if generates and direct:
            text = f"Gera Brecha no alvo, ou consome uma Brecha ativa: {bonus}"
        elif generates:
            text = "Gera Brecha no alvo"
        else:
            text = f"Consome Brecha ativa: {bonus}"
        return f"🔪 Recurso · {text}"
    if character_class == "luminar":
        if direct and not support:
            bonus = _luminar_bonus_label(selected_path, "julgamento")
            return f"☀️ Recurso · Gera Fulgor, ou consome um Julgamento ativo: {bonus}"
        if support and not direct:
            bonus = _luminar_bonus_label(selected_path, "fulgor")
            return f"☀️ Recurso · Gera Julgamento, ou consome um Fulgor ativo: {bonus}"
        return None
    if character_class == "oraculo":
        pieces: list[str] = []
        if _action_applies_negative(action):
            pieces.append("Gera Presságio Ofensivo")
        if (
            action.self_barrier_coefficient
            or action.target_barrier_coefficient
            or any(effect.kind == "buff" for effect in action.target_effects)
        ):
            pieces.append("Gera Presságio Defensivo")
        if direct:
            offensive = (
                PRESSAGIO_BONUS_AGOUREIRO
                if selected_path == "agoureiro"
                else PRESSAGIO_BONUS_BASE
            )
            pieces.append(f"Consome Presságio Ofensivo no alvo: {signed_percent(offensive)}")
        if support:
            pieces.append(
                f"Consome Presságio Defensivo: {signed_percent(PRESSAGIO_BONUS_BASE)}"
            )
        return f"🔮 Recurso · {'; '.join(pieces)}" if pieces else None
    if character_class == "vigia":
        return "🎯 Recurso · Gera Mira no alvo" if direct else None
    if character_class == "sentinela":
        return "🗡️ Recurso · Consome Retaliação ativa" if direct else None
    return None


def _effect_lines(effects) -> list[str]:
    labels = {
        "attack": "ATQ",
        "defense": "DEF",
        "agility": "AGI",
        "per": "PRE",
        "crit": "CRIT",
        "evasion": "Esquiva",
        "block": "Bloqueio",
        "healing_received": "Cura recebida",
    }
    lines = []
    for effect in effects:
        if effect.stat == "interpor_next_direct":
            lines.append(
                f"🛡️ Próximo Dano Direto recebido · −{abs(effect.magnitude) * 100:g}% "
                f"({effect.duration}T)"
            )
            continue
        sign = "−" if effect.magnitude < 0 else "+"
        if effect.stat_modifier_mode == "percentage_points":
            amount = f"{abs(effect.magnitude):g}%"
        else:
            amount = f"{abs(effect.magnitude) * 100:g}%"
        lines.append(
            f"✨ {labels.get(effect.stat, effect.stat)} · {sign}{amount} ({effect.duration}T)"
        )
    return lines


def _self_barrier_only(action) -> bool:
    """Arte sem dano cuja única entrega é uma Barreira em você (bug do Alvo, Fase C1)."""
    return bool(
        action.self_barrier_coefficient
        and not action.coefficient
        and not action.target_barrier_coefficient
        and not action.heal_coefficient
        and not action.attack_debuff
        and not action.target_effects
        and not action.native_dot_kind
    )


# Regra 4.0 (decisão 2026-12-10): Talentos com Buff/Barreira próprio e a duração, em turnos,
# lida do texto do efeito em ``talent_texts``. Talento fora daqui não mostra a linha.
TALENT_DURATIONS = {
    "talent.sentinela.firme_sob_impacto": 1,
    "talent.sentinela.contrapeso": 1,
    "talent.errante.sangue_frio": 2,
    "talent.vigia.recuo_instintivo": 1,
    "talent.vigia.leitura_de_movimento": 1,
    "talent.vigia.cacada_metodica": 2,
    "talent.tecelao.alternancia_fluida": 1,
    "talent.tecelao.eco_de_alternancia": 2,
    "talent.tecelao.veu_de_emergencia": 1,
    "talent.oraculo.leitura_dos_sinais": 1,
    "talent.oraculo.sequencia_profetica": 1,
    "talent.oraculo.ultima_visao": 1,
    "talent.luminar.alternancia_radiante": 1,
    "talent.luminar.fluxo_restaurador": 1,
}


def duration_line(turns: int | None) -> str | None:
    """``⌛ Duração · N Turnos`` (singular ``1 Turno``); ``None`` sem duração própria."""
    if not turns or turns <= 0:
        return None
    return f"⌛ Duração · {turns} {'Turno' if turns == 1 else 'Turnos'}"


def _art_duration(action) -> int | None:
    """Maior duração própria da Arte (DoT, Buff, Debuff ou Barreira); ``None`` se não houver."""
    durations = []
    if action.self_barrier_coefficient:
        durations.append(action.self_barrier_duration)
    if action.target_barrier_coefficient:
        durations.append(action.target_barrier_duration)
    if action.attack_debuff:
        durations.append(action.duration)
    if action.native_dot_kind:
        durations.append(DOT_DURATIONS.get(action.native_dot_kind, 0))
    if action.self_effect_id and action.self_effect_stat:
        durations.append(action.self_effect_duration)
    if action.next_direct_crit_bonus:
        durations.append(action.next_direct_crit_duration)
    durations.extend(effect.duration for effect in action.self_effects)
    durations.extend(effect.duration for effect in action.target_effects)
    durations = [value for value in durations if value]
    return max(durations) if durations else None


def _art_mechanics_lines(action) -> list[str]:
    lines = []
    if action.coefficient:
        per_hit = " por golpe" if action.hit_count > 1 else ""
        lines.append(f"⚔️ Dano · {_percent(action.coefficient)}% ATQ{per_hit}")
    if action.hit_count > 1:
        lines.append(f"💥 Atinge · {action.hit_count} vezes")
    if action.heal_coefficient:
        lines.append(f"❤️ Cura · {_percent(action.heal_coefficient)}% ATQ")
    if action.self_barrier_coefficient:
        lines.append(
            f"🛡️ Barreira · {_percent(action.self_barrier_coefficient)}% ATQ "
            f"({action.self_barrier_duration}T)"
        )
    if action.target_barrier_coefficient:
        lines.append(
            f"🛡️ Barreira · {_percent(action.target_barrier_coefficient)}% ATQ "
            f"({action.target_barrier_duration}T)"
        )
    if action.attack_debuff:
        stat = {
            "attack": "ATQ",
            "defense": "DEF",
            "agility": "AGI",
            "healing_received": "Cura recebida",
        }.get(action.effect_stat or "attack", "ATQ")
        lines.append(
            f"🌀 Efeito · −{_percent(action.attack_debuff)}% {stat} ({action.duration}T)"
        )
    if action.native_dot_kind:
        lines.append(
            "☣️ Aplica · "
            + {"poison": "Veneno", "bleed": "Sangramento", "burn": "Queimadura"}.get(
                action.native_dot_kind, action.native_dot_kind
            )
        )
    if action.self_effect_id and action.self_effect_stat:
        stat = {
            "attack": "ATQ",
            "defense": "DEF",
            "agility": "AGI",
            "healing_received": "Cura recebida",
        }.get(action.self_effect_stat, action.self_effect_stat.upper())
        sign = "−" if action.self_effect_kind == "debuff" else "+"
        lines.append(
            f"✨ Em si · {sign}{_percent(action.self_effect_magnitude)}% {stat} "
            f"({action.self_effect_duration}T)"
        )
    lines.extend(_effect_lines(action.self_effects))
    lines.extend(_effect_lines(action.target_effects))
    if action.next_direct_crit_bonus:
        lines.append(
            f"🎯 Próximo Dano Direto · +{action.next_direct_crit_bonus:g}% CRIT "
            f"({action.next_direct_crit_duration}T)"
        )
    if action.crit_bonus_if_target_debuffed:
        lines.append(
            f"💥 Contra alvo com Debuff · +{action.crit_bonus_if_target_debuffed:g}% CRIT"
        )
    distinct_negative_power_modifiers = [
        modifier
        for modifier in action.conditional_modifiers
        if modifier.condition.kind == "target_distinct_normal_negative_effects_at_least"
        and modifier.component == "damage_power"
        and modifier.operation == "add"
    ]
    for modifier in action.conditional_modifiers:
        if (
            modifier.condition.kind == "class_resource_at_least"
            and modifier.condition.resource == "aim"
            and modifier.component == "crit_bonus"
        ):
            lines.append(
                f"🎯 Com {modifier.condition.minimum}+ Miras no alvo no início da ação · "
                f"+{modifier.magnitude:g}% CRIT"
            )
        elif (
            modifier.condition.kind == "class_resource_at_least"
            and modifier.condition.resource == "retaliation"
            and modifier.component == "precision_bonus"
        ):
            lines.append(
                "🛡️ Com Retaliação ativa no início da ação · "
                f"+{modifier.magnitude:g}% PRE"
            )
        elif (
            modifier.condition.kind == "class_resource_at_least"
            and modifier.condition.resource == "retaliation"
            and modifier.component == "attack_debuff"
        ):
            lines.append(
                "🛡️ Com Retaliação ativa no início da ação · "
                f"aplica −{modifier.magnitude * 100:g}% ATQ por {action.duration}T"
            )
        elif (
            modifier.condition.kind == "target_has_normal_negative_effect"
            and modifier.component == "precision_bonus"
        ):
            lines.append(
                "🎯 Contra alvo com DoT ou Debuff normal válido no início da ação · "
                f"+{modifier.magnitude:g}% PRE"
            )
        elif (
            modifier.condition.kind == "target_has_normal_debuff"
            and modifier.component == "crit_bonus"
        ):
            lines.append(
                "💥 Contra alvo com Debuff normal válido no início da ação · "
                f"+{modifier.magnitude:g}% CRIT"
            )
        elif (
            modifier.condition.kind == "class_resource_at_least"
            and modifier.condition.resource == "omen_offensive"
            and modifier.component == "attack_debuff"
        ):
            lines.append(
                "🔮 Ao consumir Presságio Ofensivo do alvo · "
                f"−{_percent(modifier.magnitude)}% Cura recebida ({action.duration}T)"
            )
        elif (
            modifier.condition.kind == "actor_hp_fraction_below"
            and modifier.component == "damage_power"
        ):
            lines.append(
                f"⚔️ Com HP próprio <{_percent(modifier.condition.threshold)}% · "
                f"+{_percent(modifier.magnitude)}% potência"
            )
        elif (
            modifier.condition.kind == "target_hp_fraction_at_most"
            and modifier.component == "crit_bonus"
        ):
            lines.append(
                f"💥 Contra alvo com HP ≤{_percent(modifier.condition.threshold)}% · "
                f"+{modifier.magnitude:g}% CRIT"
            )
    if distinct_negative_power_modifiers:
        per_effect = distinct_negative_power_modifiers[0].magnitude
        maximum = sum(
            (modifier.magnitude for modifier in distinct_negative_power_modifiers),
            start=0,
        )
        lines.append(
            "⚔️ Por tipo distinto de DoT/Debuff normal válido no início · "
            f"+{_percent(per_effect)}% potência · máximo +{_percent(maximum)}%"
        )
    for resource_use in action.resource_uses:
        if resource_use.resource == "aim" and resource_use.consume > 0:
            timing = (
                "após a resolução"
                if resource_use.consume_at == "after_resolution"
                else "no commit"
            )
            lines.append(f"🎯 Consome {resource_use.consume} Miras do alvo {timing}")
    if action.per_bonus_if_target_poisoned:
        lines.append(
            f"🎯 Contra alvo Envenenado · +{action.per_bonus_if_target_poisoned:g}% PRE"
        )
    if action.actor_per_bonus:
        lines.append(f"🎯 PRE na ação · +{action.actor_per_bonus:g}%")
    if action.self_barrier_debuff_magnitude_reduction:
        lines.append(
            "🛡️ Barreira reduz em "
            f"{action.self_barrier_debuff_magnitude_reduction * 100:g}% "
            "a magnitude de Debuffs recebidos."
        )
    chain_key = action.consumes_chain or action.prepares_chain
    if chain_key == CARRASCO_MARCA_DA_MORTE_CHAIN:
        lines.append(
            "☠️ Marca da Morte · próxima Arte direta do Carrasco recebe +12% em 2T"
        )
    elif chain_key == AGOUREIRO_CONDENACAO_CHAIN:
        lines.append(
            "🔮 Condenação · próxima Arte do Agoureiro recebe +20% em 2T"
        )

    if action.manifestation_kind == "triade_encarnada":
        lines.extend(
            (
                "A própria Tríade não altera a última manifestação.",
            )
        )
        target = "Forma da última manifestação válida"
    elif action.target_mode == "self" or _self_barrier_only(action):
        target = "Você"
    elif action.target_mode in {"ally", "ally_or_self"}:
        target = "Você ou Aliado"
    elif action.target_mode == "all_opponents":
        target = "Área"
    elif action.target_mode == "all_allies":
        target = "Todos os Aliados"
    else:
        target = "1 Inimigo"
    duration = duration_line(_art_duration(action))
    lines.extend(
        [
            f"🎯 Alvo · {target}",
            *([duration] if duration else []),
            f"⏳ Recarga · {action.cooldown or action.blocked_opportunities} Rodadas",
        ]
    )
    return lines


# Especificação consolidada 2026-11-26, Parte I §7–§9.
ARTS_TITLE = "🧿 Artes"
ARTS_TEXT = (
    "Uma Arte é um gesto treinado até virar instinto: o corpo lembra antes da cabeça. "
    "Você só consegue manter algumas prontas de cada vez; escolha as que vão com você "
    "para a luta."
)
# v1.65: cada Arte tem o próprio emoji (antes era um por Categoria).
ART_EMOJI = {
    "class_art.sentinela.golpe_de_guarda": "🛡️",
    "class_art.sentinela.quebra_postura": "🪨",
    "class_art.sentinela.muralha_breve": "🧱",
    "class_art.sentinela.impacto_resoluto": "🔨",
    "class_art.sentinela.firmeza": "🏔️",
    "class_art.sentinela.golpe_de_rechaco": "↩️",
    "path_art.sentinela.bastiao.escudo_de_cinzas": "🔘",
    "path_art.sentinela.bastiao.interpor": "🤺",
    "path_art.sentinela.bastiao.contra_golpe": "🥊",
    "path_art.sentinela.bastiao.ultima_muralha": "🏯",
    "path_art.sentinela.devastador.ariete": "🐏",
    "path_art.sentinela.devastador.golpe_de_ruptura": "💣",
    "path_art.sentinela.devastador.abalo": "🌋",
    "path_art.sentinela.devastador.ruptor": "🪓",
    "class_art.errante.corte_veloz": "🗡️",
    "class_art.errante.ferida_profunda": "🩸",
    "class_art.errante.passo_velado": "🌑",
    "class_art.errante.golpe_oportuno": "🪝",
    "class_art.errante.corte_duplo": "✂️",
    "class_art.errante.brecha_mortal": "🕷️",
    "path_art.errante.carrasco.corte_de_execucao": "🪦",
    "path_art.errante.carrasco.hemorragia": "💉",
    "path_art.errante.carrasco.marca_da_morte": "🎴",
    "path_art.errante.carrasco.ceifa": "🗝️",
    "path_art.errante.sabotador.veneno_velado": "🧪",
    "path_art.errante.sabotador.fio_cortado": "🪢",
    "path_art.errante.sabotador.trava_de_passos": "🪤",
    "path_art.errante.sabotador.colapso_preparado": "🪃",
    "class_art.vigia.disparo_preciso": "🎯",
    "class_art.vigia.marca_da_presa": "🐾",
    "class_art.vigia.saraivada": "🌧️",
    "class_art.vigia.olho_da_vigilia": "👁️",
    "class_art.vigia.tiro_calculado": "📐",
    "class_art.vigia.voleio": "🪶",
    "path_art.vigia.atirador.tiro_perfurante": "🏹",
    "path_art.vigia.atirador.fixar_alvo": "📌",
    "path_art.vigia.atirador.rajada_controlada": "💨",
    "path_art.vigia.atirador.disparo_terminal": "🎆",
    "path_art.vigia.rastreador.flecha_serrilhada": "🦷",
    "path_art.vigia.rastreador.laco_de_caca": "🎣",
    "path_art.vigia.rastreador.chuva_de_rastros": "🍂",
    "path_art.vigia.rastreador.predacao_persistente": "🦅",
    "class_art.tecelao.fio_cortante": "🧵",
    "class_art.tecelao.chama_tecida": "🔥",
    "class_art.tecelao.ruptura_da_trama": "🧩",
    "class_art.tecelao.veu_entrelacado": "🌁",
    "class_art.tecelao.geada_tecida": "❄️",
    "class_art.tecelao.surto_do_veu": "🌊",
    "path_art.tecelao.conjurador.estilhaco_do_veu": "🔮",
    "path_art.tecelao.conjurador.incendio_trancado": "🧨",
    "path_art.tecelao.conjurador.convergencia_arcana": "🌠",
    "path_art.tecelao.conjurador.rasgo_conjurado": "🪄",
    "path_art.tecelao.runico.runa_de_guarda": "🔷",
    "path_art.tecelao.runico.runa_de_ruptura": "🔶",
    "path_art.tecelao.runico.runa_de_retorno": "🔁",
    "path_art.tecelao.runico.circulo_runico": "⭕",
    "class_art.oraculo.sinal_funesto": "🔔",
    "class_art.oraculo.vislumbre": "👀",
    "class_art.oraculo.ruina_predita": "🏚️",
    "class_art.oraculo.veu_premonitorio": "🫧",
    "class_art.oraculo.augurio_favoravel": "🕊️",
    "class_art.oraculo.selo_da_queda": "🔏",
    "path_art.oraculo.agoureiro.mau_agouro": "🦇",
    "path_art.oraculo.agoureiro.destino_lento": "🕰️",
    "path_art.oraculo.agoureiro.condenacao": "⛓️",
    "path_art.oraculo.agoureiro.eclipse_previsto": "🌘",
    "path_art.oraculo.invocador.lobo": "🐺",
    "path_art.oraculo.invocador.coruja": "🦉",
    "path_art.oraculo.invocador.urso": "🐻",
    "path_art.oraculo.invocador.triade_encarnada": "🔱",
    "class_art.luminar.fulgor": "☀️",
    "class_art.luminar.renovacao": "🌱",
    "class_art.luminar.egide_solar": "🔰",
    "class_art.luminar.julgamento": "⚖️",
    "class_art.luminar.luz_restauradora": "💫",
    "class_art.luminar.explosao_solar": "💥",
    "path_art.luminar.guardiao.cura_solar": "🩹",
    "path_art.luminar.guardiao.egide_compartilhada": "🤝",
    "path_art.luminar.guardiao.purgacao_luminosa": "🌤️",
    "path_art.luminar.guardiao.aurora_guardia": "🌄",
    "path_art.luminar.inquisidor.lanca_de_luz": "🔦",
    "path_art.luminar.inquisidor.selo_da_penitencia": "📿",
    "path_art.luminar.inquisidor.purga_ardente": "🪔",
    "path_art.luminar.inquisidor.veredito": "🪬",
}
ART_SLOT_NAMES = {1: "Arte I", 2: "Arte II", 3: "Arte III"}
ART_CATEGORY_EMOJI = {
    "Ataque": "⚔️",
    "Efeito": "🌀",
    "Suporte": "✨",
    "Preparação": "🛡️",
    "Manifestação": "🔮",
}
# Regras de Presságio das Artes do Oráculo, mostradas junto da mecânica da Arte.
ART_OMEN_LINES = {
    ORACULO_ART_IDS["augurio_favoravel"]: (
        "Quando um Buff positivo é aplicado com sucesso, a Arte gera Presságio Defensivo no alvo.",
    ),
    ORACULO_ART_IDS["selo_da_queda"]: (
        "Quando um Debuff normal é aplicado com sucesso, a Arte gera Presságio Ofensivo no alvo.",
        "Se o alvo já tinha Presságio Ofensivo, o Dano Direto da Arte fica mais forte.",
    ),
}
_FIELD_LINE = re.compile(r"^(\S+) ([^·]+?) · (.+)$")


def _art_emoji(action) -> str:
    return ART_EMOJI.get(action.id) or ART_CATEGORY_EMOJI.get(_art_category(action), "⚔️")


def _art_description(art_id: str) -> str | None:
    return ART_DESCRIPTIONS.get(art_id)


_CARD_PREFIXES = ("🎯 Alvo ·", "⏳ Recarga ·")


def _split_art_card(mechanics: list[str]) -> tuple[list[str], list[str]]:
    """Separa as linhas do cartão (Dano, Alvo, Recarga) das que vão para a descrição.

    A Arte sem Dano mostra no lugar dele a primeira linha de efeito (Cura, Barreira…).
    """
    alvo = next((line for line in mechanics if line.startswith(_CARD_PREFIXES[0])), None)
    recarga = next((line for line in mechanics if line.startswith(_CARD_PREFIXES[1])), None)
    others = [line for line in mechanics if line not in (alvo, recarga)]
    main = next((line for line in others if line.startswith("⚔️ Dano ·")), None)
    if main is None and others:
        main = others[0]
    extras = [line for line in others if line != main]
    card = [line for line in (main, alvo, recarga) if line]
    return card, extras


def _extra_line_html(line: str) -> str:
    """Linha longa na descrição: sem emoji, com o rótulo curto em negrito."""
    text = line.split(" ", 1)[1] if line and not line[0].isalnum() and " " in line else line
    label, sep, value = text.partition(" · ")
    if sep and len(label) <= 24:
        return f"<b>{escape(label)}</b>: {escape(value)}"
    return escape(text.replace(" · ", ": ", 1))


_STAT_NAMES = (
    (re.compile(r"\bCRIT\b"), "Crítico"),
    (re.compile(r"\b(?:PER|PRE)\b"), "Precisão"),
)
# Rótulos de linhas que só repetem números que a descrição da Arte já conta por extenso.
_REDUNDANT_LABELS = (
    "Duração", "Efeito", "Aplica", "Barreira", "Atinge", "Cura", "Em si", "ATQ", "DEF", "AGI",
    "Precisão", "Crítico", "Esquiva", "Bloqueio", "Cura recebida", "Próximo Dano Direto",
    "Próximo Dano Direto recebido", "Marca da Morte", "Condenação",
)
_FEMININE_RESOURCES = {"Trama", "Urdidura", "Brecha", "Retaliação", "Mira"}


def stat_names(text: str) -> str:
    """Troca siglas de subatributos pelo nome completo (CRIT → Crítico)."""
    for pattern, name in _STAT_NAMES:
        text = pattern.sub(name, text)
    return text


_NUMBER = re.compile(r"\d+(?:[.,]\d+)?")


def _numbers(text: str) -> set[float]:
    return {float(token.replace(",", ".")) for token in _NUMBER.findall(text)}


def _covered_by(description: str, text: str) -> bool:
    """Todos os números da linha já aparecem na descrição da Arte."""
    numbers = _numbers(text)
    return bool(numbers) and numbers <= _numbers(description)


def _turns(text: str) -> str:
    return re.sub(r"\((\d+)T\)", lambda m: f"por {m[1]} turno{'s' if m[1] != '1' else ''}", text)


def _active(name: str) -> tuple[str, str]:
    """(ativa|ativo, a|o) pelo gênero do Recurso."""
    return ("ativa", "a") if name.split()[0] in _FEMININE_RESOURCES else ("ativo", "o")


def _resource_sentence(value: str) -> str:
    """``Gera Trama, ou consome uma Trama ativa: +10%`` vira frases corridas, sem dois pontos."""
    if match := re.match(
        r"^Gera (?P<n>[^,]+?)(?P<w> no alvo)?, ou consome (?:uma?|um) (?P<c>.+?) "
        r"ativ[ao]: (?P<b>.+)$",
        value,
    ):
        gen, cons, bonus = match.group("n"), match.group("c"), match.group("b")
        where = match.group("w") or ""
        ativo, pron = _active(cons)
        sem = "ela" if pron == "a" else "ele"
        return (
            f"Se já houver {cons} {ativo}{where}, a Arte {pron} consome e recebe {bonus}; "
            f"sem {sem}, a Arte gera {gen}{where}."
        )
    sentences = []
    for piece in value.split("; "):
        if match := re.match(r"^Gera (?P<n>.+)$", piece):
            sentences.append(f"A Arte gera {match.group('n')}.")
        elif match := re.match(r"^Consome (?P<n>.+?) no alvo: (?P<b>.+)$", piece):
            n = match.group("n")
            sentences.append(
                f"Se o alvo tiver {n}, a Arte {_active(n)[1]} consome e recebe {match.group('b')}."
            )
        elif match := re.match(r"^Consome (?P<n>.+?) ativ[ao]: (?P<b>.+)$", piece):
            n = match.group("n")
            ativo, pron = _active(n)
            sentences.append(
                f"Se houver {n} {ativo}, a Arte {pron} consome e recebe {match.group('b')}."
            )
        elif match := re.match(r"^Consome (?P<n>.+?): (?P<b>.+)$", piece):
            n = match.group("n")
            sentences.append(
                f"Se houver {n}, a Arte {_active(n)[1]} consome e recebe {match.group('b')}."
            )
        elif match := re.match(r"^Consome (?P<n>.+?) ativ[ao]$", piece):
            n = match.group("n")
            ativo, pron = _active(n)
            sentences.append(f"Se houver {n} {ativo}, a Arte {pron} consome.")
        else:
            sentences.append(piece if piece.endswith(".") else piece + ".")
    return " ".join(sentences)


def _effect_phrase(value: str) -> str:
    """Valor de uma condição (``+5% Crítico``, ``aplica −20% ATQ por 2T``) em verbo e objeto."""
    value = _turns(value)
    if match := re.match(r"^\+(?P<n>[\d.,]+)% (?P<s>.+)$", value):
        what = match.group("s")
        what = what if what.startswith("potência") else f"de {what}"
        return f"a Arte recebe +{match.group('n')}% {what}"
    if match := re.match(r"^[−-](?P<n>[\d.,]+)% (?P<s>.+?) (?P<d>por .+)$", value):
        return f"reduz em {match.group('n')}% o {match.group('s')} do alvo {match.group('d')}"
    return value


def _merge_extra(line: str, description: str = "") -> str:
    """Linha extra da Arte vira frase corrida, para entrar no mesmo parágrafo da descrição.

    Sem dois pontos e sem o formato ``Rótulo: valor``. A linha que só repete números que a
    descrição da Arte já explica é omitida.
    """
    text = stat_names(_extra_line_html(line))
    plain = re.sub(r"</?b>", "", text)
    label, sep, value = plain.partition(": ")
    if label == "Recurso" and sep:
        return _resource_sentence(value)
    if label == "Aplica":
        return ""
    if _covered_by(description, plain):
        return ""
    if not sep:
        return plain if plain.rstrip().endswith((".", "!", "?")) else plain + "."
    if label == "Duração":
        return f"O efeito dura {value.lower()}."
    if label.startswith("Por tipo distinto"):
        bonus, _, maximum = value.partition(" · máximo ")
        bonus = bonus.removesuffix(" potência").strip()
        return (
            "Para cada tipo distinto de DoT ou Debuff normal no alvo no início da ação, a Arte "
            f"recebe {bonus} de potência, até o máximo de {maximum}."
        )
    if label == "Precisão na ação":
        return f"A Arte recebe {value} de Precisão."
    if label in _REDUNDANT_LABELS:
        return _turns(f"{label} {value}") + "."
    return f"{label[:1].upper()}{label[1:]}, {_effect_phrase(value)}."


def _field_html(line: str) -> str:
    """``⚔️ Dano · 110% ATQ`` → ``⚔️ <b>Dano</b> · <code>110% ATQ</code>``."""
    match = _FIELD_LINE.match(line)
    if match is None:
        return escape(line)
    emoji, label, value = match.groups()
    return f"{emoji} <b>{escape(label)}</b> · <code>{escape(value)}</code>"


def art_pages(
    character_class: str, selected_path: str | None = None
) -> tuple[tuple[str, str | None, tuple[str, ...]], ...]:
    """Páginas da tela de Artes: Classe e, se o jogador já escolheu um Caminho, a dele.

    Cada página é ``(título, path_id ou None, ids das Artes em ordem de desbloqueio)``.
    Os Caminhos que o jogador não escolheu ficam ocultos: nem a página aparece.
    """
    all_arts = ACTIVE_ART_IDS_BY_CLASS[character_class]

    def page_arts(path_id: str | None) -> tuple[str, ...]:
        arts = [
            art_id
            for art_id in all_arts
            if (definition := active_art_definition(art_id)) is not None
            and definition.path_id == path_id
        ]
        return tuple(sorted(arts, key=lambda art_id: active_art_definition(art_id).min_level))

    pages = [("Artes da Classe", None, page_arts(None))]
    for path_id, path in PATH_DEFINITIONS.items():
        if path.character_class == character_class and path_id == selected_path:
            pages.append(("Artes do Caminho", path_id, page_arts(path_id)))
    return tuple(pages)


def art_page_of(character_class: str, art_id: str, selected_path: str | None = None) -> int:
    for index, (_, _, arts) in enumerate(art_pages(character_class, selected_path)):
        if art_id in arts:
            return index
    return 0


def _equipped_slot(view: ActiveArtCharacterView, art_id: str) -> int | None:
    return next((entry.slot for entry in view.slots if entry.art_id == art_id), None)


def render_art_root(view: ActiveArtCharacterView, page: int = 0) -> Screen:
    """Artes em 3 páginas (Classe e os dois Caminhos), com os 3 espaços equipados.

    Estados: Bloqueada (🔒) e Desbloqueada ou Equipada (emoji da categoria).
    """
    actions = _actions_for_view(view)
    version = _base36(view.combat_configuration_version)
    equipped_lines = []
    for slot in (1, 2, 3):
        art_id = next((entry.art_id for entry in view.slots if entry.slot == slot), None)
        if art_id in actions:
            # v1.69: Artes Equipadas em monoespaçado.
            equipped_lines.append(
                f"{_art_emoji(actions[art_id])} <code>{escape(actions[art_id].name)}</code>"
            )
        else:
            equipped_lines.append("🚫 <code>Vazio</code>")
    pages = art_pages(view.character_class, view.selected_path)
    page = min(max(page, 0), len(pages) - 1)
    title, path_id, arts = pages[page]
    if path_id is None:
        emoji = CLASS_EMOJI.get(view.character_class, "🧿")
        owner = _class_label(view.character_class)
    else:
        emoji = PATH_DEFINITIONS[path_id].emoji
        owner = PATH_DEFINITIONS[path_id].name
    art_lines = []
    rows = []
    for art_id in arts:
        action = actions[art_id]
        definition = active_art_definition(art_id)
        unlocked = art_id in view.available_art_ids or _equipped_slot(view, art_id) is not None
        # v1.64: na lista de Artes, o emoji da Arte aparece mesmo bloqueada (sem cadeado).
        state = _art_emoji(action)
        status = "Desbloqueada" if unlocked else "Bloqueada"
        # v1.63: cada Arte ocupa 4 linhas, no molde: nome, Nv. X, Status e Desbloqueio.
        # v1.66: a linha Desbloqueio some quando a Arte já está desbloqueada.
        card = [
            f"{state} <b>{escape(action.name)}</b>",
            f"📊 <code>Nv. {definition.min_level}</code>",
            f"🏷️ <b>Status</b> · <code>{status}</code>",
        ]
        if not unlocked:
            card.append(f"🔓 <b>Desbloqueio</b> · <code>Nv. {definition.min_level}</code>")
        art_lines.append("\n".join(card))
        rows.append(
            [
                _button(
                    f"{state} {action.name}",
                    f"art:d:{_base36(_art_index(view, art_id))}:{version}",
                )
            ]
        )
    rows.append(page_nav(page, len(pages), lambda target: f"art:p:{target}"))
    rows.extend(back_home("character:root"))
    parts = [
        f"<b>{escape(ARTS_TITLE)}</b>",
        f"<i>{escape(ARTS_TEXT)}</i>",
        f"📄 <b>Página</b> · <code>{page + 1}/{len(pages)}</code>" if len(pages) > 1 else None,
        f"{emoji} <b>{escape(title)}</b> · <code>{escape(owner)}</code>\n\n"
        + "\n\n".join(art_lines),
        "📜 <b>Artes Equipadas:</b>\n\n" + "\n".join(equipped_lines),
    ]
    # Sem Caminho escolhido há só uma página: a linha "Página" some por completo.
    return Screen(
        "\n\n".join(part for part in parts if part),
        "character",
        _keyboard([row for row in rows if row]),
        parse_mode="HTML",
    )


def art_detail_parts(
    action, art_id: str, unlocked: bool, character_class: str, selected_path: str | None
) -> list[str]:
    """Miolo do detalhe de uma Arte: nome, descrição, cartão e Status.

    Usado pela tela de Artes e pela Doutrina, para as duas ficarem iguais.
    """
    definition = active_art_definition(art_id)
    parts = [f"{_art_emoji(action)} <b>{escape(action.name)}</b>"]
    # Mesmo molde dos Talentos: Nv. X em linha própria, logo abaixo do nome.
    mechanics = _art_mechanics_lines(action)
    resource_line = (
        _art_resource_line(action, character_class, selected_path)
        if art_id not in ART_OMEN_LINES
        else None
    )
    if resource_line:
        mechanics.append(resource_line)
    card, extras = _split_art_card(mechanics)
    extras.extend(ART_OMEN_LINES.get(art_id, ()))
    # v1.4: o cartão traz Dano, Alvo e Recarga, mais Status e Desbloqueio; o resto vai
    # para a descrição.
    description = _art_description(art_id)
    # v1.5: Recurso e demais linhas entram no mesmo parágrafo da descrição.
    # Parágrafo em itálico; da primeira frase com número em diante (dano, alvo, duração,
    # Recurso) vai em negrito, igual aos Talentos.
    sentences = re.split(r"(?<=\.) ", description) if description else []
    start = next(
        (i for i, sentence in enumerate(sentences) if any(ch.isdigit() for ch in sentence)),
        len(sentences),
    )
    flavor = escape(" ".join(sentences[:start]))
    # As linhas extras já vêm com o HTML escapado de ``_merge_extra``.
    mechanics_text = " ".join(
        block
        for block in (
            escape(" ".join(sentences[start:])),
            *(_merge_extra(line, description or "") for line in extras),
        )
        if block
    )
    pieces = [flavor] if flavor else []
    if mechanics_text:
        pieces.append(f"<b>{mechanics_text}</b>")
    parts.append(f"<i>{' '.join(pieces)}</i>")
    parts.append("\n".join(_field_html(line) for line in card))
    about = [_field_html(f"🏷️ Status · {'Desbloqueada' if unlocked else 'Bloqueada'}")]
    # v1.68: o detalhe sempre mostra Desbloqueio; só a lista do menu esconde quando liberada.
    if definition is not None:
        about.append(_field_html(f"🔓 Desbloqueio · Nv. {definition.min_level}"))
    parts.append("\n".join(about))
    return parts


def render_art_detail(view: ActiveArtCharacterView, art_id: str) -> Screen:
    """Detalhe da Arte: a escolha da posição acontece aqui mesmo (§8–§9).

    Não há campo separado de Requisito de Arma: a compatibilidade continua como regra
    do sistema e é verificada ao equipar.
    """
    action = _actions_for_view(view)[art_id]
    art_index = _art_index(view, art_id)
    version = _base36(view.combat_configuration_version)
    equipped_slot = next((entry.slot for entry in view.slots if entry.art_id == art_id), None)
    parts = art_detail_parts(
        action, art_id, art_id in view.available_art_ids, view.character_class, view.selected_path
    )
    unlocked = art_id in view.available_art_ids
    # Arte bloqueada abre só a leitura do detalhe (decisão do autor 2026-11-28).
    rows = []
    if unlocked:
        for slot in (1, 2, 3):
            if slot == equipped_slot:
                rows.append(
                    [
                        _button(
                            f"❌ Desequipar da {ART_SLOT_NAMES[slot]}",
                            f"art:u:{_base36(slot)}:{version}",
                        )
                    ]
                )
            else:
                rows.append(
                    [
                        _button(
                            f"{KEYCAPS[slot - 1]} Equipar na {ART_SLOT_NAMES[slot]}",
                            f"art:s:{_base36(art_index)}:{slot}:{version}",
                        )
                    ]
                )
    page = art_page_of(view.character_class, art_id, view.selected_path)
    rows.extend(back_home(f"art:p:{page}" if page else "art:r"))
    return Screen("\n\n".join(parts), "character", _keyboard(rows), parse_mode="HTML")
