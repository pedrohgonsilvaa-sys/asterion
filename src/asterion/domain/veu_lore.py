"""Textos de A Ruptura do Véu (telas corrigidas pelo autor em 2026-12-23).

Só narração: nenhuma regra sai daqui. Chaves de Núcleo são as de ``world_event_veu.NUCLEI``.
"""

from __future__ import annotations

# Fora do horário: explica o evento.
RUPTURE_TEXTS = (
    "Em horas marcadas, o Véu que separa Asterion do que existe por trás dele se rasga. A fenda "
    "fica aberta por uma hora, e todos os que atravessam lutam juntos, no mesmo combate. Em cada "
    "uma das duas primeiras Fases, dois Núcleos precisam cair, um depois do outro. Na terceira, "
    "espera quem abriu a fenda.",
    "Quem cai pode voltar à luta depois de um minuto, e quem ajuda em pelo menos duas Fases "
    "leva a sua parte da recompensa.",
    "Se a hora acabar antes, a Ruptura se fecha sozinha, e o que atravessou fica por aqui.",
)

# Ruptura aberta, primeiro parágrafo: 1 = primeiro Núcleo do evento; depois, por Fase.
OPEN_FIRST = (
    "O ar se dobra sobre si mesmo, e a fenda se abre como um olho que nunca deveria acordar. Do "
    "outro lado, algo já percebeu vocês. O primeiro Núcleo pulsa logo à frente, e quem chegar "
    "agora luta ao lado de todos os outros."
)
OPEN_BY_PHASE = {
    1: (
        "Um Núcleo já caiu, mas a fenda continua aberta, e o ar em volta dela ainda treme. Outro "
        "pulsa no lugar do primeiro. Quem chegar agora luta ao lado de todos os outros."
    ),
    2: (
        "A fenda ficou mais funda, e o que sai dela já não lembra nada que tenha nascido em "
        "Asterion. A segunda Fase começou, e quem chegar agora luta ao lado de todos os outros."
    ),
    3: (
        "Não há mais Núcleos entre vocês e o fundo da fenda. O silêncio que vem de lá tem peso, e "
        "quem chegar agora luta ao lado de todos os outros."
    ),
}

# Ruptura aberta, segundo parágrafo: o Núcleo que espera quem entrar.
NUCLEUS_TEXTS = {
    "A": (
        "O rasgo não é maior que uma porta, mas ninguém consegue olhar para ele por muito tempo. "
        "As bordas se mexem como lábios molhados, e o chão em volta está coberto de um pó branco "
        "que já foi osso. De dentro vem um som de passos, muitos, fora de ritmo. Três formas "
        "disputam a passagem, e nenhuma delas aprendeu ainda como um corpo deve andar."
    ),
    "B": (
        "Em volta da fenda, a terra ganhou pele. Ela sobe pelas pedras, engole raízes e se arrasta "
        "um palmo a cada respiração, quente ao toque e coberta de veias finas. Onde a margem "
        "encosta, as coisas esquecem a própria forma. Três criaturas nasceram dela, e caminham na "
        "frente para abrir espaço para o resto."
    ),
    "C": (
        "A fenda se escancarou, e agora parece uma boca que não sabe se fechar. Um zumbido oco "
        "sobe da garganta escura, junto com um hálito de poeira e coisa guardada. Dentro dela, "
        "algo vazio chama com muitas vozes. Ao lado, algo faminto responde, batendo um queixo "
        "contra o outro."
    ),
    "D": (
        "Uma coluna se ergueu do fundo da fenda, vértebra sobre vértebra, mais alta que qualquer "
        "torre que Asterion ainda tenha de pé. Fios de osso descem dela como teias e se esticam "
        "sempre que alguém se aproxima. No alto, mãos demais trabalham sem parar, costurando um "
        "corpo que ainda não tem dono."
    ),
    "E": (
        "A luz não entra aqui. O chão cede como carne sob as botas, e as paredes se contraem "
        "devagar, como se tudo em volta respirasse. No meio do escuro há um traje de pé, bem "
        "fechado, sem ninguém dentro. Atrás dele, a própria parede abre os dentes."
    ),
    "F": (
        "Primeiro parece um monte de escombros. Depois ele se mexe, e dá para ver os braços. Tudo "
        "o que a fenda engoliu está ali, apertado em uma massa só, arrastando-se para o centro da "
        "Ruptura. As pedras no caminho amolecem quando ela passa, e uma delas já tem boca."
    ),
    "G": (
        "Alguém caminha para a borda da fenda com passos cuidadosos, como quem carrega algo que "
        "não pode cair. O corpo é grande demais para a pele, e o que ele traz não está nas mãos: "
        "está dentro, e se mexe. Se chegar à borda, vai entregar."
    ),
    "H": (
        "Aqui falta alguma coisa, e o olhar escorrega toda vez que tenta encontrar o quê. Há a "
        "sombra de um corpo sem o corpo, e ao lado uma figura de pé, sem olhos, que ainda assim "
        "vê tudo. Quanto mais tempo passa, mais firmes as duas ficam."
    ),
    "I": (
        "No fundo da fenda há um trono que ninguém construiu. As pedras em volta se curvam na "
        "direção dele, e as chamas dos archotes se inclinam como súditos. Quem se senta ali nunca "
        "teve nome, nem reino, nem dia de nascer. Mesmo assim, todos sentem que já se ajoelharam "
        "diante dele antes."
    ),
}

