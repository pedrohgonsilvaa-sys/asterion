"""Catálogo dos Contratos Regionais: a Caça (uma criatura) e os tipos novos.

Aprovado pelo autor em 2026-12-23 (docs/specs/ASTERION_CONTRATOS_CRIATURAS_PROPOSTA_2026-12-23.md).
Os textos dos tipos novos ficam em ``contracts_new_texts.py``. Sem números de jogo aqui: a
quantidade vem de ``contracts_config``.
"""

from __future__ import annotations

from dataclasses import dataclass

from asterion.domain import contracts_config as cfg
from asterion.domain.contracts_config import REGION_CODES, TARGET_BY_CATEGORY
from asterion.domain.contracts_new_texts import NEW_CONTRACTS
from asterion.domain.item_names import pluralize_item
from asterion.domain.road import creature_for

TYPE_LABEL = {"CACA": "Caça"}

# Nomes que a regra geral de plural não acerta.
_CREATURE_PLURALS = {
    "Custódio Sem Rosto": "Custódios Sem Rosto",
    "Mariposa sem Horizonte": "Mariposas sem Horizonte",
    "Cervo Ferrugem": "Cervos Ferrugem",
}


def creature_plural(name: str) -> str:
    if name.startswith("Cão "):
        return "Cães" + pluralize_item(name, 2).removeprefix("Cões")
    return _CREATURE_PLURALS.get(name) or pluralize_item(name, 2)


@dataclass(frozen=True, slots=True)
class ContractAnswer:
    button: str
    title: str
    text: str
    fight: bool


@dataclass(frozen=True, slots=True)
class ContractDefinition:
    definition_id: str
    name: str
    contract_type: str
    region: str  # R1..R6
    creature_id: str  # vazio na Caça mista e na Busca; no Narrativo é a criatura da luta
    description: str
    emoji: str = ""  # vazio na Caça: vale o emoji da criatura
    creatures: tuple[str, ...] = ()  # as duas espécies da Caça mista
    objective: str = ""
    find_title: str = ""
    find_text: str = ""
    scene_text: str = ""
    scene_speech: str = ""
    answers: tuple[ContractAnswer, ...] = ()

    @property
    def creature_name(self) -> str:
        """Nome do que o contrato pede, para as linhas de progresso."""
        if self.contract_type == cfg.PAIR:
            return " e ".join(creature_for(key).name for key in self.creatures)
        if self.contract_type == cfg.FREE:
            return "Criaturas da Região"
        if self.contract_type == cfg.SEARCH:
            return "Achados"
        if self.contract_type == cfg.STORY:
            return "Cena"
        return creature_for(self.creature_id).name

    @property
    def target_name(self) -> str:
        """Na Caça, a criatura no plural (todo contrato de Caça pede 2 ou 3)."""
        if self.contract_type == cfg.CACA:
            return creature_plural(self.creature_name)
        return self.creature_name

    @property
    def target(self) -> int:
        if self.contract_type == cfg.CACA:
            return TARGET_BY_CATEGORY[creature_for(self.creature_id).category]
        return cfg.TARGET_BY_TYPE[self.contract_type]

    @property
    def required_creatures(self) -> tuple[str, ...]:
        """Criaturas que precisam ser alcançáveis para o contrato ser oferecido."""
        if self.contract_type in (cfg.CACA, cfg.ELITE):
            return (self.creature_id,)
        return self.creatures

    @property
    def reward_profile(self) -> str:
        return f"REWARD_{self.region}_{self.contract_type}"


