"""Juramento da Guilda (GDD v1.6.0 §22.1, §49.15).

Windows, limits, thresholds and rewards come from §49.15. The source does not say
what a Provação contains; the author decided on 2026-11-09:

- a Provação is three combats in a row (Elite, Elite, Chefe), using the Masmorra
  group scaling, with HP carried between them;
- C, básicos and Fragmentos use each character's own level, snapshotted when the
  character binds to the cycle; enemies use the group's average level.

``OATH_TRIAL_CATALOG`` holds the eleven Provações of the author's catalog (2026-11-13).
With an empty catalog no cycle is ever created.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from asterion.domain.balance import GROUP_ATTACK_STEP, GROUP_HP_STEP, belt_attack
from asterion.domain.combat_math import CombatStats, StatMultipliers, enemy_stats
from asterion.domain.creature_kits import build_creature
from asterion.domain.dungeons import catalyst_material_id, rune_grade
from asterion.domain.economy import ceil_crowns
from asterion.domain.engagement import REGION_SUPPLY, Bundle
from asterion.domain.road import ARCHETYPE, CATEGORY, Creature
from asterion.domain.rounding import ceil_int

D = Decimal

OATH_TIMEZONE = ZoneInfo("America/Sao_Paulo")
RULESET = "oath_v1"

# Monday is 0: sexta-feira.
OPENING_WEEKDAY = 4
OPENING_TIME = time(18, 0)
WINDOW = timedelta(hours=48)
GRACE = timedelta(minutes=30)
# Implementation choice, same limit as the Road's group combat: a roster that
# stops playing must not hold its members' Foreground until the grace period.
ATTEMPT_INACTIVITY = timedelta(minutes=30)

PROVACOES_PER_CYCLE = 3
MAX_GROUP_SIZE = 4
STAGE_COUNT = 3
STAGE_POINTS = (10, 15, 20)
CONCLUSION_POINTS = 15
MAX_INDIVIDUAL_CONTRIBUTION = 180
MIN_INDIVIDUAL_CONTRIBUTION = 60
TIER_THRESHOLDS = (120, 300, 540, 780)
TREASURY_BY_TIER = (20, 40, 70, 100)

# §49.6, Masmorra group scaling. HP do Chefe de Masmorra (3,00 / 2,20 × 2,00); ATQ um pouco
# menor, porque o Juramento também pode ser feito sozinho (medido em 2026-12-22).
BOSS_BASE = StatMultipliers(D("2.73"), D("1.30"), D("1.10"), D("1.00"))
ELITE_BASE = CATEGORY["elite"]
_BOSS_CATEGORY = CATEGORY["boss"]

# Ajuste de HP e ATQ por tamanho do grupo (1 a 4): sem cura entre os três combates, o solo
# precisa de folga e o grupo cheio de mais pressão. Medir com ``scripts/sim_chefes.py``.
SIZE_FACTOR = (D("0.82"), D("0.97"), D("1.06"), D("1.13"))
# O mesmo inimigo pesa mais nos níveis altos: (nível, fator), variando aos poucos entre eles.
LEVEL_FACTOR = ((10, D("1.025")), (30, D("0.98")), (60, D("0.96")))


def level_factor(level: int) -> Decimal:
    low_level, low = LEVEL_FACTOR[0]
    for high_level, high in LEVEL_FACTOR[1:]:
        if level <= high_level:
            progress = D(max(0, level - low_level)) / (high_level - low_level)
            return low + (high - low) * progress
        low_level, low = high_level, high
    return low


@dataclass(frozen=True, slots=True)
class IndividualReward:
    crown_multiplier: Decimal
    basics: int
    fragments: int
    catalysts: int


REWARD_BY_TIER = (
    IndividualReward(D("0.50"), 4, 0, 0),
    IndividualReward(D("0.75"), 6, 1, 0),
    IndividualReward(D("1.00"), 8, 2, 1),
    IndividualReward(D("1.25"), 10, 3, 1),
)


@dataclass(frozen=True, slots=True)
class OathEncounter:
    creature: Creature
    flavor: str


@dataclass(frozen=True, slots=True)
class OathTrialDefinition:
    trial_id: str
    name: str
    encounters: tuple[OathEncounter, ...]
    conclusion_flavor: str

    def __post_init__(self) -> None:
        if len(self.encounters) != STAGE_COUNT:
            raise ValueError("A Provação has exactly three combats.")
        categories = tuple(encounter.creature.category for encounter in self.encounters)
        if categories != ("elite", "elite", "boss"):
            raise ValueError("A Provação is Elite, Elite and Chefe.")

    def encounter(self, stage: int) -> OathEncounter:
        return self.encounters[stage - 1]


def _fight(
    creature_id: str,
    name: str,
    category: str,
    profile: str,
    labels: tuple[str, str, str],
    flavor: str,
) -> OathEncounter:
    # The creature level comes from the group's average when the combat is built;
    # ``level`` here only fills the Creature record.
    return OathEncounter(build_creature(creature_id, name, category, profile, 1, labels), flavor)


OATH_TRIAL_CATALOG: tuple[OathTrialDefinition, ...] = (
    OathTrialDefinition(
        "jur_guardioes_do_limiar",
        "Guardiões do Limiar",
        (
            _fight(
                "jur_cao_do_limiar", "Cão do Limiar", "elite", "Ágil",
                ("Mordida Lateral", "Salto sobre Isolado", "Investida Direta"),
                "A passagem parece vazia, até que um rosnado sobe da sombra. O Cão do Limiar "
                "se põe entre você e o caminho, com os dentes à mostra, e não pretende sair.",
            ),
            _fight(
                "jur_sentinela_de_fuligem", "Sentinela de Fuligem", "elite", "Equilibrado",
                ("Golpe Endurecido", "Observação", "Investida Curta"),
                "A porta que ela guardava já não existe, mas a Sentinela de Fuligem continua "
                "no posto. A cada passo seu, a crosta escura racha sobre o corpo dela, e o "
                "próximo golpe fica mais perto.",
            ),
            _fight(
                "jur_guardiao_do_limiar", "Guardião do Limiar", "boss", "Blindado",
                ("Varredura Larga", "Placas Naturais", "Golpe no Chão"),
                "No fim da passagem, o Guardião do Limiar espera de pé, imóvel como a própria "
                "pedra. Ele não pergunta quem você é: apenas fecha o caminho.",
            ),
        ),
        "O Guardião tomba, e o caminho enfim se abre. Ninguém lhe deu permissão para "
        "atravessar: a passagem foi conquistada golpe a golpe, e a Guilda cumpriu a palavra "
        "dada.",
    ),
    OathTrialDefinition(
        "jur_peso_dos_nomes",
        "O Peso dos Nomes",
        (
            _fight(
                "jur_entalhador_enredado", "Entalhador Enredado", "elite", "Controlador",
                ("Golpe de Raízes", "Marca no Chão", "Prender e Recuar"),
                "Primeiro surge um risco na madeira; depois outro, mais fundo. Então as raízes "
                "se abrem, e o Entalhador Enredado sai de dentro delas, coberto de lascas.",
            ),
            _fight(
                "jur_portador_de_nomes", "Portador de Nomes", "elite", "Equilibrado",
                ("Golpe de Placa", "Troca de Alvo", "Placa Arremessada"),
                "Placas gravadas com nomes batem umas nas outras a cada passo do Portador. "
                "Nenhum daqueles nomes é dele, e ele parece disposto a acrescentar o seu.",
            ),
            _fight(
                "jur_arquivista_do_vale", "Arquivista do Vale", "boss", "Blindado",
                ("Golpe das Placas", "Couraça de Placas", "Varredura Pesada"),
                "O Arquivista do Vale guarda cada nome que passou por aqui e não sabe esquecer "
                "nenhum. O peso de todas essas placas se ergue com ele e vem na sua direção.",
            ),
        ),
        "As placas caem, mas os nomes gravados nelas continuam legíveis. Quem foi lembrado "
        "aqui não se perdeu hoje, e a Guilda cumpriu a palavra dada.",
    ),
    OathTrialDefinition(
        "jur_medida_sem_norte",
        "A Medida sem Norte",
        (
            _fight(
                "jur_rastreador_de_horizonte", "Rastreador de Horizonte", "elite", "Ágil",
                ("Golpe e Retorno", "Ataque ao Distante", "Investida em Linha"),
                "Ele encara um ponto distante, como se medisse o caminho até lá. Quando você "
                "se aproxima, o Rastreador de Horizonte vira a cabeça: agora o ponto é você.",
            ),
            _fight(
                "jur_escorregador_de_marco", "Escorregador de Marco", "elite", "Equilibrado",
                ("Golpe na Marca", "Mudança de Direção", "Avanço de Marco"),
                "Os marcos de pedra não saíram do lugar, mas o caminho entre eles mudou. É ali "
                "que o Escorregador de Marco desliza, à espera do seu primeiro passo em falso.",
            ),
            _fight(
                "jur_cartografo_invertido", "Cartógrafo Invertido", "boss", "Controlador",
                ("Ataque Próximo", "Percurso Desenhado", "Passagem Bloqueada"),
                "O Cartógrafo Invertido não carrega mapa algum. Ele risca o chão, e as "
                "passagens se abrem e se fecham conforme o desenho.",
            ),
        ),
        "Os riscos se apagam, e o caminho volta a parecer simples. Por hoje, basta seguir em "
        "frente e levar à Guilda a notícia de que a palavra foi cumprida.",
    ),
    OathTrialDefinition(
        "jur_sangue_que_permanece",
        "O Sangue que Permanece",
        (
            _fight(
                "jur_coletor_rubro", "Coletor Rubro", "elite", "Ágil",
                ("Golpe Rápido", "Mergulho Parcial", "Ataque ao Isolado"),
                "A água está parada, mas o vermelho dentro dela se move. Ele se junta, ganha "
                "corpo, e o Coletor Rubro emerge atento a cada passo seu.",
            ),
            _fight(
                "jur_enxerto_de_mare", "Enxerto de Maré", "elite", "Bruto",
                ("Massa Endurecida", "Detritos Sacudidos", "Investida sem Recuo"),
                "Carne, lama e detritos cresceram juntos até virar uma coisa só. O Enxerto de "
                "Maré se arrasta para fora da água e avança como quem nunca aprendeu a recuar.",
            ),
            _fight(
                "jur_matriz_de_sangria", "Matriz de Sangria", "boss", "Controlador",
                ("Golpe Largo", "Extensões Espalhadas", "Avanço Lento"),
                "De longe, parece uma ferida aberta no chão. Então ela se levanta, espalha as "
                "extensões rubras para todos os lados, e a Matriz de Sangria começa a "
                "caminhar.",
            ),
        ),
        "A água volta a correr e leva embora o que restou da Matriz. O vermelho fica apenas "
        "onde sempre esteve, e a palavra da Guilda continua de pé.",
    ),
    OathTrialDefinition(
        "jur_o_que_sustenta",
        "O Que Sustenta",
        (
            _fight(
                "jur_quebra_peso", "Quebra-Peso", "elite", "Bruto",
                ("Golpe no Solo", "Placas Arrastadas", "Avanço Pesado"),
                "Primeiro vem o som de pedra contra pedra; depois, uma respiração pesada. O "
                "Quebra-Peso surge arrastando as próprias placas, e o chão treme a cada passo.",
            ),
            _fight(
                "jur_fiscal_de_escarpa", "Fiscal de Escarpa", "elite", "Equilibrado",
                ("Golpe Lateral", "Posição Central", "Empurrão"),
                "O Fiscal de Escarpa não quer saber o seu nome. Ele mede o peso dos seus "
                "passos sobre a pedra e já decidiu que você não deveria estar aqui.",
            ),
            _fight(
                "jur_sustentador_cinereo", "Sustentador Cinéreo", "boss", "Blindado",
                ("Varredura Larga", "Placas de Cobertura", "Golpe Firmado"),
                "Tudo ao redor parece antigo, e o Sustentador Cinéreo parece mais antigo "
                "ainda. Ele se move devagar, como se carregasse a escarpa inteira nas costas, "
                "e se volta para você.",
            ),
        ),
        "O Sustentador cai, mas a escarpa não desaba. Alguma coisa ainda a mantém de pé, e "
        "hoje parte dessa força veio da sua Guilda.",
    ),
    OathTrialDefinition(
        "jur_testemunhas_do_veu",
        "Testemunhas do Véu",
        (
            _fight(
                "jur_cao_sem_eco", "Cão sem Eco", "elite", "Ágil",
                ("Ataque Lateral", "Alvo Afastado", "Retorno Oculto"),
                "As pegadas aparecem no chão, uma após a outra, sem nenhum som. Quando você "
                "percebe de que lado elas vêm, o Cão sem Eco já está saltando.",
            ),
            _fight(
                "jur_duplicante_de_margem", "Duplicante de Margem", "elite", "Controlador",
                ("Golpe Repetido", "Posição Imitada", "Troca de Lado"),
                "Do outro lado, alguém repete cada gesto seu com um instante de atraso. O "
                "Duplicante de Margem aprende depressa, e o próximo golpe pode ser dele.",
            ),
            _fight(
                "jur_testemunha_do_intervalo", "Testemunha do Intervalo", "boss", "Equilibrado",
                ("Ataque Curto", "Ação Repetida", "Mudança de Ritmo"),
                "Ela não tem olhos que você reconheça, mas está olhando. O silêncio se fecha "
                "ao redor da Testemunha do Intervalo, e até o tempo entre um golpe e outro "
                "parece hesitar.",
            ),
        ),
        "A presença se desfaz sem deixar resposta. O que ela viu fica do outro lado do Véu; o "
        "que você fez fica guardado no Juramento da Guilda.",
    ),
    OathTrialDefinition(
        "jur_cinza_que_nao_cede",
        "Cinza que Não Cede",
        (
            _fight(
                "jur_sentinela_de_cinza", "Sentinela de Cinza", "elite", "Blindado",
                ("Golpe de Cinza", "Postura de Cinza", "Queda da Armadura"),
                "A cinza se ergue como uma armadura que ainda espera uma ordem.\n"
                "O vulto não recua quando você se aproxima.",
            ),
            _fight(
                "jur_rastejante_de_fuligem", "Rastejante de Fuligem", "elite", "Ágil",
                ("Mordida Baixa", "Corte Rastejante", "Salto de Fuligem"),
                "Algo baixo demais para ser visto de frente corre entre as cinzas.\n"
                "Só os movimentos rápidos denunciam onde ele está.",
            ),
            _fight(
                "jur_coroa_de_escoria", "Coroa de Escória", "boss", "Bruto",
                ("Golpe de Escória", "Brasa Rachada", "Desabamento de Escória"),
                "A massa escura se levanta como um monte de restos que recusou "
                "permanecer imóvel.\nO calor dela não ilumina nada.",
            ),
        ),
        "A cinza finalmente baixa.\n"
        "O Juramento reconhece que você permaneceu de pé quando tudo ao redor queria ruir.",
    ),
    OathTrialDefinition(
        "jur_raizes_sem_sepultura",
        "Raízes sem Sepultura",
        (
            _fight(
                "jur_mastigador_de_raiz", "Mastigador de Raiz", "elite", "Bruto",
                ("Mordida de Raiz", "Raiz Cortante", "Esmagar com Raízes"),
                "Raízes grossas se movem sob uma carcaça torta de madeira e carne.\n"
                "O chão parece respirar antes do primeiro golpe.",
            ),
            _fight(
                "jur_tecela_do_musgo_negro", "Tecelã do Musgo Negro", "elite", "Controlador",
                ("Toque de Musgo", "Esporos Negros", "Teia de Musgo"),
                "O musgo cobre a criatura como um véu pesado.\n"
                "Quando ela se move, folhas antigas se desfazem de seus membros.",
            ),
            _fight(
                "jur_raiz_do_juramento", "Raiz do Juramento", "boss", "Equilibrado",
                ("Golpe de Raiz", "Marca na Terra", "Raiz que Desaba"),
                "Uma raiz larga demais para o espaço se ergue diante de você.\n"
                "Não há rosto, mas há algo nela que parece esperar uma resposta.",
            ),
        ),
        "A raiz se parte e o silêncio retorna.\n"
        "Você atravessou o peso da terra sem entregar o próprio nome a ela.",
    ),
    OathTrialDefinition(
        "jur_ferro_sob_a_pele",
        "Ferro sob a Pele",
        (
            _fight(
                "jur_portador_da_ferrugem", "Portador da Ferrugem", "elite", "Equilibrado",
                ("Golpe Enferrujado", "Marca de Ferrugem", "Placa Caída"),
                "Placas enferrujadas parecem ter crescido sobre o corpo.\n"
                "Cada passo range como uma porta que não deveria abrir.",
            ),
            _fight(
                "jur_quebrador_de_grilhoes", "Quebrador de Grilhões", "elite", "Bruto",
                ("Golpe de Corrente", "Elo Cortante", "Arrebentar Grilhões"),
                "Correntes partidas pendem de seus braços e arrastam pelo chão.\n"
                "Ele não parece carregá-las; parece ter nascido preso a elas.",
            ),
            _fight(
                "jur_o_ferreiro_cego", "O Ferreiro Cego", "boss", "Blindado",
                ("Martelada Cega", "Couraça do Ferreiro", "Bigorna Caída"),
                "Um vulto de ferro permanece imóvel até você se aproximar.\n"
                "Onde deveria haver um olhar, há apenas sombra entre placas.",
            ),
        ),
        "O ferro perde a voz.\n"
        "O Juramento não pede que você seja indestrutível — "
        "apenas que não abandone a promessa quando ela pesa.",
    ),
    OathTrialDefinition(
        "jur_o_olho_na_escuridao",
        "O Olho na Escuridão",
        (
            _fight(
                "jur_vigia_da_fenda", "Vigia da Fenda", "elite", "Ágil",
                ("Golpe da Fenda", "Corte Oculto", "Salto da Fenda"),
                "Um único brilho opaco acompanha cada movimento seu.\n"
                "O corpo permanece escondido onde a luz termina.",
            ),
            _fight(
                "jur_batedor_sem_palpebras", "Batedor Sem Pálpebras", "elite", "Ágil",
                ("Garra Sem Piscar", "Rasgo Atento", "Bote do Batedor"),
                "Ele não pisca.\n"
                "Nem quando se aproxima, nem quando recebe o golpe que deveria fazê-lo recuar.",
            ),
            _fight(
                "jur_a_testemunha_escura", "A Testemunha Escura", "boss", "Controlador",
                ("Toque de Sombra", "Olhar Peçonhento", "Peso do Olhar"),
                "A escuridão toma uma forma que parece observar antes de atacar.\n"
                "Você sente o peso daquele olhar sem encontrar olhos.",
            ),
        ),
        "A presença se desfaz sem deixar resposta.\n"
        "Você venceu sem precisar saber o que observava — e isso também faz parte do Juramento.",
    ),
    OathTrialDefinition(
        "jur_o_peso_do_silencio",
        "O Peso do Silêncio",
        (
            _fight(
                "jur_carregador_de_ossos", "Carregador de Ossos", "elite", "Bruto",
                ("Golpe de Ossos", "Costela Quebrada", "Desabar os Ossos"),
                "Restos de armaduras e ossos se acumulam sobre um corpo grande demais.\n"
                "Nada se move além das mãos.",
            ),
            _fight(
                "jur_sussurrante_de_cinza", "Sussurrante de Cinza", "elite", "Controlador",
                ("Toque de Cinza", "Murmúrio Peçonhento", "Cinza Pesada"),
                "A criatura não parece falar, mas o ar ao redor dela vibra com um murmúrio "
                "baixo.\nA cinza cai para cima por um instante.",
            ),
            _fight(
                "jur_o_peso_sem_nome", "O Peso sem Nome", "boss", "Equilibrado",
                ("Golpe Calado", "Marca do Peso", "Queda do Peso"),
                "Algo enorme permanece curvado sob um peso que ninguém mais consegue ver.\n"
                "Quando ele ergue a cabeça, o silêncio parece ocupar todo o espaço.",
            ),
        ),
        "O silêncio cede primeiro. Depois, o peso.\n"
        "Você permanece diante do vazio e leva consigo apenas a parte do Juramento "
        "que conseguiu cumprir.",
    ),
)


def latest_opening(now: datetime) -> datetime:
    """The most recent Friday 18:00 at or before ``now``."""
    local = now.astimezone(OATH_TIMEZONE)
    for days_back in range(0, 8):
        day = (local - timedelta(days=days_back)).date()
        if day.weekday() != OPENING_WEEKDAY:
            continue
        slot = datetime.combine(day, OPENING_TIME, OATH_TIMEZONE)
        if slot <= local:
            return slot
    raise RuntimeError("The weekly schedule always has a previous opening.")


def next_opening(now: datetime) -> datetime:
    """The first Friday 18:00 strictly after ``now``."""
    local = now.astimezone(OATH_TIMEZONE)
    for days_ahead in range(0, 9):
        day = (local + timedelta(days=days_ahead)).date()
        if day.weekday() != OPENING_WEEKDAY:
            continue
        slot = datetime.combine(day, OPENING_TIME, OATH_TIMEZONE)
        if slot > local:
            return slot
    raise RuntimeError("The weekly schedule always has a next opening.")


def cycle_key(opening: datetime) -> str:
    """Stable per opening: a restart or deploy resolves to the same cycle."""
    return opening.astimezone(OATH_TIMEZONE).strftime("%Y%m%d")


def definition_for_opening(
    catalog: tuple[OathTrialDefinition, ...], opening: datetime
) -> OathTrialDefinition | None:
    """Deterministic rotation, so every process picks the same Provação."""
    if not catalog:
        return None
    week = opening.astimezone(OATH_TIMEZONE).date().toordinal() // 7
    return catalog[week % len(catalog)]


def group_scale(roster_size: int) -> StatMultipliers:
    if not 1 <= roster_size <= MAX_GROUP_SIZE:
        raise ValueError("A Provação has one to four participants.")
    extra = roster_size - 1
    return StatMultipliers(
        D(1) + GROUP_HP_STEP * extra, D(1) + GROUP_ATTACK_STEP * extra, D(1), D(1)
    )


def enemy_level(levels: tuple[int, ...]) -> int:
    """The group's average level."""
    if not levels:
        raise ValueError("A Provação needs at least one participant.")
    average = D(sum(levels)) / D(len(levels))
    return ceil_int(average)