# Narração da luta: diz em que Fase o grupo está.
FIGHT_TEXTS = {
    "A": (
        "A pele do mundo se abre em um rasgo úmido, e três formas atravessam de uma vez, ainda "
        "aprendendo a ficar de pé. É a primeira Fase da Ruptura, e a fenda só começou a respirar."
    ),
    "B": (
        "A margem viva avança pelo chão, e três criaturas se soltam dela como feridas que "
        "aprenderam a andar. É a primeira Fase da Ruptura, e a fenda só começou a respirar."
    ),
    "C": (
        "A boca da fenda se escancara, e o zumbido que sai dela entra pelos dentes de vocês. É a "
        "primeira Fase da Ruptura, e o que está lá no fundo ainda dorme."
    ),
    "D": (
        "Os fios de osso se esticam, e a coluna inteira se inclina sobre o grupo. É a segunda "
        "Fase da Ruptura, e a fenda já sabe que vocês estão aqui."
    ),
    "E": (
        "As paredes se contraem, e o traje vazio dá o primeiro passo na direção de vocês. É a "
        "segunda Fase da Ruptura, e não há mais lado de fora."
    ),
    "F": (
        "A massa se arrasta com todos os braços ao mesmo tempo, e o chão amolece à frente dela. É "
        "a segunda Fase da Ruptura, e o centro da fenda está perto demais."
    ),
    "G": (
        "O Portador aperta o passo, e o que ele carrega bate por dentro, pedindo para sair. É a "
        "última Fase da Ruptura, e a borda está logo ali."
    ),
    "H": (
        "A ausência ganha contorno, e a testemunha sem olhos vira o rosto para vocês. É a última "
        "Fase da Ruptura, e nada aqui quer ser lembrado."
    ),
    "I": (
        "No centro da fenda há um trono que ninguém construiu, e sobre ele, alguém que o mundo se "
        "recusa a lembrar. É a última Fase da Ruptura, e ele acaba de se levantar."
    ),
}

# Núcleo vencido: primeiro turno da luta seguinte. Chave: (Fase nova, mudou de Fase?).
ADVANCE_TEXTS = {
    (1, False): (
        "O último corpo cai, e a fenda estremece como se tivesse sentido o golpe. Vocês não têm "
        "tempo de baixar as armas. Outra parte dela se abre ali perto, e o grupo avança junto. A "
        "primeira Fase ainda não terminou."
    ),
    (2, True): (
        "A ferida se fecha com um som de osso partido, e por um instante ninguém respira. Mas a "
        "fenda não acabou: ela só ficou mais funda. Vocês avançam juntos, e a segunda Fase já tem "
        "forma."
    ),
    (2, False): (
        "O que restava dele desaba, e o eco demora demais para voltar. A fenda recua, dobra-se e "
        "mostra outra face. Vocês avançam juntos, ombro a ombro, porque a segunda Fase ainda tem "
        "dentes."
    ),
    (3, True): (
        "O último Núcleo se apaga, e com ele se apagam todos os sons. A fenda para de lutar e "
        "abre caminho, como uma corte que se afasta. Vocês avançam juntos até o fundo. A última "
        "Fase já estava à espera."
    ),
}

TARGET_TEXT = (
    "As frestas do Véu se agitam, e cada forma do Núcleo busca uma brecha. Escolha qual delas "
    "vai receber o golpe."
)
ALLY_TEXT = (
    "A fenda não dá trégua, mas um gesto seu ainda pode manter alguém de pé. Quem vai receber o "
    "seu apoio?"
)

