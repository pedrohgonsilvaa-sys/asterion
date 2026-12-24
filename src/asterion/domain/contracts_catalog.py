"""Catálogo dos Contratos Regionais: uma criatura por contrato.

Aprovado pelo autor em 2026-12-23 (docs/specs/ASTERION_CONTRATOS_CRIATURAS_PROPOSTA_2026-12-23.md).
Elites ficam fora desta versão. Sem números de jogo aqui: a quantidade vem da categoria
da criatura (``contracts_config.TARGET_BY_CATEGORY``).
"""

from __future__ import annotations

from dataclasses import dataclass

from asterion.domain.contracts_config import REGION_CODES, TARGET_BY_CATEGORY
from asterion.domain.road import creature_for

TYPE_LABEL = {"CACA": "Caça"}


@dataclass(frozen=True, slots=True)
class ContractDefinition:
    definition_id: str
    name: str
    contract_type: str
    region: str  # R1..R6
    creature_id: str
    description: str

    @property
    def creature_name(self) -> str:
        return creature_for(self.creature_id).name

    @property
    def target(self) -> int:
        return TARGET_BY_CATEGORY[creature_for(self.creature_id).category]

    @property
    def reward_profile(self) -> str:
        return f"REWARD_{self.region}_{self.contract_type}"