# ATQ da Provação na última Região (balanceamento geral, 12/2026).
LAST_REGION_RELIEF = D("0.97")


def encounter_stats(creature: Creature, level: int, roster_size: int) -> CombatStats:
    """One single rounding on the final attribute (§49.6)."""
    base = BOSS_BASE if creature.category == "boss" else ELITE_BASE
    scale = group_scale(roster_size)
    factor = SIZE_FACTOR[roster_size - 1] * level_factor(level)
    relief = LAST_REGION_RELIEF if level >= 51 else D(1)
    return enemy_stats(
        level,
        base,
        ARCHETYPE[creature.archetype],
        scale,
        StatMultipliers(factor, factor * belt_attack(level) * relief, D(1), D(1)),
    )


def engine_multipliers(creature: Creature, roster_size: int) -> StatMultipliers:
    """Factors over the engine's creature category, for the opening turn."""
    scale = group_scale(roster_size)
    if creature.category != "boss":
        return scale
    return StatMultipliers(BOSS_BASE.hp / _BOSS_CATEGORY.hp * scale.hp,
        BOSS_BASE.attack / _BOSS_CATEGORY.attack * scale.attack, D(1), D(1),
    )


def stage_milestones(stage: int) -> tuple[tuple[str, int], ...]:
    """Milestones earned by winning ``stage``; the last one also concludes the Provação."""
    milestones = [(f"stage_{stage}", STAGE_POINTS[stage - 1])]
    if stage == STAGE_COUNT:
        milestones.append(("conclusion", CONCLUSION_POINTS))
    return tuple(milestones)


def tier_for(contribution: int) -> int:
    """The highest tier reached; 0 means no minimum tier was reached."""
    return sum(1 for threshold in TIER_THRESHOLDS if contribution >= threshold)


def next_threshold(contribution: int) -> int | None:
    return next((value for value in TIER_THRESHOLDS if contribution < value), None)


def treasury_reward(tier: int) -> int:
    return TREASURY_BY_TIER[tier - 1] if tier else 0


def is_eligible(contribution: int) -> bool:
    return contribution >= MIN_INDIVIDUAL_CONTRIBUTION


def region_for_level(level: int) -> str:
    """Fragment grades and Regions advance together, every ten levels."""
    return tuple(REGION_SUPPLY)[rune_grade(level) - 1]


def reward_bundle(level: int, tier: int) -> Bundle:
    reward = REWARD_BY_TIER[tier - 1]
    return Bundle(
        crowns=ceil_crowns(reward.crown_multiplier, level),
        basics=reward.basics,
        fragments=reward.fragments,
    )


def reward_catalysts(tier: int) -> int:
    return REWARD_BY_TIER[tier - 1].catalysts


def reward_catalyst_id(level: int) -> str:
    return catalyst_material_id(level)