# Fim da luta para o jogador.
DEFEAT_TEXT = (
    "O golpe tira o chão de você, e o outro lado do Véu chega perto demais. Mãos amigas puxam o "
    "seu corpo para longe da fenda, enquanto os outros seguram a linha. Quando o ar voltar ao "
    "peito e as pernas firmarem, você se levanta outra vez, com a vida cheia, para lutar."
)
IDLE_TEXT = (
    "O Véu não espera quem hesita. Foram 3 turnos sem agir, e o grupo fechou a linha sem você. A "
    "fenda continua aberta, e ainda há lugar ao lado dos outros quando você decidir voltar."
)
VICTORY_TEXT = (
    "O trono se desfaz primeiro. Depois, a coroa. Por fim, a lembrança de que havia alguém ali. A "
    "fenda se fecha como uma ferida antiga, e o ar volta a ter peso de ar. O Véu permanece. Por "
    "enquanto."
)
NO_REWARD_TEXT = (
    "A fenda se fechou, mas foram outras mãos que a costuraram. O que ela deixou para trás fica "
    "com quem lutou em pelo menos duas Fases e feriu, protegeu ou curou o bastante. Da próxima "
    "vez, entre cedo e fique até o fim."
)
COLLAPSE_TEXT = (
    "A hora se esgota, e ninguém fecha a ferida. Ela apenas some da vista, como um olho que finge "
    "dormir. O que atravessou já caminha por Asterion, e do outro lado alguém aprendeu os nomes "
    "de vocês."
)

# Avisos no grupo da comunidade.
OPEN_NOTICE = (
    "Primeiro foram as sombras, apontando todas para o mesmo lado. Depois o som sumiu, como se o "
    "mundo prendesse a respiração. Então o Véu cedeu, e a fenda se abriu.",
    "Ela fica aberta por uma hora, mas só nos primeiros 15 minutos ainda se pode atravessar. Quem "
    "entrar luta ao lado de todos. Quem ficar vai ouvir de longe.",
)
PHASE_TWO_NOTICE = (
    "Dois Núcleos caíram, e por um momento pareceu que bastava. Então o chão cedeu mais um palmo, "
    "e a fenda mostrou que tinha fundo. O que sobe de lá agora é maior, mais lento e muito mais "
    "paciente.",
    "Os que atravessaram continuam lá dentro, lado a lado, descendo. Daqui de fora só se ouve o "
    "aço, e de vez em quando um nome gritado no escuro.",
)
BOSS_NOTICE = (
    "Quatro Núcleos caíram, e a fenda respondeu com silêncio. As sombras pararam de se mexer. As "
    "chamas se inclinaram, todas de uma vez, na mesma direção. E lá no fundo, sobre um trono que "
    "ninguém construiu, alguém abriu os olhos.",
    "Não há registro do seu reinado, porque ele nunca existiu. Não há quem lembre do seu rosto, "
    "porque lembrar dele dói. Ainda assim ele se levanta, com a coroa torta e a paciência de quem "
    "esperou do outro lado desde antes do primeiro nome. Agora não resta mais nada entre os que "
    "lutam e o fim.",
)
# ``{crossed}``: quantos atravessaram, já com o verbo.
VICTORY_NOTICE = (
    "Quem estava longe sentiu primeiro no peito, como um peso que alguém tira sem avisar. Depois "
    "as sombras voltaram para os seus lugares, e os cães pararam de latir para o nada. A fenda se "
    "fechou.",
    "{crossed} quando o mais sensato era correr, e foi diante deles que a coroa caiu, que o trono "
    "vazio se desfez, e que um rei sem nome voltou a não existir. Restou uma cicatriz fina no ar, "
    "que só se vê de lado. O Véu permanece. Por enquanto.",
)
COLLAPSE_NOTICE = (
    "A hora passou, e a ferida não se fechou. Não houve estrondo nem clarão: a fenda apenas sumiu "
    "da vista, como quem dá um passo para trás e continua no quarto. {crossed}",
    "O que saiu de lá já se espalhou pelas estradas, e aprende depressa a andar como gente. Em "
    "algum lugar que ninguém consegue alcançar, o rasgo continua aberto. E do outro lado, alguém "
    "ainda conta as horas até a próxima vez.",
)


def victory_notice(fighters: int) -> tuple[str, ...]:
    crossed = (
        "Uma só pessoa atravessou" if fighters == 1 else f"Foram {fighters} os que atravessaram"
    )
    first, second = VICTORY_NOTICE
    if fighters == 1:
        second = second.replace("diante deles", "diante dela")
    return first, second.format(crossed=crossed)


def collapse_notice(fighters: int) -> tuple[str, ...]:
    if fighters <= 0:
        crossed = "Ninguém atravessou para enfrentá-la."
    elif fighters == 1:
        crossed = "Quem tentou voltou só, e com menos do que levou."
    else:
        crossed = f"Os {fighters} que tentaram voltaram com menos do que levaram."
    first, second = COLLAPSE_NOTICE
    return first.format(crossed=crossed), second