# Região -> (criatura, nome do contrato, texto do contrato).
_HUNTS: dict[str, tuple[tuple[str, str, str], ...]] = {
    "R1": (
        (
            "dog_cinereo",
            "Matilha da Estrada",
            "Os cães voltaram a cercar quem viaja só. Quebre a matilha antes da próxima "
            "caravana.",
        ),
        (
            "peregrino_calcinado",
            "Romaria Sem Fim",
            "Eles ainda caminham para um templo que já queimou. Dê a eles o descanso que o "
            "fogo negou.",
        ),
        (
            "roedor_escombro",
            "Dentes no Entulho",
            "Algo rói as pedras do Vigia durante a noite. Limpe os escombros antes que a "
            "parede ceda.",
        ),
        (
            "corvo_fuligem",
            "Asas de Mau Agouro",
            "Os corvos aprenderam a seguir os vivos. Derrube os que rondam a estrada.",
        ),
        (
            "aranha_cinza",
            "Teias na Cinza",
            "Dois batedores sumiram entre as teias. Ninguém pede que os traga, só que não "
            "haja um terceiro.",
        ),
        (
            "cervo_escoriado",
            "Galhada Ferida",
            "A dor deixou o cervo sem medo de gente. Acabe com o sofrimento dele e com o "
            "nosso.",
        ),
        (
            "carnical_fuligem",
            "Fome Antiga",
            "As covas rasas foram abertas de novo. Encontre quem anda comendo os nossos "
            "mortos.",
        ),
        (
            "mariposa_brasa",
            "Luz que Queima",
            "Onde elas pousam, o resto do bosque pega fogo. Apague essa luz.",
        ),
        (
            "vigia_rachado",
            "A Última Ronda",
            "O posto caiu há anos, mas a guarda não parou. Encerre o turno deles.",
        ),
        (
            "custodio_sem_rosto",
            "Guarda Sem Nome",
            "Riscaram o nome dele dos registros. Falta riscar o resto.",
        ),
    ),
    "R2": (
        (
            "lobo_musgoso",
            "Uivos sob o Musgo",
            "O musgo cresce no pelo e abafa os passos. Quando se ouve o uivo, já é tarde.",
        ),
        (
            "gralha_vale",
            "Vozes nos Galhos",
            "Elas repetem a voz dos enforcados. Faça os galhos se calarem.",
        ),
        (
            "lesma_turfa",
            "Rastro de Lodo",
            "O rastro delas come botas e couro. Limpe a passagem dos baixios.",
        ),
        (
            "broto_estrangulador",
            "Raiz que Aperta",
            "Brotou outra vez junto ao claustro. Corte antes que alcance uma garganta.",
        ),
        (
            "peregrino_enredado",
            "O Caminhante Preso",
            "A mata o segura de pé e o faz andar. Solte-o do único jeito que resta.",
        ),
        (
            "aranha_cipo",
            "Fios da Mata",
            "Nem todo cipó é cipó. Abra caminho entre os fios.",
        ),
        (
            "cervo_no",
            "Chifres Atados",
            "Os laços nos chifres ainda têm dono. Traga silêncio à trilha.",
        ),
        (
            "sanguessuga_turfa",
            "Sede do Brejo",
            "Quem atravessa a turfa chega pálido, quando chega. Reduza a sede do brejo.",
        ),
        (
            "casca_errante",
            "O Tronco que Anda",
            "Ontem a árvore estava do outro lado da trilha. Derrube-a de vez.",
        ),
        (
            "mariposa_breu_verde",
            "Pó Verde",
            "O pó das asas faz dormir, e quem dorme ali não acorda. Limpe o ar da mata.",
        ),
        (
            "vigia_enraizado",
            "Sentinela de Raiz",
            "Ele criou raiz no posto e não reconhece ninguém. Libere a passagem do "
            "claustro.",
        ),
    ),
    "R3": (
        (
            "galgo_meridiano",
            "Corrida ao Meridiano",
            "Eles correm em linha reta e atropelam o que estiver nela. Pare a corrida.",
        ),
        (
            "abutre_marco",
            "Sombra sobre os Marcos",
            "Pousam nos marcos e esperam alguém se perder. Tire essa sombra da rota.",
        ),
        (
            "lebre_marco_torto",
            "Saltos Tortos",
            "Quem segue a lebre anda em círculos até cair. Acabe com o engano.",
        ),
        (
            "aferidor_solto",
            "Medida Errada",
            "O instrumento escapou e agora mede ossos. Desmonte-o.",
        ),
        (
            "errante_valas",
            "Quem Vaga nas Valas",
            "Há passos nas valas secas, e nenhum deles é nosso. Descubra quem é e termine "
            "com isso.",
        ),
        (
            "escaravelho_canal",
            "Carapaça Seca",
            "Eles entopem os canais que ainda podem trazer água. Abra o leito.",
        ),
        (
            "cervo_horizonte",
            "Galhada ao Longe",
            "Parece sempre distante, até estar em cima de você. Cace antes de ser "
            "alcançado.",
        ),
        (
            "serpe_campinas",
            "Escamas no Capim",
            "O capim se move sem vento. Encontre o que rasteja nele.",
        ),
        (
            "casco_invertido",
            "O Peso ao Contrário",
            "O que ele pisa cai para cima. Derrube-o antes que leve o posto junto.",
        ),
        (
            "mariposa_eixo",
            "Voo em Falso",
            "As asas desviam as agulhas do observatório. Sem elas, ninguém acha o norte.",
        ),
        (
            "vigia_meridiano",
            "Olhos do Observatório",
            "Ele ainda anota cada viajante, e nenhum sai da lista com vida. Feche esse "
            "registro.",
        ),
    ),
    "R4": (
        (
            "cao_salmoura",
            "Latidos no Sal",
            "O sal conserva até o que devia ter morrido. Silencie os latidos no dique.",
        ),
        (
            "garca_ferruginosa",
            "Bico de Ferrugem",
            "Um corte daquele bico apodrece em um dia. Afaste as garças da margem.",
        ),
        (
            "caramujo_horto",
            "Casca Rubra",
            "Eles comem as mudas e bebem o que as rega. Limpe os hortos.",
        ),
        (
            "enguia_tubo",
            "Entupimento",
            "A água das galerias parou, e algo se mexe no cano. Desentupa.",
        ),
        (
            "portador_rubro",
            "Carga de Sangue",
            "Ele ainda faz a entrega, mas a carga agora é gente. Intercepte.",
        ),
        (
            "aranha_junco",
            "Teias no Junco",
            "Os pescadores não voltaram para buscar as redes. O junco já tem as dele.",
        ),
        (
            "cervo_ferrugem",
            "Chifres Oxidados",
            "A ferrugem subiu pelos chifres e chegou aos olhos. Ele ataca tudo que se move.",
        ),
        (
            "lampreia_varzea",
            "Boca da Várzea",
            "Onde a várzea é calma, há uma boca aberta. Feche algumas.",
        ),
        (
            "enxerto_horto",
            "Colheita Errada",
            "Plantaram carne junto com a raiz, e ela vingou. Faça a colheita.",
        ),
        (
            "mariposa_soro",
            "Asas de Soro",
            "O soro pinga das asas e atrai coisa pior. Derrube-as longe da água.",
        ),
        (
            "vigia_hemaris",
            "O Guarda das Galerias",
            "Ele cobra passagem em sangue. Quebre o pedágio.",
        ),
    ),
    "R5": (
        (
            "creature.altos.pombo_selo",
            "Mensagem Interceptada",
            "Os pombos ainda levam ordens de quem já morreu. Que nenhuma chegue.",
        ),
        (
            "creature.altos.abutre_fuligem",
            "Círculos na Fuligem",
            "Eles giram sobre as pontes à espera de uma queda. Dê-lhes a deles.",
        ),
        (
            "creature.altos.lobo_escarpa",
            "Garras na Escarpa",
            "Descem a pedra sem fazer barulho. Cace-os onde o chão é firme.",
        ),
        (
            "creature.altos.escaravelho_basalto",
            "Couraça de Pedra",
            "Roem os apoios das pedreiras. Rache a couraça antes que o teto rache.",
        ),
        (
            "creature.altos.carneiro_peso",
            "Marrada",
            "Uma investida basta para jogar um homem no vazio. Limpe a subida.",
        ),
        (
            "creature.altos.quebra_cabos",
            "Cabos Cortados",
            "Três cabos cortados em uma semana. Ache quem anda com os dentes neles.",
        ),
        (
            "creature.altos.lagarto_escoria",
            "Sangue de Escória",
            "O sangue dele ainda queima depois de morto. Cuidado com as botas.",
        ),
        (
            "creature.altos.morcego_chamine",
            "O Que Vive na Chaminé",
            "Acenderam o forno e a chaminé gritou. Esvazie o ninho.",
        ),
        (
            "creature.altos.carcaca_mineral",
            "Corpo de Minério",
            "A pedra tomou o corpo e continuou o trabalho. Encerre a jornada.",
        ),
        (
            "creature.altos.vigia_carga",
            "Turno Eterno",
            "Ninguém veio rendê-lo. Seja você.",
        ),
    ),
    "R6": (
        (
            "creature.confins.cao_nevoa",
            "Faro na Névoa",
            "Você não os vê, mas eles já têm o seu cheiro. Ataque primeiro.",
        ),
        (
            "creature.confins.gralha_duas_sombras",
            "Duas Sombras, Um Corpo",
            "Só uma das sombras sangra. Descubra qual.",
        ),
        (
            "creature.confins.lebre_dobra",
            "Um Salto Além",
            "Ela salta e cai antes de ter saltado. Espere no lugar certo.",
        ),
        (
            "creature.confins.caranguejo_referencia",
            "Ponto Fixo",
            "Tudo se move no Nó, menos ele. Tire-o do lugar.",
        ),
        (
            "creature.confins.andarilho_repetido",
            "Outra Vez Ele",
            "Já o enterraram duas vezes. Faça durar.",
        ),
        (
            "creature.confins.aranha_limiar",
            "Teia do Limiar",
            "A teia prende dos dois lados da passagem. Corte por este.",
        ),
        (
            "creature.confins.cervo_passo_duplo",
            "O Segundo Passo",
            "Você ouve o passo depois de o ver parar. É o segundo que mata.",
        ),
        (
            "creature.confins.sanguessuga_palida",
            "Sede Pálida",
            "Ela não bebe sangue, bebe lembrança. Não deixe que chegue ao refúgio.",
        ),
        (
            "creature.confins.casca_reflexo",
            "O Outro Lado do Espelho",
            "Ela usa o rosto de quem a encontra. Não hesite diante do seu.",
        ),
        (
            "creature.confins.mariposa_sem_horizonte",
            "Voo Sem Rumo",
            "Quem segue o voo perde o caminho de volta. Apague a trilha.",
        ),
        (
            "creature.confins.vigia_desfasado",
            "Fora do Tempo",
            "Ele defende uma porta que ainda não existe. Passe por ele mesmo assim.",
        ),
    ),
}


def _hunt(region: str, creature_id: str, name: str, description: str) -> ContractDefinition:
    return ContractDefinition(
        definition_id=f"CON_{region}_{creature_id.rsplit('.', 1)[-1]}",
        name=name,
        contract_type="CACA",
        region=region,
        creature_id=creature_id,
        description=description,
    )


CATALOG: tuple[ContractDefinition, ...] = tuple(
    _hunt(region, *entry) for region in REGION_CODES for entry in _HUNTS[region]
)

BY_ID = {item.definition_id: item for item in CATALOG}


def definitions_for(region: str) -> tuple[ContractDefinition, ...]:
    return tuple(item for item in CATALOG if item.region == region)


def validate_catalog() -> None:
    if len(BY_ID) != len(CATALOG):
        raise ValueError("catalog ids must be unique")
    for item in CATALOG:
        if len(item.definition_id) > 32:  # contract_instances.contract_definition_id
            raise ValueError(f"{item.definition_id}: id too long")
        if creature_for(item.creature_id).category not in TARGET_BY_CATEGORY:
            raise ValueError(f"{item.definition_id}: category without a target")


validate_catalog()
