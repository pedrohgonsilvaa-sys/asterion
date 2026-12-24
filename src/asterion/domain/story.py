"""História principal em 6 atos: estados, escolhas e recompensas (regras puras).

Fontes: ``docs/specs/ASTERION_HISTORIA_6_ATOS_ROTEIRO_PROPOSTA_2026-12-23.md`` e
``docs/specs/ASTERION_HISTORIA_ATO_1_TELAS_PROPOSTA_2026-12-24.md`` (aprovados pelo Pedro).

O progresso é um nó em texto:

- ``offer:<missão>``  a missão espera no NPC;
- ``find:<cena>``     a primeira cena (ou o covil) está para ser achada no Desbravar;
- ``screen:<tela>``   uma cena, resposta ou tela extra está aberta;
- ``lair:3.2``        o covil foi achado e o botão dele fica fixo;
- ``report:<missão>`` falta contar ao NPC;
- ``reward:3``        o item do ato espera a escolha no NPC;
- ``meet:3``          Ansel aparece no próximo Desbravar;
- ``done:3``          ato concluído.

As marcas guardam o que o jogador fez. Escolha nunca muda XP, Coroas, item ou inimigo.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from decimal import Decimal
from functools import cache
from importlib import resources

from asterion.domain.economy import ceil_crowns
from asterion.domain.leveling import level_xp
from asterion.domain.rounding import ceil_int

FIND_PERCENT = 25  # cena da missão principal, por Desbravar
FIND_GUARANTEED_AT = 8  # na 8ª exploração a cena aparece com certeza
LAIR_PERCENT = 50  # covil do chefe, por Desbravar
LAIR_SCREEN = "3.2"
LAIR_LABEL = {1: "🚪 Câmara do Poente"}

ACT_REGION = {1: "tdo"}
ACT_REGION_LABEL = {1: "Terras do Ocaso"}
MISSIONS = {
    1: ("Mãos na Fuligem", "1.1", "1.2"),
    2: ("A Patrulha sem Voz", "2.1", "2.2"),
    3: ("Câmara do Poente", "3.1", "3.2"),
}  # missão -> (nome, conversa, primeira cena)
MISSION_EMOJI = "📕"

# Tabela aprovada em 2026-12-24: nível de referência, fração de XP(n), fator de C(n).
_REWARD_LEVEL_OFFSET = {1: 1, 2: 7, 3: 10}
_REWARD_XP = {1: Decimal("0.5"), 2: Decimal("0.5"), 3: Decimal("0.9")}
_REWARD_CROWNS = {1: Decimal(1), 2: Decimal("1.25"), 3: Decimal(2)}


class StoryError(ValueError):
    """A ação não vale para o estado atual (clique antigo ou inválido)."""


@dataclass(frozen=True, slots=True)
class Option:
    label: str
    screen: str
    marks: tuple[str, ...] = ()
    fight: bool = False


@dataclass(frozen=True, slots=True)
class StoryState:
    act: int = 1
    node: str = "offer:1"
    marks: frozenset[str] = frozenset()
    misses: int = 0

    @property
    def kind(self) -> str:
        return self.node.partition(":")[0]

    @property
    def value(self) -> str:
        return self.node.partition(":")[2]


SCENES: dict[str, tuple[Option, ...]] = {
    "1.2": (
        Option("🖐️ Tocar a Marca", "1.2A", fight=True),
        Option("🔎 Contar as Marcas", "1.2B", ("contou",)),
        Option("📣 Chamar por Joel", "1.2C", ("tessa_seguiu",)),
    ),
    "1.3": (
        Option("💧 Dar Água", "1.3A", ("ouviu",)),
        Option("🧣 Perguntar por Joel", "1.3B", ("hesitou",)),
        Option("🧼 Limpar as Mãos", "1.3C", ("suspeita",), fight=True),
    ),
    "1.4": (
        Option("🛤️ Seguir a Estrada", "1.4A", fight=True),
        Option("🪨 Cortar pelas Pedras", "1.4B", ("bolsa",)),
        Option("🏮 Acender o Lampião", "1.4C", ("vael",)),
    ),
    "2.2": (
        # Quem aprendeu o passo com Vael vê a 2.2A, sem luta (``choose``).
        Option("🦶 Entrar no Sulco", "2.2B", fight=True),
        Option("⏳ Esperar a Ronda", "2.2C", ("lenco",)),
        Option("🪨 Atirar uma Pedra", "2.2D", ("brann",), fight=True),
    ),
    "2.3": (
        Option("🪢 Desfazer o Nó", "2.3A", ("no",)),
        Option("🔪 Cortar a Corda", "2.3C", ("corda_cortada",), fight=True),
        Option("👂 Escutar a Porta", "2.3B", ("arranhoes",)),
    ),
    "2.4": (
        Option("📄 Abrir a Folha", "2.4A", ("folha", "suspeita")),
        Option("🧥 Carregar Joel", "2.4B", ("tessa",), fight=True),
        Option("🕯️ Cobrir o Rosto", "2.4C", ("rosto_coberto",)),
    ),
    # Antes do chefe: as três levam à mesma luta. ``linha`` = já viu a cena.
    "3.3": (
        Option("🦶 Parar na Linha", "3.3A", ("linha",)),
        Option("🤲 Mostrar as Mãos", "3.3B", ("linha",)),
        Option("🧣 Dizer um Nome", "3.3C", ("linha",)),
    ),
    # Escolha grande do Ato 1.
    "3.5": (
        Option("🔒 Fechar a Porta", "3.5A", ("porta_fechada",)),
        Option("📝 Deixar Aberta", "3.5B", ("porta_aberta",)),
        Option("🏮 Ouvir Tessa", "3.5C", ("porta_tessa",)),
    ),
}
_LEARNED_STEP = Option("🦶 Entrar no Sulco", "2.2A")
FIGHT_SCREENS = frozenset(
    option.screen for options in SCENES.values() for option in options if option.fight
)
_AFTER_SCENE = {
    "1.2": "screen:1.3", "1.3": "screen:1.4", "1.4": "report:1",
    "2.2": "screen:2.3", "2.3": "screen:2.4", "2.4": "report:2",
    "3.3": "lair:3.2", "3.4": "screen:3.5", "3.5": "report:3",
}


@cache
def _catalog() -> dict:
    path = resources.files("asterion.domain") / "story_act1.json"
    return json.loads(path.read_text(encoding="utf-8"))


def screens() -> dict[str, dict]:
    return _catalog()["screens"]


def diary() -> dict[str, dict]:
    return _catalog()["diary"]


def mission_of(state: StoryState) -> int:
    """Missão em que o jogador está (1 a 3)."""
    return int(state.value[0])


def mission_title(mission: int) -> str:
    return f"{MISSION_EMOJI} {MISSIONS[mission][0]}"


def mission_rewards(act: int, mission: int) -> tuple[int, int]:
    """(XP, Coroas) da missão, pela tabela aprovada em 2026-12-24."""
    level = 10 * (act - 1) + _REWARD_LEVEL_OFFSET[mission]
    xp = ceil_int(_REWARD_XP[mission] * level_xp(level))
    return xp, ceil_crowns(_REWARD_CROWNS[mission], level)


def scene_options(state: StoryState) -> tuple[Option, ...]:
    return SCENES.get(state.value, ()) if state.kind == "screen" else ()


def accept(state: StoryState) -> StoryState:
    if state.kind != "offer":
        raise StoryError("not_offered")
    return replace(state, node=f"find:{MISSIONS[mission_of(state)][2]}", misses=0)


def search(state: StoryState, roll: int) -> StoryState:
    """Um Desbravar na Região do ato. ``roll`` vai de 0 a 99."""
    if state.kind != "find":
        raise StoryError("not_searching")
    if state.value == LAIR_SCREEN:
        found = roll < LAIR_PERCENT
        return replace(state, node=f"lair:{LAIR_SCREEN}") if found else state
    if roll < FIND_PERCENT or state.misses + 1 >= FIND_GUARANTEED_AT:
        return replace(state, node=f"screen:{state.value}", misses=0)
    return replace(state, misses=state.misses + 1)


def choose(state: StoryState, index: int) -> StoryState:
    options = scene_options(state)
    if not 0 <= index < len(options):
        raise StoryError("invalid_option")
    option = options[index]
    if option.screen == "2.2B" and "vael" in state.marks:
        option = _LEARNED_STEP
    return replace(
        state, node=f"screen:{option.screen}", marks=state.marks | frozenset(option.marks)
    )


def _extra_after(scene: str, marks: frozenset[str]) -> str | None:
    if scene == "1.3":
        if "contou" in marks:
            return "1.3D"
        if "tessa_seguiu" in marks:
            return "1.3E"
    if scene == "2.4":
        if "folha" in marks:
            return "2.4E"
        if marks & {"no", "arranhoes", "suspeita"}:
            return "2.4D"
    return None


_EXTRAS = frozenset(("1.3D", "1.3E", "2.4D", "2.4E"))


def needs_fight(state: StoryState) -> bool:
    return state.kind == "screen" and state.value in FIGHT_SCREENS


def proceed(state: StoryState, *, fight_won: bool = False) -> StoryState:
    """Sai de uma resposta ou tela extra. Resposta com luta só sai com a vitória."""
    if state.kind != "screen" or state.value in SCENES:
        raise StoryError("nothing_to_continue")
    if needs_fight(state) and not fight_won:
        raise StoryError("fight_pending")
    scene = state.value[:3]
    if state.value not in _EXTRAS and (extra := _extra_after(scene, state.marks)):
        return replace(state, node=f"screen:{extra}")
    return replace(state, node=_AFTER_SCENE[scene])


def lair_ready(state: StoryState) -> bool:
    """Já viu a cena da soleira: Solo e Grupo abrem a luta direto."""
    return "linha" in state.marks


def enter_lair(state: StoryState, *, group: bool) -> StoryState:
    """Cruza a soleira pela primeira vez: abre a cena de antes da luta."""
    if state.kind != "lair" or lair_ready(state):
        raise StoryError("no_lair")
    marks = state.marks | (frozenset({"em_grupo"}) if group else frozenset())
    return replace(state, node="screen:3.3", marks=marks)


def lair_won(state: StoryState) -> StoryState | None:
    """O chefe caiu. None para quem só veio ajudar."""
    if state.kind in {"find", "lair", "screen"} and state.value[:3] in {"3.2", "3.3"}:
        return replace(state, node="screen:3.4")
    return None


def deliver(state: StoryState) -> StoryState:
    if state.kind != "report":
        raise StoryError("nothing_to_deliver")
    mission = mission_of(state)
    return replace(state, node="reward:3" if mission == 3 else f"offer:{mission + 1}")


def take_reward(state: StoryState) -> StoryState:
    if state.kind != "reward":
        raise StoryError("nothing_to_take")
    return replace(state, node="meet:3")


def meet_ansel(state: StoryState) -> StoryState:
    if state.kind != "meet":
        raise StoryError("nobody_waiting")
    return replace(state, node="done:3")


def diary_moment(state: StoryState) -> tuple[str, str, int | None, bool]:
    """(narração do ato, texto da missão, missão, ainda não aceita) do Diário.

    Os dois primeiros são chaves de ``diary()``; missão None = ato concluído.
    """
    if state.kind in {"meet", "done"}:
        return "done", "", None, False
    mission = mission_of(state)
    act = str(mission)
    if state.kind == "offer":
        return act, "", mission, True
    finished = state.kind in {"report", "reward"} or state.value[:3] in {"3.4", "3.5"}
    return act, f"{act}.report" if finished else act, mission, False


def talk_screen(state: StoryState) -> str:
    """Tela do NPC para receber ou entregar a missão."""
    mission = mission_of(state)
    if state.kind == "offer":
        return MISSIONS[mission][1]
    if state.kind != "report":
        raise StoryError("nothing_to_say")
    if mission == 1:
        return "1.5"
    if mission == 3:
        return "3.6"
    if "folha" in state.marks:
        return "2.5A"
    return "2.5B" if "tessa" in state.marks else "2.5C"


def paid_screen(mission: int, marks: frozenset[str]) -> str:
    if mission == 1:
        return "1.6B" if "bolsa" in marks else "1.6"
    return "2.6"