# Região -> (criatura, nome do contrato, texto do contrato).
_HUNTS: dict[str, tuple[tuple[str, str, str], ...]] = {
    "R1": (
        (
            "dog_cinereo",
            "Matilha da Estrada",
            "Os cães voltaram a cercar quem viaja só. Primeiro somem as provisões, depois o "
            "cavalo, e por fim ninguém chega para contar o resto. A próxima caravana parte em "
            "breve, e a matilha já sabe o caminho.",
        ),
        (
            "peregrino_calcinado",
            "Romaria Sem Fim",
            "Eles ainda caminham para um templo que queimou há muito tempo. Rezam com a boca "
            "cheia de cinza e levam junto quem cruza a procissão. O fogo negou descanso a eles. "
            "Você não precisa negar.",
        ),
        (
            "roedor_escombro",
            "Dentes no Entulho",
            "À noite, algo rói as pedras do Vigia. De manhã há mais pó no chão e menos muro de "
            "pé. Quem dorme encostado naquela parede já acordou com marcas de dentes na bota.",
        ),
        (
            "corvo_fuligem",
            "Asas de Mau Agouro",
            "Os corvos aprenderam a seguir os vivos. Voam baixo, calados, e só descem quando "
            "alguém tropeça. Na última semana, três viajantes foram achados pelo barulho das "
            "asas.",
        ),
        (
            "aranha_cinza",
            "Teias na Cinza",
            "Dois batedores sumiram entre as teias. As botas ficaram penduradas, ainda "
            "amarradas. Ninguém pede que você traga os dois de volta, só que não haja um "
            "terceiro.",
        ),
        (
            "cervo_escoriado",
            "Galhada Ferida",
            "A dor tirou do cervo o medo de gente. Ele investe contra lanternas, carroças e "
            "crianças, e a pele aberta nunca fecha. Acabe com o sofrimento dele antes que vire "
            "o nosso.",
        ),
        (
            "carnical_fuligem",
            "Fome Antiga",
            "As covas rasas foram abertas de novo, e desta vez de fora para dentro. As famílias "
            "já não sabem o que enterraram. Encontre quem anda comendo os nossos mortos.",
        ),
        (
            "mariposa_brasa",
            "Luz que Queima",
            "Onde elas pousam, o que restou do bosque volta a arder. De longe parecem "
            "lanternas, e há quem as siga achando que encontrou abrigo. Apague essa luz.",
        ),
        (
            "vigia_rachado",
            "A Última Ronda",
            "O posto caiu há anos, mas a guarda não parou. Eles ainda cobram a senha de quem "
            "passa, e ninguém vivo se lembra dela. Encerre o turno.",
        ),
        (
            "custodio_sem_rosto",
            "Guarda Sem Nome",
            "Riscaram o nome dele dos registros, e o rosto foi junto. O que sobrou continua de "
            "pé, guardando uma porta que ninguém mandou guardar. Falta riscar o resto.",
        ),
    ),
    "R2": (
        (
            "lobo_musgoso",
            "Uivos sob o Musgo",
            "O musgo cresceu no pelo e abafou os passos. Os lenhadores dizem que o silêncio "
            "chega antes do lobo. Quando se ouve o uivo, já é tarde para correr.",
        ),
        (
            "gralha_vale",
            "Vozes nos Galhos",
            "Elas repetem a voz dos enforcados: um pedido de água, um nome, um perdão. Na "
            "semana passada, uma mulher seguiu a voz do marido até a beira. Faça os galhos se "
            "calarem.",
        ),
        (
            "lesma_turfa",
            "Rastro de Lodo",
            "O rastro delas come o couro, depois a sola, depois o pé. A passagem ficou coberta "
            "de lodo brilhante, e os carregadores se recusam a descer. Limpe o caminho.",
        ),
        (
            "broto_estrangulador",
            "Raiz que Aperta",
            "Brotou outra vez entre as pedras do claustro. É fino, verde e quase bonito, até "
            "encontrar algo que respire. Corte antes que alcance uma garganta.",
        ),
        (
            "peregrino_enredado",
            "O Caminhante Preso",
            "A mata o segura de pé e o faz andar. Os olhos ainda acompanham quem passa, e "
            "talvez ainda peçam ajuda. Solte-o do único jeito que resta.",
        ),
        (
            "aranha_cipo",
            "Fios da Mata",
            "Nem todo cipó é cipó. Os que tremem sem vento têm dono, e ele desce sem pressa. "
            "Abra caminho entre os fios antes que alguém se apoie no errado.",
        ),
        (
            "cervo_no",
            "Chifres Atados",
            "Os laços presos nos chifres ainda têm peso, e às vezes ainda têm dono. O som da "
            "corda arrastando na folha não deixa ninguém dormir. Traga silêncio à trilha.",
        ),
        (
            "sanguessuga_turfa",
            "Sede do Brejo",
            "Quem atravessa a turfa chega pálido, quando chega. Elas esperam sob a água parada "
            "e só soltam quando não resta calor. Reduza a sede do brejo.",
        ),
        (
            "casca_errante",
            "O Tronco que Anda",
            "Ontem a árvore estava do outro lado da trilha. Hoje há sangue na casca e uma "
            "mochila presa às raízes. Derrube-a de vez, antes que mude de lugar outra noite.",
        ),
        (
            "mariposa_breu_verde",
            "Pó Verde",
            "O pó das asas dá sono, e quem dorme ali não acorda. Encontraram um acampamento "
            "inteiro deitado em volta da fogueira apagada. Limpe o ar da mata.",
        ),
        (
            "vigia_enraizado",
            "Sentinela de Raiz",
            "Ele jurou não deixar o posto, e o posto o tomou ao pé da letra. Criou raiz, perdeu "
            "a fala e já não reconhece os seus. Libere a passagem do claustro.",
        ),
    ),
    "R3": (
        (
            "galgo_meridiano",
            "Corrida ao Meridiano",
            "Eles correm em linha reta e atropelam o que estiver nela. Não caçam por fome, só "
            "não sabem parar. Uma família de colonos estava no caminho. Pare a corrida.",
        ),
        (
            "abutre_marco",
            "Sombra sobre os Marcos",
            "Pousam nos marcos de pedra e esperam alguém errar a conta dos passos. Nunca "
            "precisaram esperar muito. Tire essa sombra da rota antes da próxima travessia.",
        ),
        (
            "lebre_marco_torto",
            "Saltos Tortos",
            "Quem segue a lebre anda em círculos até cair. Os rastros dos perdidos formam "
            "desenhos no campo, todos em volta do mesmo ponto. Acabe com o engano.",
        ),
        (
            "aferidor_solto",
            "Medida Errada",
            "O instrumento escapou da bancada e continuou o trabalho. Agora mede ossos, e "
            "corrige os que saem da medida. Desmonte-o antes da próxima aferição.",
        ),
        (
            "errante_valas",
            "Quem Vaga nas Valas",
            "Há passos nas valas secas, e nenhum deles é nosso. Param quando se escuta e voltam "
            "quando se dorme. Descubra quem anda ali e termine com isso.",
        ),
        (
            "escaravelho_canal",
            "Carapaça Seca",
            "Eles empilham cascas e entulho nos canais que ainda podem trazer água. Rio acima "
            "há uma poça. Rio abaixo há sede. Abra o leito.",
        ),
        (
            "cervo_horizonte",
            "Galhada ao Longe",
            "Parece sempre distante, até estar em cima de você. Os caçadores juram que miraram "
            "longe, e os que voltaram trazem a marca da galhada nas costas. Cace antes de ser "
            "alcançado.",
        ),
        (
            "serpe_campinas",
            "Escamas no Capim",
            "O capim se move sem vento e se fecha sem barulho. Dos três pastores que foram ver, "
            "voltou o cajado de um. Encontre o que rasteja ali.",
        ),
        (
            "casco_invertido",
            "O Peso ao Contrário",
            "O que ele pisa cai para cima. Já levou uma cerca, um poço e metade de um celeiro. "
            "Derrube-o antes que leve o posto junto, com todos dentro.",
        ),
        (
            "mariposa_eixo",
            "Voo em Falso",
            "As asas delas desviam as agulhas do observatório. Duas patrulhas seguiram a "
            "bússola e entraram no vazio, uma atrás da outra. Sem agulha firme, ninguém acha o "
            "norte.",
        ),
        (
            "vigia_meridiano",
            "Olhos do Observatório",
            "Ele ainda anota cada viajante, com hora e direção. Nenhum nome da lista chegou ao "
            "destino. Feche esse registro antes que ele escreva o seu.",
        ),
    ),
    "R4": (
        (
            "cao_salmoura",
            "Latidos no Sal",
            "O sal conserva até o que devia ter morrido. Eles latem toda noite no dique, no "
            "mesmo compasso das ondas, e os guardas já não respondem ao chamado. Silencie os "
            "latidos.",
        ),
        (
            "garca_ferruginosa",
            "Bico de Ferrugem",
            "Um corte daquele bico apodrece em um dia. Os barqueiros perderam dedos, depois "
            "mãos, depois a coragem de sair. Afaste as garças da margem.",
        ),
        (
            "caramujo_horto",
            "Casca Rubra",
            "Eles comem as mudas e bebem o que as rega. A casca foi ficando vermelha, e o horto "
            "foi ficando vazio. Limpe os canteiros antes que procurem outra fonte.",
        ),
        (
            "enguia_tubo",
            "Entupimento",
            "A água das galerias parou, e algo se mexe no cano. O último que enfiou o braço "
            "para desentupir não conseguiu tirar. Desta vez, vá com a arma na mão.",
        ),
        (
            "portador_rubro",
            "Carga de Sangue",
            "Ele ainda faz a entrega, todas as noites, na mesma rota. Só que a carga agora é "
            "gente, e o recipiente nunca enche. Intercepte antes da próxima parada.",
        ),
        (
            "aranha_junco",
            "Teias no Junco",
            "Os pescadores não voltaram para buscar as redes. Alguém terminou o trabalho por "
            "eles, com fio mais fino e nó mais firme. O junco inteiro treme quando se toca numa "
            "ponta.",
        ),
        (
            "cervo_ferrugem",
            "Chifres Oxidados",
            "A ferrugem subiu pelos chifres e chegou aos olhos. Ele já não vê, então ataca tudo "
            "que se move, e a várzea nunca fica parada. Derrube-o antes que ache as casas.",
        ),
        (
            "lampreia_varzea",
            "Boca da Várzea",
            "Onde a várzea é calma, há uma boca aberta. As crianças aprenderam a não brincar na "
            "água lisa, e os adultos aprenderam tarde. Feche algumas dessas bocas.",
        ),
        (
            "enxerto_horto",
            "Colheita Errada",
            "Plantaram carne junto com a raiz, e ela vingou. Agora os canteiros sangram quando "
            "podados, e algo neles aprendeu a ficar de pé. Faça a colheita.",
        ),
        (
            "mariposa_soro",
            "Asas de Soro",
            "O soro pinga das asas e atrai coisa pior. Onde caiu a última gota, a margem "
            "amanheceu cheia de pegadas. Derrube-as antes que cheguem à água de beber.",
        ),
        (
            "vigia_hemaris",
            "O Guarda das Galerias",
            "Ele cobra passagem em sangue, e o preço sobe a cada noite. Quem pagou uma vez não "
            "teve com que pagar a volta. Quebre o pedágio.",
        ),
    ),
    "R5": (
        (
            "creature.altos.pombo_selo",
            "Mensagem Interceptada",
            "Os pombos ainda levam ordens de quem já morreu. O pior é que ainda há quem "
            "obedeça. Que nenhuma mensagem chegue desta vez.",
        ),
        (
            "creature.altos.abutre_fuligem",
            "Círculos na Fuligem",
            "Eles giram no alto à espera de uma queda, e aprenderam a provocá-la. Dois "
            "carregadores perderam o pé ontem, com as asas batendo no rosto. Dê a eles a "
            "própria queda.",
        ),
        (
            "creature.altos.lobo_escarpa",
            "Garras na Escarpa",
            "Descem a pedra sem fazer barulho e sobem com a presa entre os dentes. Do "
            "acampamento só se ouve o cascalho rolando. Cace-os onde o chão é firme.",
        ),
        (
            "creature.altos.escaravelho_basalto",
            "Couraça de Pedra",
            "Eles roem os apoios de pedra, e o teto já estala sobre os trabalhadores. Ninguém "
            "quer ser o último a entrar. Rache a couraça antes que a rocha rache.",
        ),
        (
            "creature.altos.carneiro_peso",
            "Marrada",
            "Uma investida basta para jogar um homem no vazio. Ele não persegue nem recua, só "
            "espera na parte estreita do caminho. Limpe a passagem.",
        ),
        (
            "creature.altos.quebra_cabos",
            "Cabos Cortados",
            "Três cabos cortados em uma semana, sempre com carga e gente pendurada. As marcas "
            "não são de faca. Ache quem anda com os dentes neles.",
        ),
        (
            "creature.altos.lagarto_escoria",
            "Sangue de Escória",
            "O sangue dele ainda queima depois de morto, e atravessa sola, tábua e osso. Os "
            "ferreiros querem distância, e os mineiros querem o caminho de volta. Cuidado com "
            "as botas.",
        ),
        (
            "creature.altos.morcego_chamine",
            "O Que Vive na Chaminé",
            "Acenderam o forno, e a chaminé gritou. Desde então ninguém acende mais nada, e o "
            "frio começou a levar os velhos. Esvazie o ninho.",
        ),
        (
            "creature.altos.carcaca_mineral",
            "Corpo de Minério",
            "A pedra tomou o corpo e continuou o trabalho. Ela ainda bate a picareta que já não "
            "segura, e cava onde houver algo macio. Encerre a jornada.",
        ),
        (
            "creature.altos.vigia_carga",
            "Turno Eterno",
            "Ele espera a troca da guarda desde antes de a bastilha cair. Trata cada recém- "
            "chegado como atraso, e atraso se paga com a vida. Ninguém veio rendê-lo. Seja "
            "você.",
        ),
    ),
    "R6": (
        (
            "creature.confins.cao_nevoa",
            "Faro na Névoa",
            "Você não os vê, mas eles já têm o seu cheiro. Primeiro some o som, depois some "
            "quem vinha atrás na fila. Ataque antes que a névoa se feche.",
        ),
        (
            "creature.confins.gralha_duas_sombras",
            "Duas Sombras, Um Corpo",
            "Ela voa com duas sombras, e só uma delas sangra. Os que atiraram na errada não "
            "tiveram tempo para outra flecha. Descubra qual é a verdadeira.",
        ),
        (
            "creature.confins.lebre_dobra",
            "Um Salto Além",
            "Ela cai antes de ter saltado. Os caçadores chegam sempre um instante depois, e "
            "alguns ainda não chegaram. Espere no lugar certo.",
        ),
        (
            "creature.confins.caranguejo_referencia",
            "Ponto Fixo",
            "Tudo se move em volta dele, e ele não sai do lugar. Os guias o usavam como marco, "
            "até que o marco começou a escolher quem passa. Tire-o dali.",
        ),
        (
            "creature.confins.andarilho_repetido",
            "Outra Vez Ele",
            "Já o enterraram duas vezes, e nas duas ele ajudou a cavar. Voltou com a mesma "
            "roupa e a mesma pergunta. Desta vez, faça durar.",
        ),
        (
            "creature.confins.aranha_limiar",
            "Teia do Limiar",
            "A teia prende dos dois lados da passagem. Quem ficou no fio ainda se mexe, mas não "
            "aqui. Corte por este lado e não olhe para o outro.",
        ),
        (
            "creature.confins.cervo_passo_duplo",
            "O Segundo Passo",
            "Você ouve o passo depois de vê-lo parar. O primeiro é aviso, e é o segundo que "
            "mata. Aprenda a contar antes de chegar perto.",
        ),
        (
            "creature.confins.sanguessuga_palida",
            "Sede Pálida",
            "Ela não bebe sangue, bebe lembrança. O último atacado voltou inteiro e não "
            "reconheceu a filha. Não deixe que chegue ao refúgio.",
        ),
        (
            "creature.confins.casca_reflexo",
            "O Outro Lado do Espelho",
            "Ela usa o rosto de quem a encontra, com o mesmo medo e a mesma voz. Quem hesitou "
            "deixou o próprio rosto com ela. Não hesite diante do seu.",
        ),
        (
            "creature.confins.mariposa_sem_horizonte",
            "Voo Sem Rumo",
            "Quem segue o voo delas perde o caminho de volta, depois perde a vontade de voltar. "
            "Há pegadas que terminam no meio do nada. Apague a trilha.",
        ),
        (
            "creature.confins.vigia_desfasado",
            "Fora do Tempo",
            "Ele defende uma porta que ainda não existe e pune quem ainda não a cruzou. Não "
            "adianta explicar que é cedo. Passe por ele mesmo assim.",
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

def _new(entry: dict) -> ContractDefinition:
    answers = tuple(ContractAnswer(*answer) for answer in entry.get("answers", ()))
    return ContractDefinition(**{"creature_id": "", **entry, "answers": answers})


NEW_CATALOG: tuple[ContractDefinition, ...] = tuple(_new(entry) for entry in NEW_CONTRACTS)
FULL_CATALOG = CATALOG + NEW_CATALOG
BY_ID = {item.definition_id: item for item in FULL_CATALOG}


def definitions_for(region: str) -> tuple[ContractDefinition, ...]:
    """Só a Caça por criatura."""
    return tuple(item for item in CATALOG if item.region == region)


def new_definitions_for(region: str) -> tuple[ContractDefinition, ...]:
    return tuple(item for item in NEW_CATALOG if item.region == region)


def validate_catalog() -> None:
    if len(BY_ID) != len(FULL_CATALOG):
        raise ValueError("catalog ids must be unique")
    for item in FULL_CATALOG:
        if len(item.definition_id) > 32:  # contract_instances.contract_definition_id
            raise ValueError(f"{item.definition_id}: id too long")
        for creature_id in {item.creature_id, *item.creatures} - {""}:
            creature_for(creature_id)
        if item.contract_type == cfg.CACA:
            if creature_for(item.creature_id).category not in TARGET_BY_CATEGORY:
                raise ValueError(f"{item.definition_id}: category without a target")


validate_catalog()
