"""Textos dos 36 Contratos novos (Caça mista, Busca, Caça de Elite e Narrativo curto).

Copiados de docs/specs/ASTERION_CONTRATOS_NOVOS_CATALOGO_PROPOSTA_2026-12-27.md, aprovado pelo
autor em 2026-12-27. Só textos e criaturas; números ficam em ``contracts_config.py``.
Cada resposta narrativa: (botão, título, texto, leva a luta).
"""

NEW_CONTRACTS: tuple[dict, ...] = (
    {
        "definition_id": "CON_R1_RESTOS",
        "name": "Restos Disputados",
        "contract_type": "CACA_DUPLA",
        "region": "R1",
        "emoji": "🥩",
        "description": (
            "Onde os cães comem, os corvos esperam, e quando a carne acaba os dois "
            "procuram mais. Os carroceiros já não sabem se olham para o chão ou para o "
            "céu. Reduza os dois antes da próxima partida."
        ),
        "creatures": (
            "dog_cinereo",
            "corvo_fuligem",
        ),
    },
    {
        "definition_id": "CON_R1_LIMPEZA",
        "name": "Limpeza da Estrada",
        "contract_type": "CACA_REGIAO",
        "region": "R1",
        "emoji": "🧹",
        "description": (
            "Não há um nome no pedido, só uma lista de coisas perdidas: um burro, dois "
            "sacos de sal, a coragem de um mensageiro. Qualquer criatura a menos é um "
            "trecho a mais que se atravessa."
        ),
    },
    {
        "definition_id": "CON_R1_CARTA",
        "name": "Carta Molhada",
        "contract_type": "BUSCA",
        "region": "R1",
        "emoji": "✉️",
        "description": (
            "Um mensageiro largou a bolsa para correr mais depressa. Voltou inteiro, sem a "
            "carta que levava. Quem a esperava continua perguntando na porta."
        ),
        "objective": "a carta perdida",
        "find_title": "✉️ A Carta",
        "find_text": (
            "Sob uma pedra chata, onde a chuva quase não chega, há um envelope endurecido "
            "de cinza e água. O lacre resistiu. Você o guarda junto ao peito sem abrir e "
            "toma o caminho de volta."
        ),
    },
    {
        "definition_id": "CON_R1_CARGA",
        "name": "Carga Tombada",
        "contract_type": "BUSCA",
        "region": "R1",
        "emoji": "🧺",
        "description": (
            "Uma carroça quebrou o eixo e ficou para trás com os mantimentos de um mês. O "
            "dono não quer a carroça. Quer saber se ainda há o que comer."
        ),
        "objective": "a carga perdida",
        "find_title": "🧺 A Carga",
        "find_text": (
            "A carroça está de lado, com as rodas cobertas de cinza. Dois cestos se "
            "abriram e já não servem. O terceiro continua amarrado, pesado e seco. Você o "
            "solta, joga a alça no ombro e vai."
        ),
    },
    {
        "definition_id": "CON_R1_ALFA",
        "name": "O Alfa",
        "contract_type": "CACA_ELITE",
        "region": "R1",
        "emoji": "🐺",
        "description": (
            "A matilha agora espera antes de atacar. Há um maior no meio dela, que escolhe "
            "quem cai primeiro. Quando um some, outro aprende o lugar. Derrube o que manda "
            "hoje."
        ),
        "creature_id": "alfa_cinereo",
    },
    {
        "definition_id": "CON_R1_SINO",
        "name": "Sino Rouco",
        "contract_type": "NARRATIVO",
        "region": "R1",
        "emoji": "🔔",
        "description": (
            "Um sino toca na estrada ao cair da luz, e não há templo por perto. Uma viúva "
            "jura que o filho saiu atrás do som e voltou sem falar. Ela quer que alguém "
            "descubra quem toca."
        ),
        "creature_id": "peregrino_calcinado",
        "scene_text": (
            "O sino está pendurado num galho seco, à altura da mão. A corda desce até o "
            "chão e some atrás de um monte de cinza, onde um homem curvado a puxa sem "
            "pressa. A batida é fraca. Entre uma e outra, ele vira a cabeça para a "
            "estrada, como quem conta quem chegou. No pescoço, traz um cordão de contas "
            "queimadas."
        ),
        "scene_speech": "— Ainda falta gente.",
        "answers": (
            (
                "✋ Segurar a Corda",
                "✋ A Corda",
                (
                    "Você fecha a mão na corda antes da próxima puxada. O homem puxa duas "
                    "vezes, sente o peso e não insiste. Senta na cinza, com as mãos "
                    "abertas no colo, e o sino fica quieto. Você o desata do galho e o "
                    "leva."
                ),
                False,
            ),
            (
                "🔪 Arrancar o Sino",
                "🔪 O Galho",
                (
                    "O galho parte com um estalo seco, e o sino bate no chão uma última "
                    "vez. O homem se levanta de uma vez, coisa que um corpo daquele não "
                    "devia fazer. A boca dele está cheia de cinza, e ele vem na sua "
                    "direção."
                ),
                True,
            ),
            (
                "🔢 Contar as Batidas",
                "🔢 A Conta",
                (
                    "Você espera e conta. São sete batidas, uma pausa, e sete de novo. Na "
                    "terceira volta, o homem perde o compasso, olha para os próprios dedos "
                    "e solta a corda. Você amarra o badalo com uma tira de pano."
                ),
                False,
            ),
        ),
    },
    {
        "definition_id": "CON_R2_PRESA",
        "name": "Presa Marcada",
        "contract_type": "CACA_DUPLA",
        "region": "R2",
        "emoji": "🐾",
        "description": (
            "A gralha grita onde há alguém ferido, e o lobo aprendeu a ouvir. Um caçador "
            "torceu o pé e passou a noite calado, com medo até de gemer. Quebre essa "
            "parceria."
        ),
        "creatures": (
            "lobo_musgoso",
            "gralha_vale",
        ),
    },
    {
        "definition_id": "CON_R2_TRILHA",
        "name": "Trilha Aberta",
        "contract_type": "CACA_REGIAO",
        "region": "R2",
        "emoji": "🪓",
        "description": (
            "Os carregadores precisam descer antes que a comida estrague. Não importa o "
            "que você derrube pelo caminho: raiz, asa ou dente. Importa que eles passem."
        ),
    },
    {
        "definition_id": "CON_R2_MOCHILA",
        "name": "Mochila Suspensa",
        "contract_type": "BUSCA",
        "region": "R2",
        "emoji": "🎒",
        "description": (
            "Uma coletora deixou a mochila presa nos galhos para escapar. Dentro estão as "
            "ferramentas com que sustenta a casa. Ela não tem como comprar outras."
        ),
        "objective": "a mochila perdida",
        "find_title": "🎒 A Mochila",
        "find_text": (
            "Você a vê balançando num galho baixo, coberta de folhas coladas. A alça está "
            "roída até a metade. Dentro, as lâminas seguem embrulhadas num pano. Você "
            "corta o cipó que a segura e a apanha antes que caia."
        ),
    },
    {
        "definition_id": "CON_R2_LANTERNA",
        "name": "Lanterna Acesa",
        "contract_type": "BUSCA",
        "region": "R2",
        "emoji": "🏮",
        "description": (
            "Alguém viu uma luz parada na névoa a noite inteira. Pode ser um viajante "
            "esperando socorro. Pode ser só o que sobrou dele. Vá até a luz."
        ),
        "objective": "o viajante perdido",
        "find_title": "🏮 O Viajante",
        "find_text": (
            "A lanterna está no chão, quase sem óleo. Ao lado dela, um homem encolhido "
            "entre duas raízes abre os olhos e demora a acreditar em você. Ele não se "
            "feriu muito. Só não sabia mais para que lado ficava a subida."
        ),
    },
    {
        "definition_id": "CON_R2_NO",
        "name": "Nó Vivo",
        "contract_type": "CACA_ELITE",
        "region": "R2",
        "emoji": "🪢",
        "description": (
            "Há um emaranhado que corre, morde e volta a se fechar. Os cordoeiros juram "
            "que ele desfaz as amarras das pontes para ver quem cai. Corte esse antes que "
            "aprenda as outras."
        ),
        "creature_id": "no_feroz",
    },
    {
        "definition_id": "CON_R2_VOZ",
        "name": "Voz Embaixo",
        "contract_type": "NARRATIVO",
        "region": "R2",
        "emoji": "🗣️",
        "description": (
            "Uma voz pede ajuda debaixo de uma das passagens, sempre na mesma hora. Os "
            "carregadores taparam os ouvidos. Um deles, sem dormir, pagou para que alguém "
            "vá ver."
        ),
        "creature_id": "peregrino_enredado",
        "scene_text": (
            "A voz vem do fundo, sob um trançado de raízes. Há uma corda amarrada a um "
            "toco, descendo para a sombra. Ela está frouxa, mas estremece a cada pedido. "
            "Na lama ao redor, só há um par de pegadas, e elas chegam sem voltar."
        ),
        "scene_speech": "— Puxa. Por favor, puxa.",
        "answers": (
            (
                "💪 Puxar a Corda",
                "💪 O Peso",
                (
                    "Você puxa, e o que sobe é mais pesado que um homem. As raízes vêm "
                    "junto. No meio delas há um corpo de pé, com os olhos abertos e a boca "
                    "ainda pedindo. Os braços dele se erguem para você."
                ),
                True,
            ),
            (
                "❓ Perguntar um Nome",
                "❓ O Silêncio",
                (
                    "Você pergunta quem está ali. A voz repete o pedido, igual, com a "
                    "mesma pausa no meio. Na quarta vez, você entende que não há resposta "
                    "lá embaixo. Corta a corda rente ao toco, e a voz se afasta até sumir."
                ),
                False,
            ),
            (
                "🪨 Jogar uma Pedra",
                "🪨 A Queda",
                (
                    "A pedra some na sombra e demora a bater. Bate em madeira oca, duas "
                    "vezes. A voz para no meio de uma palavra e não recomeça. Você marca o "
                    "toco com um corte fundo, para o próximo que passar."
                ),
                False,
            ),
        ),
    },
    {
        "definition_id": "CON_R3_ROTA",
        "name": "Rota Vigiada",
        "contract_type": "CACA_DUPLA",
        "region": "R3",
        "emoji": "🧭",
        "description": (
            "O galgo derruba quem está na linha, e o abutre já está pousado no marco "
            "seguinte. Os guias pedem a rota limpa dos dois, ou não levam mais ninguém."
        ),
        "creatures": (
            "galgo_meridiano",
            "abutre_marco",
        ),
    },
    {
        "definition_id": "CON_R3_CAMPO",
        "name": "Campo Seguro",
        "contract_type": "CACA_REGIAO",
        "region": "R3",
        "emoji": "📏",
        "description": (
            "Os colonos querem plantar antes que o vento mude. Ninguém ali sabe dar nome a "
            "tudo o que ronda o terreno. Sabem contar quantos voltam do campo. Melhore a "
            "conta."
        ),
    },
    {
        "definition_id": "CON_R3_MAPA",
        "name": "Mapa Dobrado",
        "contract_type": "BUSCA",
        "region": "R3",
        "emoji": "🗺️",
        "description": (
            "Uma guia perdeu o mapa em que anotava os desvios de cada semana. Sem ele, a "
            "próxima caravana anda às cegas. O vento já teve tempo de levá-lo longe."
        ),
        "objective": "o mapa perdido",
        "find_title": "🗺️ O Mapa",
        "find_text": (
            "O couro dobrado ficou preso entre as pedras de um marco, batendo com o vento. "
            "A tinta borrou nas bordas, mas os riscos a carvão continuam legíveis. Você o "
            "aperta sob o braço e refaz os próprios passos."
        ),
    },
    {
        "definition_id": "CON_R3_RODA",
        "name": "Roda Parada",
        "contract_type": "BUSCA",
        "region": "R3",
        "emoji": "🛞",
        "description": (
            "Uma carroça saiu do posto para uma viagem curta e não voltou na hora. Nem na "
            "seguinte. A família não sabe se ele se atrasou ou se a estrada ficou mais "
            "longa para ele."
        ),
        "objective": "o carroceiro perdido",
        "find_title": "🛞 O Carroceiro",
        "find_text": (
            "Ele está sentado na sombra da carroça, com uma roda solta ao lado. Jura que "
            "parou há uma hora, e a barba dele diz outra coisa. Você divide a água, ajuda "
            "a calçar o eixo e aponta a direção do posto."
        ),
    },
    {
        "definition_id": "CON_R3_LIDER",
        "name": "Líder Veloz",
        "contract_type": "CACA_ELITE",
        "region": "R3",
        "emoji": "🐕",
        "description": (
            "Os galgos correm em bando quando há um maior à frente. Ele não desvia de "
            "cerca, de gente nem de fogo. Pare o que puxa a corrida, e os outros se "
            "espalham."
        ),
        "creature_id": "alfa_horizonte",
    },
    {
        "definition_id": "CON_R3_AGUA",
        "name": "Água Contada",
        "contract_type": "NARRATIVO",
        "region": "R3",
        "emoji": "💧",
        "description": (
            "Os odres deixados no abrigo amanhecem mais leves. Os colonos já brigaram "
            "entre si por causa disso. Alguém precisa descobrir quem bebe."
        ),
        "creature_id": "errante_valas",
        "scene_text": (
            "As marcas saem do abrigo e descem para uma vala seca. No fundo, um vulto "
            "coberto de poeira segura um odre contra o peito. Ele não bebe. Derrama a "
            "água, gole por gole, numa rachadura do chão, e espera. Há outros odres vazios "
            "enfileirados ao lado."
        ),
        "scene_speech": "— O canal está quase cheio.",
        "answers": (
            (
                "✊ Tomar o Odre",
                "✊ O Odre",
                (
                    "Você agarra o couro e puxa. O vulto não solta. Levanta-se junto, com "
                    "a poeira escorrendo dos ombros, e a outra mão já procura o seu "
                    "pescoço. O odre fica entre os dois."
                ),
                True,
            ),
            (
                "🤝 Oferecer o Seu",
                "🤝 A Troca",
                (
                    "Você estende o próprio cantil. Ele aceita, esvazia tudo na rachadura "
                    "e, com cuidado, entrega de volta o odre que segurava. Depois segue "
                    "pela vala, procurando outra fenda. Você recolhe o que ainda serve."
                ),
                False,
            ),
            (
                "📣 Avisar que Encheu",
                "📣 O Aviso",
                (
                    "Você diz que o canal já está cheio. O vulto olha a rachadura por "
                    "muito tempo, assente e larga o odre. Caminha vala acima, devagar, "
                    "como quem termina o turno. Você junta os couros e volta ao abrigo."
                ),
                False,
            ),
        ),
    },
    {
        "definition_id": "CON_R4_MARGEM",
        "name": "Margem Livre",
        "contract_type": "CACA_DUPLA",
        "region": "R4",
        "emoji": "🛶",
        "description": (
            "Quem foge dos cães corre para a água, e é lá que as garças esperam. Os "
            "barqueiros querem atracar sem escolher de que modo sangrar."
        ),
        "creatures": (
            "cao_salmoura",
            "garca_ferruginosa",
        ),
    },
    {
        "definition_id": "CON_R4_VARZEA",
        "name": "Várzea Limpa",
        "contract_type": "CACA_REGIAO",
        "region": "R4",
        "emoji": "🔱",
        "description": (
            "A maré baixou e deixou tudo à vista, inclusive o que devia ficar no fundo. Os "
            "moradores pedem braços antes que a água volte a esconder. Derrube o que "
            "encontrar."
        ),
    },
    {
        "definition_id": "CON_R4_FRASCOS",
        "name": "Frascos Perdidos",
        "contract_type": "BUSCA",
        "region": "R4",
        "emoji": "🫙",
        "description": (
            "Uma caixa de remédios caiu do barco na travessia. Há gente febril esperando "
            "no porto, e não haverá outra remessa tão cedo."
        ),
        "objective": "a caixa de remédios",
        "find_title": "🫙 A Caixa",
        "find_text": (
            "A caixa encalhou entre os juncos, com a tampa para cima. A água rubra manchou "
            "a madeira, mas a palha lá dentro está seca e os frascos, inteiros. Você a "
            "ergue acima da cintura e procura chão firme."
        ),
    },
    {
        "definition_id": "CON_R4_CADERNO",
        "name": "Caderno Salgado",
        "contract_type": "BUSCA",
        "region": "R4",
        "emoji": "📒",
        "description": (
            "Uma barqueira perdeu o caderno onde anota quem lhe deve e a quem ela deve. "
            "Sem as páginas, cada dívida vira uma briga. Ela pede que você não leia."
        ),
        "objective": "o caderno de contas",
        "find_title": "📒 O Caderno",
        "find_text": (
            "Ele está enfiado na forquilha de um tronco, inchado de água salgada. As "
            "folhas grudaram umas nas outras, o que ao menos guarda os segredos. Você o "
            "embrulha num pano e o leva sem abrir."
        ),
    },
    {
        "definition_id": "CON_R4_UIVO",
        "name": "Uivo Fundo",
        "contract_type": "CACA_ELITE",
        "region": "R4",
        "emoji": "👑",
        "description": (
            "Os cães do dique pararam de latir juntos. Agora esperam um uivo mais grave, e "
            "só então avançam. Encontre quem dá a ordem da noite e encerre-a."
        ),
        "creature_id": "alfa_salmoura",
    },
    {
        "definition_id": "CON_R4_PORTA",
        "name": "Porta Batida",
        "contract_type": "NARRATIVO",
        "region": "R4",
        "emoji": "🚪",
        "description": (
            "Batem nas palafitas depois do escurecer, três vezes, e deixam um recipiente "
            "vazio no degrau. Quem abriu a porta não quer contar o que viu. Descubra o que "
            "vêm buscar."
        ),
        "creature_id": "portador_rubro",
        "scene_text": (
            "A figura está parada diante de uma casa de porta trancada. Traz nas costas "
            "uma armação com recipientes de vidro turvo, e um deles já está erguido para o "
            "degrau. Bate três vezes. Lá dentro, alguém segura o choro de uma criança. A "
            "figura vira o rosto coberto para você."
        ),
        "scene_speech": "— Entrega pendente.",
        "answers": (
            (
                "🛡️ Ficar na Porta",
                "🛡️ O Degrau",
                (
                    "Você se põe entre a figura e a madeira. Ela inclina a cabeça, mede o "
                    "seu corpo de cima a baixo e desenrola um tubo fino do braço. A "
                    "criança atrás da porta para de chorar. A figura avança."
                ),
                True,
            ),
            (
                "🫙 Levar o Recipiente",
                "🫙 A Isca",
                (
                    "Você apanha o vidro do degrau e anda para longe das casas. A figura o "
                    "segue, sempre à mesma distância, até a beira do canal. Você lança o "
                    "recipiente na água, e ela entra atrás, sem hesitar."
                ),
                False,
            ),
            (
                "📝 Riscar a Lista",
                "📝 A Baixa",
                (
                    "Há uma placa de anotações presa à armação. Você passa a lâmina sobre "
                    "a última linha. A figura consulta a placa, demora, recolhe o "
                    "recipiente e toma o caminho de onde veio. A porta não se abre."
                ),
                False,
            ),
        ),
    },
    {
        "definition_id": "CON_R5_SUBIDA",
        "name": "Subida Perigosa",
        "contract_type": "CACA_DUPLA",
        "region": "R5",
        "emoji": "🧗",
        "description": (
            "O lobo encurrala na borda e o abutre termina o serviço com as asas. Nenhum "
            "carregador sobe sozinho, e em dupla tampouco voltam todos. Limpe a subida."
        ),
        "creatures": (
            "creature.altos.lobo_escarpa",
            "creature.altos.abutre_fuligem",
        ),
    },
    {
        "definition_id": "CON_R5_PASSAGEM",
        "name": "Passagem Alta",
        "contract_type": "CACA_REGIAO",
        "region": "R5",
        "emoji": "📦",
        "description": (
            "O comboio está parado no frio, com os fardos no chão. Cada noite ali custa "
            "mais que a carga. Abra caminho contra o que houver na pedra, no cabo ou no ar."
        ),
    },
    {
        "definition_id": "CON_R5_FERRAMENTAS",
        "name": "Ferramentas Caídas",
        "contract_type": "BUSCA",
        "region": "R5",
        "emoji": "🧰",
        "description": (
            "Um ferreiro viu o rolo de ferramentas escorregar pela borda. Ouviu quando "
            "parou, lá embaixo. Sem ele não há conserto de cabo nem de gancho."
        ),
        "objective": "o rolo de ferramentas",
        "find_title": "🧰 O Rolo",
        "find_text": (
            "O rolo de couro ficou preso numa saliência, a um braço abaixo do caminho. "
            "Você se deita na pedra gelada, estica a mão e o pesca pela correia. Alguma "
            "peça tilinta lá dentro. Parece estar tudo ali."
        ),
    },
    {
        "definition_id": "CON_R5_PEGADAS",
        "name": "Pegadas na Neve",
        "contract_type": "BUSCA",
        "region": "R5",
        "emoji": "🧣",
        "description": (
            "Uma carregadora se separou do grupo quando a fuligem desceu. Levava pouca "
            "roupa e nenhum fogo. O grupo esperou o quanto pôde."
        ),
        "objective": "a carregadora perdida",
        "find_title": "🧣 A Carregadora",
        "find_text": (
            "Você a encontra sob uma laje, abraçada aos joelhos, com os lábios roxos e a "
            "carga ainda ao lado. Ela resmunga que não largaria o fardo. Você a põe de pé, "
            "passa o braço dela pelo ombro e começa a descer."
        ),
    },
    {
        "definition_id": "CON_R5_CHIFRE",
        "name": "Chifre Maior",
        "contract_type": "CACA_ELITE",
        "region": "R5",
        "emoji": "🐏",
        "description": (
            "Há marcas fundas na parede, na altura do peito, e um trecho de caminho a "
            "menos a cada semana. O que faz isso não foge de ninguém. Derrube-o antes que "
            "derrube a passagem."
        ),
        "creature_id": "elite.altos.quebra_escarpas",
    },
    {
        "definition_id": "CON_R5_LUGAR",
        "name": "Lugar Vago",
        "contract_type": "NARRATIVO",
        "region": "R5",
        "emoji": "🕯️",
        "description": (
            "No abrigo de pedra, alguém deixa todo dia um prato de comida para um vigia "
            "que não desce. O prato volta cheio. Quem cozinha pede que você o leve até lá."
        ),
        "creature_id": "creature.altos.carneiro_peso",
        "scene_text": (
            "O posto é um buraco de pedra com um banco e um cobertor duro de gelo. O banco "
            "está vazio. Há rastros de botas rumo à parte estreita do caminho e, ali, um "
            "carneiro enorme de cabeça baixa, imóvel. Atrás dele, encostado à parede, um "
            "homem não ousa se mexer."
        ),
        "scene_speech": "— Não faça barulho. Faz horas.",
        "answers": (
            (
                "📢 Chamar o Bicho",
                "📢 A Marrada",
                (
                    "Você grita e bate a arma na pedra. A cabeça pesada gira na sua "
                    "direção, e o homem escorrega para longe pela parede. Os cascos raspam "
                    "o chão uma vez. Não há espaço para sair da frente."
                ),
                True,
            ),
            (
                "🍲 Empurrar o Prato",
                "🍲 O Cheiro",
                (
                    "Você deixa o prato no chão e o empurra com o pé até a parte larga. O "
                    "carneiro cheira o ar, vem devagar e afunda o focinho na comida. O "
                    "vigia passa por trás, sem respirar. Vai comer depois."
                ),
                False,
            ),
            (
                "⏳ Esperar com Ele",
                "⏳ A Espera",
                (
                    "Você se senta onde o homem possa vê-lo e não diz nada. O frio entra "
                    "pelas botas. Muito depois, o carneiro bufa, dá meia-volta e sobe a "
                    "encosta. O vigia desaba no banco e aceita o prato."
                ),
                False,
            ),
        ),
    },
    {
        "definition_id": "CON_R6_AVISO",
        "name": "Aviso Falso",
        "contract_type": "CACA_DUPLA",
        "region": "R6",
        "emoji": "🌫️",
        "description": (
            "A gralha grita de um lado e o cão chega pelo outro. Quem aprendeu a confiar "
            "no ouvido já não volta para ensinar. Cale o aviso e o que vem depois dele."
        ),
        "creatures": (
            "creature.confins.cao_nevoa",
            "creature.confins.gralha_duas_sombras",
        ),
    },
    {
        "definition_id": "CON_R6_VOLTA",
        "name": "Volta Segura",
        "contract_type": "CACA_REGIAO",
        "region": "R6",
        "emoji": "🔥",
        "description": (
            "O refúgio pede que o entorno fique quieto por uma noite. Ninguém sabe dizer "
            "quantas coisas rondam, porque algumas são contadas duas vezes. Derrube as que "
            "puder."
        ),
    },
    {
        "definition_id": "CON_R6_REGISTRO",
        "name": "Registro Perdido",
        "contract_type": "BUSCA",
        "region": "R6",
        "emoji": "📖",
        "description": (
            "O vento arrancou uma folha do livro de chegadas do refúgio. Há nomes ali que "
            "ninguém decorou. Sem ela, não se sabe quem ainda está lá fora."
        ),
        "objective": "a folha do registro",
        "find_title": "📖 A Folha",
        "find_text": (
            "A folha está presa sob uma pedra, posta ali com capricho, e você não sabe por "
            "quem. A letra é a do livro. Há um nome escrito duas vezes. Você dobra o papel "
            "e o leva sem corrigir nada."
        ),
    },
    {
        "definition_id": "CON_R6_BAGAGEM",
        "name": "Bagagem Adiantada",
        "contract_type": "BUSCA",
        "region": "R6",
        "emoji": "🧳",
        "description": (
            "Um viajante chegou ao refúgio sem a mala e jura que ainda não a perdeu. Ela "
            "está em algum ponto do caminho. Traga-a antes que ele mude de ideia."
        ),
        "objective": "a mala do viajante",
        "find_title": "🧳 A Mala",
        "find_text": (
            "Ela está no meio da estrada, limpa, sem uma gota de orvalho. Ao lado há "
            "marcas de quem a pousou com calma e seguiu andando. A alça ainda guarda algum "
            "calor. Você a apanha e não espera para ver o dono das marcas."
        ),
    },
    {
        "definition_id": "CON_R6_PEGADAS",
        "name": "Duas Pegadas",
        "contract_type": "CACA_ELITE",
        "region": "R6",
        "emoji": "👣",
        "description": (
            "Os rastros aparecem aos pares, lado a lado, e há um só animal. Os guias param "
            "o grupo quando os veem. Vá até onde eles param e termine o que deixa essas "
            "marcas."
        ),
        "creature_id": "elite.confins.predador_duas_pegadas",
    },
    {
        "definition_id": "CON_R6_PERGUNTA",
        "name": "Mesma Pergunta",
        "contract_type": "NARRATIVO",
        "region": "R6",
        "emoji": "🚶",
        "description": (
            "Um homem bate no refúgio, pergunta se já é amanhã e vai embora. Voltou quatro "
            "vezes na mesma noite. Os moradores querem dormir e não querem ser cruéis."
        ),
        "creature_id": "creature.confins.andarilho_repetido",
        "scene_text": (
            "Você o alcança pouco depois da última luz do abrigo. Ele anda em passos "
            "iguais, pisando nas próprias pegadas, com um chapéu molhado nas mãos. Para ao "
            "ouvir você. A roupa dele está limpa demais para quem andou a noite toda. Os "
            "olhos esperam uma resposta."
        ),
        "scene_speech": "— Desculpe o incômodo. Já é amanhã?",
        "answers": (
            (
                "🌅 Responder que Sim",
                "🌅 O Amanhã",
                (
                    "Ele sorri, aliviado, e põe o chapéu. Agradece duas vezes, com as "
                    "mesmas palavras, e segue para longe do refúgio. As pegadas novas não "
                    "repetem as antigas. Você volta para avisar que podem dormir."
                ),
                False,
            ),
            (
                "🌙 Dizer que Não",
                "🌙 A Noite",
                (
                    "O sorriso dele não muda, mas o chapéu cai. Ele pergunta de novo, mais "
                    "perto, e de novo, já sem pausa entre as palavras. Na última vez, as "
                    "mãos dele vêm antes da voz."
                ),
                True,
            ),
            (
                "👣 Apagar as Pegadas",
                "👣 A Trilha",
                (
                    "Você arrasta a bota sobre o rastro que leva ao abrigo. O homem "
                    "procura o próximo passo, não acha e olha em volta. Escolhe outra "
                    "direção e vai por ela, devagar, sem perguntar nada."
                ),
                False,
            ),
        ),
    },
)
