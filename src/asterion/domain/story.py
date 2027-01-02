"""História principal em 6 atos: estados, escolhas e recompensas (regras puras).

Fontes: ``docs/specs/ASTERION_HISTORIA_6_ATOS_ROTEIRO_PROPOSTA_2026-12-23.md`` e
``docs/specs/ASTERION_HISTORIA_ATO_<n>_TELAS_PROPOSTA_*.md`` (aprovados pelo Pedro).

O progresso é um nó em texto:

- ``offer:<missão>``  a missão espera no NPC;
- ``find:<cena>``     a primeira cena (ou o covil) está para ser achada no Desbravar;
- ``screen:<tela>``   uma cena, resposta ou tela extra está aberta;
- ``lair:3.2``        o covil foi achado e o botão dele fica fixo;
- ``report:<missão>`` falta contar ao NPC;
- ``reward:3``        o item do ato espera a escolha no NPC;
- ``meet:3``          Ansel aparece no próximo Desbravar (Atos 1 a 5);
- ``done:3``          ato concluído.

Os números de tela se repetem entre os atos ("1.2" existe em todos): catálogo, cenas,
respostas e variantes são sempre do ato em que o jogador está (``StoryState.act``). Um ato
novo entra como dados: uma ficha em ``ACTS``, o catálogo ``story_act<n>.json`` e o covil.

As marcas guardam o que o jogador fez e passam de um ato para o outro. As que controlam o
jogo (cena do covil já vista, entrada em grupo) têm nome próprio em cada ato. Escolha nunca
muda XP, Coroas, item ou inimigo.

Passagem de ato: quem está em ``done:3`` e tem um ato seguinte programado vê o botão da tela
0.1 no hub da Região nova; tocar nele grava o ato novo em ``offer:1``.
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
INTRO_SCREEN = "0.1"  # abertura do ato, no hub da Região (do Ato 2 em diante)
LAIR_SCREEN = "3.2"
ITEM_SCREEN = "3.7"
FINAL_SCREEN = "3.8"
MEET_SCREEN = "3.9"
# Um emoji por missão principal (decisão do autor 2026-12-26).
MISSION_EMOJIS = {
    "Mãos na Fuligem": "🖐️",
    "A Patrulha sem Voz": "🤐",
    "Câmara do Poente": "🌇",
    "Cordas na Névoa": "🌫️",
    "Quem Dorme Embaixo": "💤",
    "Berço da Matriarca": "🌳",
    "A Vila Apagada": "🏚️",
    "O Prumo Torto": "📐",
    "Câmara do Arconte": "🧭",
    "O Pulso sob a Lama": "🫀",
    "Os Registros Manchados": "📋",
    "Câmara da Matriz": "⚙️",
    "O Turno de Hald": "🌉",
    "Os Desvelados": "🗃️",
    "Coração do Colosso": "🏔️",
    "A Casa que Não Chegou": "🧱",
    "A Noite da Convergência": "🌌",
    "Câmara da Regência": "⌛",
}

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
class Variant:
    """Outra versão de uma tela, para quem tem todas as marcas pedidas."""

    screen: str
    needs: tuple[str, ...]
    marks: tuple[str, ...] = ()  # marcas que só esta versão de resposta grava


@dataclass(frozen=True, slots=True)
class Act:
    region: str
    region_label: str
    region_emoji: str
    lair_label: str
    lair_seen: str  # marca: já viu a cena de antes do chefe
    lair_group: str  # marca: cruzou a entrada do covil em grupo
    missions: dict[int, tuple[str, str, str]]  # missão -> (nome, conversa, primeira cena)
    reports: dict[int, str]  # missão -> tela de entrega
    paid: dict[int, str]  # missão -> tela de recompensa
    scenes: dict[str, tuple[Option, ...]]
    after: dict[str, str]  # cena -> nó seguinte
    # tela -> versões, em ordem: vale a primeira com todas as marcas; nenhuma, a própria.
    variants: dict[str, tuple[Variant, ...]]
    # cena -> telas extras depois da resposta, em ordem (basta uma das marcas).
    extras: dict[str, tuple[tuple[str, frozenset[str]], ...]]
    # Cenas em que aparecem TODAS as extras que valem, em ordem, e não só a primeira.
    chained: frozenset[str] = frozenset()
    # Primeira tela do epílogo: vem depois da recompensa final, no lugar do encontro.
    epilogue: str | None = None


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


_AFTER_SCENE = {
    "1.2": "screen:1.3", "1.3": "screen:1.4", "1.4": "report:1",
    "2.2": "screen:2.3", "2.3": "screen:2.4", "2.4": "report:2",
    "3.3": "lair:3.2", "3.4": "screen:3.5", "3.5": "report:3",
}

_ACT1 = Act(
    region="tdo",
    region_label="Terras do Ocaso",
    region_emoji="🌘",
    lair_label="🚪 Câmara do Poente",
    lair_seen="linha",
    lair_group="em_grupo",
    missions={
        1: ("Mãos na Fuligem", "1.1", "1.2"),
        2: ("A Patrulha sem Voz", "2.1", "2.2"),
        3: ("Câmara do Poente", "3.1", "3.2"),
    },
    reports={1: "1.5", 2: "2.5", 3: "3.6"},
    paid={1: "1.6", 2: "2.6", 3: FINAL_SCREEN},
    scenes={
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
            # Quem aprendeu o passo com Vael vê a 2.2A, sem luta (``variants``).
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
    },
    after=_AFTER_SCENE,
    variants={
        "2.2B": (Variant("2.2A", ("vael",)),),
        "2.5": (
            Variant("2.5A", ("folha",)),
            Variant("2.5B", ("tessa",)),
            Variant("2.5C", ()),
        ),
        "1.6": (Variant("1.6B", ("bolsa",)),),
    },
    extras={
        "1.3": (
            ("1.3D", frozenset({"contou"})),
            ("1.3E", frozenset({"tessa_seguiu"})),
        ),
        "2.4": (
            ("2.4E", frozenset({"folha"})),
            ("2.4D", frozenset({"no", "arranhoes", "suspeita"})),
        ),
    },
)

_A2_CORDAS = (
    Option("👃 Perguntar do Cheiro", "1.3A", ("resina",)),
    Option("🌿 Culpar as Raízes", "1.3B", ("raizes",)),
    Option("🧥 Deixar o Casaco", "1.3C", ("faca",), fight=True),
)
_A2_CORDOEIRO = (
    Option("🪑 Sentar e Esperar", "1.4A", ("orsk_livre",)),
    Option("🪢 Pedir um Nó", "1.4B", ("orsk_livre",)),
    Option("⛓️ Levar até Dara", "1.4C", ("orsk_expulso",)),
)
_A2_RAIZES = (
    Option("🪓 Abrir a Estrada", "3.5A", ("estrada_aberta",)),
    Option("📝 Copiar os Nomes", "3.5B", ("nomes_copiados",)),
    Option("🧭 Contornar o Berço", "3.5C", ("berco_contornado",)),
)

_ACT2 = Act(
    region="vde",
    region_label="Vales dos Enforcados",
    region_emoji="🪢",
    lair_label="🌳 Berço da Matriarca",
    lair_seen="a2_velha",
    lair_group="a2_em_grupo",
    missions={
        1: ("Cordas na Névoa", "1.1", "1.2"),
        2: ("Quem Dorme Embaixo", "2.1", "2.2"),
        3: ("Berço da Matriarca", "3.1", "3.2"),
    },
    reports={1: "1.5", 2: "2.5", 3: "3.6"},
    paid={1: "1.6", 2: "2.6", 3: FINAL_SCREEN},
    scenes={
        "1.2": (
            Option("🪢 Puxar a Corda", "1.2A", fight=True),
            Option("🔎 Examinar as Pontas", "1.2B", ("corte",)),
            Option("📣 Atravessar Chamando", "1.2C", ("ponte",)),
        ),
        "1.3": _A2_CORDAS,
        "1.3D": _A2_CORDAS,
        "1.4": _A2_CORDOEIRO,
        "1.4D": _A2_CORDOEIRO,
        "2.2": (
            Option("🗣️ Ler os Nomes", "2.2A", fight=True),
            Option("🔎 Procurar Ilse", "2.2B", ("ilse",)),
            Option("🏮 Aproximar a Lanterna", "2.2C"),
        ),
        "2.3": (
            Option("🤲 Passar a Placa", "2.3A", ("confiou",)),
            Option("✋ Encostar a Placa", "2.3B", fight=True),
            Option("🧗 Buscar Outra Entrada", "2.3C", ("suspeita",)),
        ),
        "2.4": (
            Option("📓 Levar o Caderno", "2.4A", ("caderno",)),
            Option("🍂 Deixar Como Está", "2.4B", ("segredo",)),
            Option("🔥 Queimar a Palha", "2.4C", ("fogo",), fight=True),
        ),
        "3.3": (
            Option("🌿 Pousar a Arma", "3.3A", ("a2_velha",)),
            Option("🗣️ Falar de Ilse", "3.3B", ("a2_velha",)),
            Option("🌑 Ir pela Sombra", "3.3C", ("a2_velha",)),
        ),
        "3.5": _A2_RAIZES,
        "3.5D": _A2_RAIZES,
    },
    after=_AFTER_SCENE,
    variants={
        # Conversa: a porta escolhida no Ato 1; com Tessa, o que se fez com Joel.
        "1.1": (
            Variant("1.1A", ("porta_fechada",)),
            Variant("1.1B", ("porta_aberta",)),
            Variant("1.1D", ("porta_tessa", "folha")),
            Variant("1.1E", ("porta_tessa", "rosto_coberto")),
            Variant("1.1C", ("porta_tessa",)),
            Variant("1.1A", ()),
        ),
        "1.3": (Variant("1.3D", ("corte",)),),
        "1.4": (Variant("1.4D", ("resina",)), Variant("1.4D", ("faca",))),
        "1.4B": (Variant("1.4E", ("no",), ("suspeita",)),),
        "1.5": (
            Variant("1.5D", ("orsk_expulso", "raizes")),
            Variant("1.5C", ("raizes",)),
            Variant("1.5B", ("orsk_expulso",)),
            Variant("1.5A", ()),
        ),
        "1.6": (Variant("1.6B", ("ponte",)),),
        "2.5": (
            Variant("2.5D", ("fogo",)),
            Variant("2.5C", ("segredo",)),
            Variant("2.5B", ("orsk_expulso",)),
            Variant("2.5A", ()),
        ),
        "3.3B": (Variant("3.3D", ("ilse",)),),
        "3.5": (Variant("3.5D", ("porta_tessa",)),),
        "3.5C": (Variant("3.5E", ("orsk_expulso",)),),
    },
    extras={},
)

_A3_APRENDIZ = (
    Option("🗺️ Abrir o Mapa", "1.4A", ("brisa_exposta",)),
    Option("✏️ Entregar o Lápis", "1.4B", ("brisa_ajuda",)),
    Option("📐 Falar com Talen", "1.4C", ("talen_deve",)),
)
_A3_OBSERVATORIO = (
    Option("🚶 Seguir o Prumo", "2.2A"),
    Option("✋ Segurar o Fio", "2.2B", fight=True),
    Option("👁️ Fechar os Olhos", "2.2C"),
)
_A3_LIVRO = (
    Option("📓 Comparar a Letra", "2.3A", ("suspeita",)),
    Option("📖 Ler as Medições", "2.3B", ("medicoes",)),
    Option("📚 Levar o Livro", "2.3C", ("livro",), fight=True),
)
_A3_FOGUEIRA = (
    Option("⚖️ Perguntar quem Paga", "2.4A", ("limite",)),
    Option("🔥 Dizer que Faria", "2.4B", ("espelho",)),
    Option("🍞 Perguntar da Perda", "2.4C", ("casa",)),
)
_A3_LINHAS = (
    Option("📏 Parar na Linha", "3.3A", ("a3_medida",)),
    Option("🦶 Pisar Fora", "3.3B", ("a3_medida",)),
    Option("🗣️ Dizer o Lugar", "3.3C", ("a3_medida",)),
)

_ACT3 = Act(
    region="nareth",
    region_label="Planícies de Nareth",
    region_emoji="🌾",
    lair_label="🧭 Câmara do Arconte",
    lair_seen="a3_medida",
    lair_group="a3_em_grupo",
    missions={
        1: ("A Vila Apagada", "1.1", "1.2"),
        2: ("O Prumo Torto", "2.1", "2.2"),
        3: ("Câmara do Arconte", "3.1", "3.2"),
    },
    reports={1: "1.5", 2: "2.5", 3: "3.6"},
    paid={1: "1.6", 2: "2.6", 3: FINAL_SCREEN},
    scenes={
        "1.2": (
            Option("🧵 Esticar um Cordel", "1.2A", ("cordel",)),
            Option("🧮 Pedir a Conta", "1.2B", ("chute",)),
            Option("🛞 Seguir os Sulcos", "1.2C", fight=True),
        ),
        "1.3": (
            Option("🪜 Descer ao Poço", "1.3A", fight=True),
            Option("❓ Perguntar da Ajuda", "1.3B", ("raspado",)),
            Option("🚶 Levar os Fortes", "1.3C", ("segunda_viagem",)),
        ),
        "1.4": _A3_APRENDIZ,
        "1.4D": _A3_APRENDIZ,
        "2.2": _A3_OBSERVATORIO,
        "2.2D": _A3_OBSERVATORIO,
        "2.3": _A3_LIVRO,
        "2.3D": _A3_LIVRO,
        "2.4": _A3_FOGUEIRA,
        "2.4D": _A3_FOGUEIRA,
        "3.3": _A3_LINHAS,
        "3.3D": _A3_LINHAS,
        # Escolha grande do Ato 3.
        "3.5": (
            Option("📣 Falar na Praça", "3.5A", ("verdade_praca",)),
            Option("🕯️ Lacrar a Folha", "3.5B", ("verdade_lacrada",)),
            Option("🧭 Chamar as Rotas", "3.5C", ("verdade_rotas",)),
        ),
    },
    after=_AFTER_SCENE,
    variants={
        # Conversa: o que o jogador fez com Joel no Ato 1.
        "1.1": (
            Variant("1.1B", ("folha",)),
            Variant("1.1C", ("rosto_coberto",)),
            Variant("1.1A", ()),
        ),
        "1.4": (Variant("1.4D", ("raspado",)),),
        "1.4A": (Variant("1.4E", ("raspado",)),),
        "1.5": (
            Variant("1.5D", ("berco_contornado", "orsk_expulso")),
            Variant("1.5C", ("berco_contornado",)),
            Variant("1.5B", ("nomes_copiados",)),
            Variant("1.5A", ()),
        ),
        "2.1": (Variant("2.1B", ("orsk_expulso",)), Variant("2.1A", ())),
        "2.2": (Variant("2.2D", ("cordel",)),),
        "2.2C": (Variant("2.2E", ("brisa_ajuda",)),),
        "2.3": (Variant("2.3D", ("suspeita",)),),
        "2.4": (Variant("2.4D", ("chute",)),),
        "2.5": (Variant("2.5B", ("livro",)), Variant("2.5A", ())),
        "3.1": (
            Variant("3.1A", ("brisa_ajuda",)),
            Variant("3.1B", ("brisa_exposta",)),
            Variant("3.1C", ()),
        ),
        "3.3": (Variant("3.3D", ("medicoes",)),),
        "3.5A": (Variant("3.5D", ("talen_deve",)),),
        "3.5B": (Variant("3.5E", ("talen_deve",)),),
        "3.5C": (Variant("3.5F", ("talen_deve",)),),
        "3.6": (Variant("3.6B", ("segunda_viagem",)), Variant("3.6A", ())),
    },
    extras={},
)

_A4_CASA = (
    Option("🤝 Pegar na Mão", "1.3A", ("miro_ouve",)),
    Option("❓ Perguntar a Edda", "1.3B", ("edda_sabe",)),
    Option("🍞 Chamar Ansel", "1.3C", ("ajuste", "suspeita")),
)
_A4_FICHAS = (
    Option("📜 Ler os Nomes", "2.3A", ("nomes",)),
    Option("🔧 Procurar Desligar", "2.3B", ("desligar",)),
    Option("👀 Vigiar os Outros", "2.3C", ("pagina", "suspeita")),
)
_A4_PEDIDO = (
    Option("🤞 Prometer Tentar", "2.4A", ("prometeu",)),
    Option("💬 Dizer a Verdade", "2.4B", ("despedida",)),
    Option("🚶 Passar em Silêncio", "2.4C", ("edda_silencio",), fight=True),
)

_ACT4 = Act(
    region="varzeas",
    region_label="Várzeas Carmesins",
    region_emoji="🥀",
    lair_label="⚙️ Câmara da Matriz",
    lair_seen="a4_triagem",
    lair_group="a4_em_grupo",
    missions={
        1: ("O Pulso sob a Lama", "1.1", "1.2"),
        2: ("Os Registros Manchados", "2.1", "2.2"),
        3: ("Câmara da Matriz", "3.1", "3.2"),
    },
    reports={1: "1.5", 2: "2.5", 3: "3.6"},
    paid={1: "1.6", 2: "2.6", 3: FINAL_SCREEN},
    scenes={
        "1.2": (
            Option("🌬️ Respirar Junto", "1.2A", ("ritmo",)),
            Option("🪨 Quebrar o Cano", "1.2B", ("cano_quebrado",), fight=True),
            Option("👀 Seguir o Cano", "1.2C", ("ramal",)),
        ),
        "1.3": _A4_CASA,
        "1.3D": _A4_CASA,
        "1.3E": _A4_CASA,
        "1.4": (
            Option("🚪 Ficar na Soleira", "1.4A", ("edda_deve",)),
            Option("🗣️ Contar quem é", "1.4B", fight=True),
            Option("🔑 Chamar Morn", "1.4C", ("edda_levada",)),
        ),
        "2.2": (
            # Quem aprendeu o ritmo no cano vê a 2.2D, sem luta (``variants``).
            Option("🛏️ Deitar na Maca", "2.2A", fight=True),
            Option("🏮 Apagar as Luzes", "2.2B"),
            Option("🧺 Desarrumar Macas", "2.2C", fight=True),
        ),
        "2.3": _A4_FICHAS,
        "2.3D": _A4_FICHAS,
        "2.4": _A4_PEDIDO,
        "2.4D": _A4_PEDIDO,
        "2.4E": _A4_PEDIDO,
        "3.3": (
            Option("📣 Ler o Aviso", "3.3A", ("a4_triagem",)),
            Option("⏳ Esperar um Pulso", "3.3B", ("a4_triagem",)),
            Option("🗄️ Fechar o Registro", "3.3C", ("a4_triagem",)),
        ),
        # Escolha grande do Ato 4.
        "3.5": (
            Option("🗄️ Guardar no Porto", "3.5A", ("hemaris_porto",)),
            Option("🗝️ Lacrar e Afundar", "3.5B", ("hemaris_lacrado",)),
            Option("🫂 Dar às Famílias", "3.5C", ("hemaris_casas",)),
        ),
    },
    # Depois da placa vem a noite (3.0) e só então a escolha grande.
    after={**_AFTER_SCENE, "3.4": "screen:3.0", "3.0": "screen:3.5"},
    variants={
        # Conversa: o que o jogador fez com a verdade no Ato 3.
        "1.1": (
            Variant("1.1B", ("verdade_lacrada",)),
            Variant("1.1C", ("verdade_rotas",)),
            Variant("1.1A", ()),
        ),
        "1.3": (Variant("1.3D", ("cano_quebrado",)), Variant("1.3E", ("ramal",))),
        "1.5": (
            Variant("1.5D", ("edda_levada", "ajuste")),
            Variant("1.5C", ("ajuste",)),
            Variant("1.5B", ("edda_levada",)),
            Variant("1.5A", ()),
        ),
        "1.6": (Variant("1.6B", ("ramal",)),),
        "2.1": (
            Variant("2.1B", ("verdade_lacrada",)),
            Variant("2.1C", ("verdade_rotas",)),
            Variant("2.1A", ()),
        ),
        "2.2A": (Variant("2.2D", ("ritmo",)),),
        "2.3": (Variant("2.3D", ("suspeita",)),),
        "2.4": (Variant("2.4E", ("edda_levada",)), Variant("2.4D", ("edda_sabe",))),
        "2.4B": (Variant("2.4F", ("edda_levada",)),),
        "2.5": (Variant("2.5B", ("pagina",)), Variant("2.5A", ())),
        "3.0": (
            Variant("3.0E", ("despedida", "miro_ouve")),
            Variant("3.0B", ("despedida",)),
            Variant("3.0C", ("prometeu",)),
            Variant("3.0A", ()),
        ),
        "3.1": (Variant("3.1B", ("miro_ouve",)), Variant("3.1A", ())),
        "3.3A": (Variant("3.3D", ("desligar",)),),
        "3.5B": (Variant("3.5D", ("nomes",)),),
        "3.6": (Variant("3.6B", ("edda_levada",)), Variant("3.6A", ())),
    },
    extras={},
)

_A5_PAPEL = (
    Option("📜 Mostrar as Ordens", "1.3A", ("hald_sabe",)),
    Option("✒️ Preencher a Branca", "1.3B", ("ordem_falsa",)),
    Option("🔥 Queimar as Três", "1.3C", ("cinzas",)),
)
_A5_CABO = (
    Option("🏠 Correr ao Abrigo", "1.4A", ("cabo_abrigo", "hald_morto"), fight=True),
    Option("🌉 Correr ao Turno", "1.4B", ("cabo_turno", "hald_vivo")),
    # Quem segura junto depende das marcas: as versões da resposta gravam o resto (``variants``).
    Option("🪢 Amarrar em Mim", "1.4C"),
)
_A5_MAO = (
    Option("🤲 Entregar e Perguntar", "3.5A", ("placas_entregues",)),
    Option("✊ Fechar a Mão", "3.5B", ("mao_fechada",)),
    Option("🧣 Passar a Tessa", "3.5C", ("placas_tessa",)),
)
_HEMARIS = frozenset({"hemaris_porto", "hemaris_lacrado", "hemaris_casas"})

_ACT5 = Act(
    region="altos",
    region_label="Altos Cinéreos",
    region_emoji="🌋",
    lair_label="🏔️ Coração do Colosso",
    lair_seen="a5_carga",
    lair_group="a5_em_grupo",
    missions={
        1: ("O Turno de Hald", "1.1", "1.2"),
        2: ("Os Desvelados", "2.1", "2.2"),
        3: ("Coração do Colosso", "3.1", "3.2"),
    },
    reports={1: "1.5", 2: "2.5", 3: "3.6"},
    paid={1: "1.6", 2: "2.6", 3: FINAL_SCREEN},
    scenes={
        "1.2": (
            Option("🧍 Entrar na Formação", "1.2A", ("formacao",)),
            Option("📣 Dar uma Ordem", "1.2B", fight=True),
            Option("📋 Perguntar quem Rendeu", "1.2C", ("avo",)),
        ),
        "1.3": _A5_PAPEL,
        "1.3D": _A5_PAPEL,
        "1.4": _A5_CABO,
        "1.4D": _A5_CABO,
        "2.2": (
            Option("📦 Tirar em Ordem", "2.2A", ("datas",)),
            Option("🪓 Derrubar a Estante", "2.2B", fight=True),
            Option("🔎 Procurar a Falta", "2.2C", ("suspeita",)),
        ),
        "2.3": (
            Option("📣 Guardar o Manifesto", "2.3A", ("manifesto",)),
            Option("🗒️ Guardar a Nota", "2.3B", ("regencia",)),
            Option("🗂️ Deixar as Duas", "2.3C", ("as_duas",)),
        ),
        "2.4": (
            Option("🙅 Negar ser Ele", "2.4A", ("abalado",)),
            Option("🛟 Defender Ansel", "2.4B", ("abalado",)),
            Option("❓ Perguntar por Ele", "2.4C", ("pao",)),
        ),
        # Quem já suspeitava ouve tudo (``variants``).
        "2.4D": (
            Option("👀 Admitir a Desconfiança", "2.4E", ("preparado",)),
            Option("🛟 Defender Ansel", "2.4B", ("abalado",)),
            Option("❓ Perguntar por Ele", "2.4C", ("pao",)),
        ),
        "3.3": (
            Option("🔎 Seguir o Peso", "3.3A", ("a5_carga",)),
            Option("📣 Dispensar o Turno", "3.3B", ("a5_carga",)),
            Option("🧗 Subir pelo Braço", "3.3C", ("a5_carga",)),
        ),
        # Escolha grande do Ato 5.
        "3.5": _A5_MAO,
        "3.5D": _A5_MAO,
        "3.5E": _A5_MAO,
        "3.5F": _A5_MAO,
        "3.5G": _A5_MAO,
        "3.5H": _A5_MAO,
    },
    after={**_AFTER_SCENE, "3.4": "screen:3.0", "3.0": "screen:3.5"},
    variants={
        # Conversa: o que o jogador fez com os registros no Ato 4.
        "1.1": (
            Variant("1.1B", ("hemaris_lacrado",)),
            Variant("1.1C", ("hemaris_casas",)),
            Variant("1.1A", ()),
        ),
        "1.3": (Variant("1.3D", ("avo",)),),
        "1.4": (Variant("1.4D", ("cinzas",)),),
        "1.4C": (
            Variant("1.4E", ("formacao",), ("cabo_dois", "hald_vivo")),
            Variant("1.4F", ("hald_sabe",), ("cabo_dois", "hald_vivo")),
            Variant("1.4C", (), ("cabo_caiu", "hald_morto")),
        ),
        "1.5": (
            Variant("1.5D", ("cabo_dois",)),
            Variant("1.5B", ("cabo_turno",)),
            Variant("1.5C", ("cabo_caiu",)),
            Variant("1.5A", ()),
        ),
        "1.6": (Variant("1.6B", ("hald_vivo",)),),
        "2.1": (Variant("2.1B", ("ordem_falsa",)), Variant("2.1A", ())),
        "2.4": (Variant("2.4D", ("suspeita",)),),
        "2.5": (
            Variant("2.5B", ("hemaris_lacrado",)),
            Variant("2.5C", ("hemaris_casas",)),
            Variant("2.5A", ()),
        ),
        "3.0": (
            Variant("3.0B", ("folha",)),
            Variant("3.0C", ("tessa",)),
            Variant("3.0A", ()),
        ),
        "3.1": (Variant("3.1B", ("hald_vivo",)), Variant("3.1A", ())),
        "3.5": (
            Variant("3.5G", ("confiou", "limite")),
            Variant("3.5H", ("confiou", "espelho")),
            Variant("3.5D", ("limite",)),
            Variant("3.5E", ("espelho",)),
            Variant("3.5F", ("confiou",)),
        ),
        "3.6": (
            Variant("3.6B", ("mao_fechada",)),
            Variant("3.6C", ("placas_tessa",)),
            Variant("3.6A", ()),
        ),
        "3.9": (Variant("3.9B", ("mao_fechada",)), Variant("3.9C", ("placas_tessa",))),
    },
    extras={
        "2.3": (
            ("2.3D", frozenset({"verdade_praca"})),
            ("2.3E", frozenset({"verdade_lacrada"})),
            ("2.3F", frozenset({"verdade_rotas"})),
        ),
        "2.4": (("2.4F", frozenset({"ouviu"})),),
        "3.4": (("3.4B", _HEMARIS),),
        "3.0": (("3.0D", frozenset({"hesitou"})),),
        "3.5": (
            ("3.5I", frozenset({"suspeita", "preparado"})),
            ("3.5J", frozenset({"placas_entregues", "mao_fechada", "placas_tessa"})),
        ),
    },
)

_A6_ALICERCE = (
    Option("🥾 Pisar nas Pegadas", "1.2A", ("cheiro",)),
    Option("🪜 Subir a Escada", "1.2B", fight=True),
    Option("🪨 Deixar uma Marca", "1.2C", ("marca_nova",)),
)
_A6_NOITE = (
    Option("📜 Ler quem Mandou", "2.3A"),
    Option("🪓 Ler quem Sabotou", "2.3B"),
    Option("🕯️ Ler o Plantão", "2.3C"),
)
_A6_ENTRADA = (
    # Antes do chefe: as três levam à mesma luta. ``a6_ordem`` = já viu a cena.
    Option("🏠 Chamar pela Filha", "3.3A", ("a6_ordem",)),
    Option("⌛ Ir ao Regente", "3.3B", ("a6_ordem",)),
    Option("🤲 Segurar Ansel", "3.3C", ("a6_ordem",)),
)
_A6_MAO = (
    Option("🤝 Puxar", "3.0A", ("ansel_puxado", "ansel_voltou")),
    Option("🍃 Soltar", "3.0B", ("ansel_solto", "ansel_partiu")),
    # Voltar ou partir depende de quem recebe a mão: as versões gravam (``variants``).
    Option("🧣 Dar a Tessa", "3.0C", ("ansel_tessa",)),
)
_A6_ORDEM = (
    Option("🕊️ Podem Parar", "3.5A", ("ordem_parar",)),
    Option("🔥 Agora É Conosco", "3.5B", ("ordem_nossa",)),
    Option("🗣️ Não Obedeçam", "3.5C", ("ordem_ninguem",)),
)

_ACT6 = Act(
    region="confins",
    region_label="Confins do Véu",
    region_emoji="🌫️",
    lair_label="⌛ Câmara da Regência",
    lair_seen="a6_ordem",
    lair_group="a6_em_grupo",
    missions={
        1: ("A Casa que Não Chegou", "1.1", "1.2"),
        2: ("A Noite da Convergência", "2.1", "2.2"),
        3: ("Câmara da Regência", "3.1", "3.2"),
    },
    reports={1: "1.5", 2: "2.5", 3: "3.6"},
    paid={1: "1.6", 2: "2.6", 3: FINAL_SCREEN},
    scenes={
        "1.2": _A6_ALICERCE,
        "1.2D": _A6_ALICERCE,
        "1.3": (
            Option("🍞 Perguntar por Ansel", "1.3A", ("lis",)),
            Option("🌱 Perguntar da Vida", "1.3B", ("hoje",)),
            Option("🪨 Mostrar as Frases", "1.3C", fight=True),
        ),
        "1.4": (
            Option("✊ Bater e Esperar", "1.4A", ("cantiga",)),
            Option("🚪 Abrir a Porta", "1.4B", ("brinquedo",), fight=True),
            Option("🍃 Encostar a Testa", "1.4C", ("deixou_ir",)),
        ),
        "2.0": (
            Option("🗣️ Dizer as Frases", "2.0A", ("vozes",)),
            Option("🚶 Ir na Frente", "2.0B", ("sozinho",), fight=True),
            Option("🧣 Seguir Tessa", "2.0C"),
        ),
        "2.3": _A6_NOITE,
        "2.3D": _A6_NOITE,
        "2.4": (
            Option("🥣 Sentar à Mesa", "2.4A", ("sentou",)),
            Option("🪨 Desfazer o Círculo", "2.4B", ("circulo",), fight=True),
            Option("🎁 Deixar Algo", "2.4C", ("presente",)),
        ),
        "3.3": _A6_ENTRADA,
        "3.3D": _A6_ENTRADA,
        "3.3E": _A6_ENTRADA,
        # Penúltima escolha: a mão de Ansel.
        "3.0": _A6_MAO,
        "3.0D": _A6_MAO,
        # Escolha final: a nova ordem.
        "3.5": _A6_ORDEM,
        "3.5D": _A6_ORDEM,
    },
    after={
        "1.2": "screen:1.0", "1.0": "screen:1.3", "1.3": "screen:1.4", "1.4": "report:1",
        "2.2": "screen:2.0", "2.0": "screen:2.3", "2.3": "screen:2.7", "2.7": "screen:2.4",
        "2.4": "report:2",
        "3.3": "lair:3.2", "3.4": "screen:3.0", "3.0": "screen:3.5", "3.5": "report:3",
        # Epílogo: uma tela por ato e a última.
        **{f"4.{number}": f"screen:4.{number + 1}" for number in range(1, 8)},
        "4.8": "done:3",
    },
    variants={
        # Abertura e conversa: o que o jogador fez com a sexta placa no Ato 5.
        "0.1": (Variant("0.1B", ("mao_fechada",)), Variant("0.1C", ("placas_tessa",))),
        "1.1": (
            Variant("1.1B", ("mao_fechada",)),
            Variant("1.1C", ("placas_tessa",)),
            Variant("1.1A", ()),
        ),
        "1.2": (Variant("1.2D", ("casa",)),),
        "1.5": (
            Variant("1.5B", ("brinquedo",)),
            Variant("1.5C", ("cantiga",)),
            Variant("1.5A", ()),
        ),
        "2.2": (Variant("2.2B", ("mao_fechada",)), Variant("2.2B", ("placas_tessa",))),
        # Quem chega ao Nó (``extras`` de "2.2").
        "2.2D": (Variant("2.2E", ("segredo",)),),
        "2.2F": (Variant("2.2G", ("brisa_exposta",)),),
        "2.2K": (
            Variant("2.2H", ("despedida",)),
            Variant("2.2I", ("edda_deve",)),
            Variant("2.2J", ("prometeu",)),
        ),
        "2.2M": (Variant("2.2L", ("hald_vivo",)),),
        "2.3": (Variant("2.3D", ("datas",)),),
        "2.3A": (Variant("2.3E", ("regencia",)),),
        "2.3B": (Variant("2.3F", ("manifesto",)),),
        "2.3C": (Variant("2.3G", ("as_duas",)),),
        "2.4A": (Variant("2.4D", ("abalado",)),),
        "2.4C": (Variant("2.4F", ("brinquedo",)), Variant("2.4G", ("lenco",))),
        "2.5": (
            Variant("2.5B", ("sozinho",)),
            Variant("2.5C", ("circulo",)),
            Variant("2.5A", ()),
        ),
        "3.3": (Variant("3.3D", ("mao_fechada",)), Variant("3.3E", ("placas_tessa",))),
        "3.3A": (Variant("3.3F", ("lis",)), Variant("3.3G", ("cantiga",))),
        "3.3C": (Variant("3.3H", ("presente",)), Variant("3.3I", ("cheiro",))),
        "3.4": (Variant("3.4B", ("vozes",)),),
        "3.0": (Variant("3.0D", ("sentou",)),),
        "3.0A": (Variant("3.0E", ("hoje",)),),
        "3.0B": (Variant("3.0F", ("deixou_ir",)),),
        "3.0C": (
            Variant("3.0G", ("tessa",), ("ansel_voltou",)),
            Variant("3.0G", ("placas_tessa",), ("ansel_voltou",)),
            Variant("3.0C", (), ("ansel_partiu",)),
        ),
        "3.5": (Variant("3.5D", ("ordem_falsa",)),),
        "3.6": (Variant("3.6B", ("ansel_voltou",)), Variant("3.6A", ())),
        # Epílogo: a escolha grande de cada ato. Sem marca, vale a própria tela.
        "4.1": (Variant("4.1B", ("porta_aberta",)), Variant("4.1C", ("porta_tessa",))),
        "4.2": (
            Variant("4.2B", ("nomes_copiados",)),
            Variant("4.2C", ("berco_contornado", "orsk_expulso")),
            Variant("4.2D", ("berco_contornado",)),
        ),
        "4.3": (Variant("4.3B", ("verdade_lacrada",)), Variant("4.3C", ("verdade_rotas",))),
        "4.4": (Variant("4.4B", ("hemaris_lacrado",)), Variant("4.4C", ("hemaris_casas",))),
        "4.5": (Variant("4.5B", ("mao_fechada",)), Variant("4.5C", ("placas_tessa",))),
        "4.6": (
            Variant("4.6B", ("ansel_puxado",)),
            Variant("4.6C", ("ansel_tessa", "ansel_voltou")),
            Variant("4.6D", ("ansel_tessa",)),
        ),
        "4.7": (Variant("4.7B", ("ordem_nossa",)), Variant("4.7C", ("ordem_ninguem",))),
    },
    extras={
        "1.2": (("1.2E", frozenset({"pao"})),),
        "2.2": (
            ("2.2C", frozenset({"lenco"})),
            ("2.2D", frozenset({"orsk_livre"})),
            ("2.2F", frozenset({"brisa_ajuda", "brisa_exposta"})),
            ("2.2K", frozenset(
                {"despedida", "edda_deve", "prometeu", "edda_silencio", "edda_levada"}
            )),
            ("2.2M", frozenset({"hald_vivo", "hald_morto"})),
            ("2.2N", frozenset({"porta_aberta"})),
        ),
        "2.4": (("2.4E", frozenset({"pagina"})),),
        "3.0": (("3.0H", frozenset({"suspeita"})),),
        "3.5": (
            ("3.5E", frozenset({"marca_nova"})),
            ("3.5F", frozenset({"ordem_parar", "ordem_nossa", "ordem_ninguem"})),
        ),
    },
    chained=frozenset({"2.2"}),
    epilogue="4.1",
)

ACTS: dict[int, Act] = {1: _ACT1, 2: _ACT2, 3: _ACT3, 4: _ACT4, 5: _ACT5, 6: _ACT6}


def act_of_region(region_key: str | None) -> int | None:
    return next((number for number, act in ACTS.items() if act.region == region_key), None)


@cache
def _catalog(act: int) -> dict:
    path = resources.files("asterion.domain") / f"story_act{act}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def screens(act: int = 1) -> dict[str, dict]:
    return _catalog(act)["screens"]


# Resumo do ato concluído no Diário: um parágrafo curto por missão.
DIARY_SUMMARIES: dict[int, tuple[str, str, str]] = {
    1: (
        (
            'Nas pedras marcadas de mãos, você achou Ansel com vida e o trouxe de volta ao '
            'Refúgio.'
        ),
        (
            'Você seguiu o sulco dos guardas de pedra até as ruínas e achou Joel morto, atrás'
            ' de uma porta fechada por fora.'
        ),
        (
            'Na Câmara do Poente, o Vigia Partido parou de andar. Ficou uma placa com três '
            'palavras, "Guardem a porta", que ninguém soube explicar.'
        ),
    ),
    2: (
        (
            'Você seguiu as cordas caídas, achou Ruta com vida e esteve na casa de um velho '
            'cordoeiro.'
        ),
        (
            'Do outro lado das pontes, você achou o lugar onde Ilse, filha do cordoeiro, '
            'viveu, e ouviu o que respira mais adiante.'
        ),
        (
            'No Berço, a Matriarca das Raízes caiu. Havia uma segunda placa, "Não cortem a '
            'ligação", e o zumbido debaixo dela continua.'
        ),
    ),
    3: (
        (
            'Entre marcos que mudam de distância, você achou Três Poços, uma vila que tinha '
            'sido raspada do mapa.'
        ),
        (
            'Seguindo o prumo de Talen, você passou pelo livro de medições. Três Poços voltou'
            ' ao mapa, mas as distâncias continuavam erradas.'
        ),
        (
            'O Arconte Invertido caiu sobre as próprias linhas. A placa dizia "Corrijam o '
            'que discordar". Ele e o Vigia eram guardas quebrados, e os canais secos '
            'descem para as Várzeas.'
        ),
    ),
    4: (
        (
            'Você descobriu que o que mantém Miro Roan vivo sai dos vizinhos, que '
            'enfraquecem.'
        ),
        (
            'Numa enfermaria alagada, você achou as quatro pilhas de Hemaris e falou com Edda'
            ' no corredor.'
        ),
        (
            'A Matriz Rubra parou. A placa dizia "Não deixem ninguém parar". Os fracos se '
            'levantaram, e Miro Roan morreu na mesma noite.'
        ),
    ),
    5: (
        'Na ponte alta, o cabo mestre arrebentou, e o pior da queda já passou.',
        (
            'Na Bastilha de Carga, você leu o manifesto dos Desvelados e a nota da Regência, '
            'e ouviu o que Maro sabe sobre Ansel.'
        ),
        (
            'O Colosso Cinéreo caiu. A quinta placa dizia "Sustentem o peso", e Ansel levou '
            'as cinco embora.'
        ),
    ),
    6: (
        (
            'Num alicerce no meio do campo, você achou a casa que era de Ansel e ouviu uma '
            'menina cantar atrás de uma porta.'
        ),
        (
            'No Nó Central, você leu os três relatos daquela noite e achou a mesa que Ansel '
            'pôs para três.'
        ),
        (
            'O Regente Fraturado parou. A sexta placa dizia "Até nova ordem", e a última '
            'ordem foi dada por você.'
        ),
    ),
}


def diary(act: int = 1) -> dict[str, dict]:
    return _catalog(act)["diary"]


def variant(act: int, screen: str, marks: frozenset[str]) -> Variant:
    """A versão da tela que vale para quem tem estas marcas."""
    return next(
        (v for v in ACTS[act].variants.get(screen, ()) if marks.issuperset(v.needs)),
        Variant(screen, ()),
    )


def _versions(act: int, screen: str) -> tuple[str, ...]:
    return (screen, *(v.screen for v in ACTS[act].variants.get(screen, ())))


def accept_screens(act: int) -> frozenset[str]:
    """Conversas com o botão Aceitar Missão."""
    return frozenset(
        s for _name, talk, _first in ACTS[act].missions.values() for s in _versions(act, talk)
    )


def report_screens(act: int) -> frozenset[str]:
    return frozenset(s for base in ACTS[act].reports.values() for s in _versions(act, base))


def paid_screens(act: int) -> frozenset[str]:
    return frozenset(s for base in ACTS[act].paid.values() for s in _versions(act, base))


def fight_screens(act: int) -> frozenset[str]:
    return frozenset(o.screen for options in ACTS[act].scenes.values() for o in options if o.fight)


def mission_of(state: StoryState) -> int:
    """Missão em que o jogador está (1 a 3)."""
    return int(state.value[0])


def mission_title(mission: int, act: int = 1) -> str:
    name = ACTS[act].missions[mission][0]
    return f"{MISSION_EMOJIS[name]} {name}"


def mission_rewards(act: int, mission: int) -> tuple[int, int]:
    """(XP, Coroas) da missão, pela tabela aprovada em 2026-12-24."""
    level = 10 * (act - 1) + _REWARD_LEVEL_OFFSET[mission]
    xp = ceil_int(_REWARD_XP[mission] * level_xp(level))
    return xp, ceil_crowns(_REWARD_CROWNS[mission], level)


def next_act(state: StoryState) -> int | None:
    """O ato cuja abertura está esperando; None sem ato seguinte programado."""
    following = state.act + 1
    return following if state.kind == "done" and following in ACTS else None


def begin_act(state: StoryState, act: int) -> StoryState:
    if next_act(state) != act:
        raise StoryError("no_new_act")
    return StoryState(act, "offer:1", state.marks, 0)


def scene_options(state: StoryState) -> tuple[Option, ...]:
    return ACTS[state.act].scenes.get(state.value, ()) if state.kind == "screen" else ()


def accept(state: StoryState) -> StoryState:
    if state.kind != "offer":
        raise StoryError("not_offered")
    first = ACTS[state.act].missions[mission_of(state)][2]
    return replace(state, node=f"find:{first}", misses=0)


def _enter(state: StoryState, node: str) -> StoryState:
    """Vai para o nó; numa tela, na versão que vale para as marcas do jogador."""
    kind, _, screen = node.partition(":")
    if kind == "screen":
        node = f"screen:{variant(state.act, screen, state.marks).screen}"
    return replace(state, node=node)


def search(state: StoryState, roll: int) -> StoryState:
    """Um Desbravar na Região do ato. ``roll`` vai de 0 a 99."""
    if state.kind != "find":
        raise StoryError("not_searching")
    if state.value == LAIR_SCREEN:
        found = roll < LAIR_PERCENT
        return replace(state, node=f"lair:{LAIR_SCREEN}") if found else state
    if roll < FIND_PERCENT or state.misses + 1 >= FIND_GUARANTEED_AT:
        return replace(_enter(state, f"screen:{state.value}"), misses=0)
    return replace(state, misses=state.misses + 1)


def choose(state: StoryState, index: int) -> StoryState:
    options = scene_options(state)
    if not 0 <= index < len(options):
        raise StoryError("invalid_option")
    option = options[index]
    answer = variant(state.act, option.screen, state.marks)
    return replace(
        state,
        node=f"screen:{answer.screen}",
        marks=state.marks | frozenset(option.marks) | frozenset(answer.marks),
    )


def needs_fight(state: StoryState) -> bool:
    return state.kind == "screen" and state.value in fight_screens(state.act)


def proceed(state: StoryState, *, fight_won: bool = False) -> StoryState:
    """Sai de uma resposta ou tela extra. Resposta com luta só sai com a vitória."""
    act = ACTS[state.act]
    if state.kind != "screen" or state.value in act.scenes:
        raise StoryError("nothing_to_continue")
    if needs_fight(state) and not fight_won:
        raise StoryError("fight_pending")
    scene = state.value[:3]
    rules = act.extras.get(scene, ())
    if scene in act.chained:
        # Segue da tela extra onde está (ou da própria cena) para a próxima que vale.
        position = next(
            (
                index
                for index, (screen, _) in enumerate(rules)
                if state.value in _versions(state.act, screen)
            ),
            -1,
        )
        following = next(
            (screen for screen, marks in rules[position + 1 :] if state.marks & marks), None
        )
        return _enter(state, f"screen:{following}" if following else act.after[scene])
    if state.value not in {screen for screen, _ in rules}:
        extra = next((screen for screen, marks in rules if state.marks & marks), None)
        if extra:
            return replace(state, node=f"screen:{extra}")
    return _enter(state, act.after[scene])


def lair_ready(state: StoryState) -> bool:
    """Já viu a cena de antes da luta neste ato: Solo e Grupo abrem a luta direto."""
    return ACTS[state.act].lair_seen in state.marks


def enter_lair(state: StoryState, *, group: bool) -> StoryState:
    """Entra no covil pela primeira vez: abre a cena de antes da luta."""
    if state.kind != "lair" or lair_ready(state):
        raise StoryError("no_lair")
    marks = state.marks
    if group:
        marks = marks | {ACTS[state.act].lair_group}
    return _enter(replace(state, marks=marks), "screen:3.3")


def lair_won(state: StoryState) -> StoryState | None:
    """O chefe caiu. None para quem só veio ajudar."""
    if state.kind in {"find", "lair", "screen"} and state.value[:3] in {"3.2", "3.3"}:
        return _enter(state, "screen:3.4")
    return None


def deliver(state: StoryState) -> StoryState:
    if state.kind != "report":
        raise StoryError("nothing_to_deliver")
    mission = mission_of(state)
    return replace(state, node="reward:3" if mission == 3 else f"offer:{mission + 1}")


def take_reward(state: StoryState) -> StoryState:
    if state.kind != "reward":
        raise StoryError("nothing_to_take")
    epilogue = ACTS[state.act].epilogue
    if epilogue is not None:
        return _enter(state, f"screen:{epilogue}")
    return replace(state, node="meet:3")


def meet_ansel(state: StoryState) -> StoryState:
    if state.kind != "meet":
        raise StoryError("nobody_waiting")
    return replace(state, node="done:3")


def epilogue_open(state: StoryState) -> bool:
    """Recompensa final entregue e epílogo ainda por ver."""
    epilogue = ACTS[state.act].epilogue
    return epilogue is not None and state.kind == "screen" and state.value[0] == epilogue[0]


def diary_moment(state: StoryState) -> tuple[str, str, int | None, bool]:
    """(narração do ato, texto da missão, missão, ainda não aceita) do Diário.

    Os dois primeiros são chaves de ``diary(state.act)``; missão None = ato concluído.
    """
    if state.kind in {"meet", "done"}:
        return "done", "", None, False
    if epilogue_open(state):
        return "3", "3.epilogue", 3, False
    mission = mission_of(state)
    act = str(mission)
    if state.kind == "offer":
        return act, "", mission, True
    finished = state.kind in {"report", "reward"} or state.value[:3] in {"3.4", "3.0", "3.5"}
    return act, f"{act}.report" if finished else act, mission, False


def talk_screen(state: StoryState) -> str:
    """Tela do NPC para receber ou entregar a missão."""
    mission = mission_of(state)
    if state.kind == "offer":
        base = ACTS[state.act].missions[mission][1]
    elif state.kind == "report":
        base = ACTS[state.act].reports[mission]
    else:
        raise StoryError("nothing_to_say")
    return variant(state.act, base, state.marks).screen


def paid_screen(act: int, mission: int, marks: frozenset[str]) -> str:
    return variant(act, ACTS[act].paid[mission], marks).screen


# Linha de apresentação da Região no Diário, uma por ato.
REGION_DESCRIPTIONS = {
    1: (
        "Estradas cobertas de fuligem, ruínas que ainda guardam nomes e um punhado de "
        "sobreviventes em volta do fogo. Aqui o crepúsculo parece não ter fim."
    ),
    2: "O vento balança cordas que ninguém lembra de ter atado, e a névoa esconde as pontes.",
    3: "Campos abertos onde nada se esconde, a não ser o que já está debaixo da terra.",
    4: "A água parada tem a cor de coisa antiga, e quem pisa fundo nem sempre volta.",
    5: "Pedra, cinza e frio. Lá do alto se vê tudo, menos o que vem logo atrás.",
    6: "Onde o mundo afina. Do outro lado do Véu, alguém parece escutar.",
}
