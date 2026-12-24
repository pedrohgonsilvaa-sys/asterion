"""Textos e apresentação das Masmorras.

Os textos vêm de ``dungeon_texts_data`` (gerado de docs/rascunhos/TEXTOS_MASMORRAS_v2.md) e
já estão em HTML do Telegram (escapados, em itálico). Solo = run com 1 membro; Grupo = mais.
A variante de abertura e da Derrota com Braseiro roda 1-2-3 pela ordem, nunca por sorteio.
Entrada, Braseiro, Derrota final, Expiração, Abandono e Conclusão (v1.25) têm 3 variantes
(a original + 2 de ``dungeon_texts_variants``), escolhidas pela incursão: a mesma incursão
sempre vê a mesma, e incursões diferentes variam.
"""

from __future__ import annotations

import re
from html import escape

from asterion.bot.boss_phase_texts import PHASE_TEXTS
from asterion.bot.dungeon_texts_data import CREATURE_EMOJI, FAMILY_TEXTS
from asterion.bot.dungeon_texts_variants import EXTRA_TEXTS
from asterion.bot.story_lair_texts import LAIR_TEXTS

# Emoji de criaturas que não aparecem na tabela do documento nem no Desbravar.
_FALLBACK_EMOJI = {"takes_turn": "🐺", "passive": "🐾"}
TEXT_KEYS = (
    "entry",
    "brazier",
    "defeat_final",
    "expired",
    "abandon",
    "completed",
)


def mode_key(solo: bool) -> str:
    return "solo" if solo else "group"


def is_solo(view) -> bool:
    return int(getattr(view, "group_size", 1) or 1) <= 1


def _family(family_id: str) -> dict | None:
    return FAMILY_TEXTS.get(family_id) or LAIR_TEXTS.get(family_id)


def family_texts(family_id: str, key: str, *, solo: bool) -> tuple[str, ...]:
    """Todas as variantes de um texto único (a original primeiro); vazio sem texto."""
    family = _family(family_id)
    if not family:
        return ()
    mode = mode_key(solo)
    extra = EXTRA_TEXTS.get(family_id, {}).get(key, {}).get(mode, ())
    return (family[key][mode], *extra)


def run_salt(view) -> int:
    """Número fixo da incursão (vem do ``run_id``); 0 quando ainda não há incursão."""
    run_id = getattr(view, "run_id", None)
    return int(run_id.int % 997) if hasattr(run_id, "int") else 0


def family_text(family_id: str, key: str, *, solo: bool, salt: int = 0) -> str:
    """Texto único (entry, brazier, defeat_final, expired, abandon, completed); '' sem texto.

    ``salt`` escolhe a variante: fixo dentro da mesma incursão, diferente entre incursões."""
    options = family_texts(family_id, key, solo=solo)
    return options[salt % len(options)] if options else ""


def rotating(options: tuple[str, ...], position: int) -> str:
    """Variante pela posição da vez (1, 2, 3, 1, ...), nunca por sorteio."""
    return options[(max(1, position) - 1) % len(options)]


def combat_opening(family_id: str, ordinal: int, *, solo: bool, salt: int = 0) -> str:
    """Abertura do encontro. ``salt`` (v1.23) muda a variante de uma incursão para outra,
    mas fica fixo dentro da mesma incursão (combate e "Escolha o Alvo" mostram o mesmo)."""
    family = _family(family_id)
    if not family or ordinal not in family["openings"]:
        return ""
    return rotating(family["openings"][ordinal][mode_key(solo)], ordinal + salt)


def defeat_brazier_text(family_id: str, count: int, *, solo: bool) -> str:
    """Derrota com Braseiro: a n-ésima derrota com Braseiro da run (1-2-3-1...)."""
    family = _family(family_id)
    if not family:
        return ""
    return rotating(family["defeat_brazier"][mode_key(solo)], count)


def phase_narration(view) -> str:
    """Narração da última virada de fase do chefe (vazia se ele ainda não virou)."""
    state = getattr(view, "combat", None)
    if state is None:
        return ""
    column = 0 if is_solo(view) else 1
    triggered = set(getattr(state, "phase_triggered_ids", ()))
    for trigger in reversed(tuple(getattr(state, "phase_triggers", ()))):
        if trigger.trigger_id in triggered and trigger.trigger_id in PHASE_TEXTS:
            return PHASE_TEXTS[trigger.trigger_id][column]
    # O Sem-Nome vira pela vida, sem gatilho de fase.
    for fighter in getattr(state, "fighters", {}).values():
        if getattr(fighter, "name", "") != "O Sem-Nome" or fighter.hp <= 0:
            continue
        ratio = fighter.hp / fighter.stats.hp if fighter.stats.hp else 1
        if ratio <= 0.35:
            return PHASE_TEXTS["sem_nome.35"][column]
        if ratio <= 0.70:
            return PHASE_TEXTS["sem_nome.70"][column]
    return ""


def combat_narration(view) -> str:
    """Narração do encontro, em HTML itálico; igual no combate e em "Escolha o Alvo"."""
    phase = phase_narration(view)
    if phase:
        return phase
    salt = run_salt(view)
    opening = combat_opening(
        getattr(view, "family_id", ""),
        int(getattr(view, "ordinal", 0)),
        solo=is_solo(view),
        salt=salt,
    )
    if opening:
        return opening
    environment = str(getattr(view, "environment", "") or "")
    return f"<i>{escape(environment)}</i>" if environment else ""


def _creature_key(table: dict[str, str], name: str) -> str | None:
    if name in table:
        return name
    for key in table:
        base = re.sub(r"\s*\(.*\)$", "", key)
        if base.startswith(name) or name.startswith(base):
            return key
    return None


def enemy_emoji(fighter, family_id: str | None = None, *, prepared: bool = False) -> str:
    """Emoji do cartão: o do jogo quando existe, senão o do documento, senão o marcador."""
    own = creature_own_emoji(fighter, family_id)
    if own:
        return own
    if prepared:
        return "☄️"  # sem emoji próprio (ex.: Prova de Classe): mantém o marcador
    return _FALLBACK_EMOJI["takes_turn"] if fighter.takes_turn else _FALLBACK_EMOJI["passive"]


def creature_own_emoji(fighter, family_id: str | None = None) -> str | None:
    """Emoji próprio da criatura (jogo ou documento); ``None`` quando não tem."""
    from asterion.bot.road_combat_text import creature_emoji_for_name

    game = creature_emoji_for_name(fighter.name)
    if game:
        return game
    tables = (
        [CREATURE_EMOJI.get(family_id, {})] if family_id else list(CREATURE_EMOJI.values())
    )
    for table in tables:
        key = _creature_key(table, fighter.name)
        if key:
            return table[key]
    return None
