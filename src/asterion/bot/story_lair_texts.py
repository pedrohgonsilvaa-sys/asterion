"""Textos da luta no covil (abertura, derrota, saída). Mesmo formato dos das Masmorras."""

from asterion.domain.story_lair import (
    ARCONTE_LAIR_ID,
    BERCO_LAIR_ID,
    CAMARA_LAIR_ID,
    COLOSSO_LAIR_ID,
    MATRIZ_LAIR_ID,
    REGENCIA_LAIR_ID,
)


def _i(*paragraphs: str) -> str:
    return "\n\n".join(f"<i>{text}</i>" for text in paragraphs)


_ENTRY = _i("Um sulco dá a volta na sala, e o Vigia Partido já está fora dele.")
_WON = _i(
    "O último golpe entra pela rachadura e não encontra nada do outro lado. O Vigia Partido "
    "ergue o braço outra vez, e o braço fica no alto, como se tivesse esquecido o resto do "
    "movimento. O pó escorre das duas metades. Pela primeira vez desde que alguém abriu aquela "
    "porta, nada anda na sala."
)
_LOST_END = (
    "Quando a vista volta, a soleira está debaixo da sua mão, e você não se lembra de ter se "
    "arrastado até ali. Lá dentro, a ronda recomeçou do ponto em que tinha parado."
)
_LEAVE_ASK = (
    "A soleira ainda está às suas costas. Se você sair agora, ele volta para o sulco, e a luta "
    "vai recomeçar do início quando você voltar."
)
_LATE = _i(
    "Você demorou demais entre um passo e outro. O Vigia perdeu o interesse, virou as costas e "
    "voltou para o sulco. A luta terá de recomeçar do início."
)

# Berço da Matriarca (Ato 2), do documento aprovado em 25/12/2026.
_A2_ENTRY = _i("A câmara inteira respira, e a Matriarca já está de pé.")
_A2_WON = _i(
    "O último golpe abre a casca do peito, e o que escorre é seiva morna. A Matriarca não "
    "revida. Gira devagar em torno de si mesma, como quem procura a posição, e deita a cabeça "
    "sobre as folhas. Pelas paredes, uma raiz depois da outra deixa de se mexer."
)
_A2_WAKE = (
    "Você acorda nos primeiros degraus, com casca presa na roupa. Lá embaixo, o dorso voltou "
    "a subir e descer em volta do mesmo lugar."
)
_A2_LATE = _i(
    "Você demorou demais. Ela perdeu o interesse, deu a volta sobre si mesma e deitou. A luta "
    "terá de recomeçar do início."
)

# Câmara do Arconte (Ato 3), do documento aprovado em 25/12/2026.
_A3_ENTRY = _i(
    "As linhas do piso estalam, e o Arconte já se volta para medir."
)
_A3_WON = _i(
    "O último golpe parte a chapa do rosto entre os dois riscos. O Arconte tenta medir a "
    "própria queda, pousa a régua no chão, ajusta um dedo para a esquerda e não termina o "
    "ajuste."
)
_A3_WAKE = (
    "Você acorda na soleira, com um risco de giz do ombro ao tornozelo. No fundo do salão, "
    "o Arconte apaga uma linha e a refaz."
)
_A3_LATE = _i(
    "Você demorou demais. Ele terminou a conta sem contar com você, apagou tudo e começou "
    "outra. A luta terá de recomeçar do início."
)

# Câmara da Matriz (Ato 4), do documento de 26/12/2026.
_A4_ENTRY = _i(
    "A grade treme sob as botas, e a Matriz já se volta para atender."
)
_A4_WON = _i(
    "O último golpe rompe a membrana do centro. Os braços tentam estancar o "
    "próprio vazamento, apertam, medem, apertam de novo, e a batida falha antes "
    "que terminem."
)
_A4_LATE = _i(
    "Você demorou demais. A batida se fechou sem você, os anéis giraram e tudo "
    "voltou ao começo. A luta terá de recomeçar do início."
)

# Coração do Colosso (Ato 5), do documento de 26/12/2026.
_A5_ENTRY = _i(
    "O pó cai sem parar das juntas, e o Colosso já se virou para o seu lado sem soltar a "
    "montanha."
)
_A5_WON = _i(
    "O último golpe parte o esporão do ombro. O braço que sustentava dobra, o teto estala de "
    "ponta a ponta, e ao longo das paredes as travas dos contrapesos começam a abrir."
)
_A5_LATE = _i(
    "Você demorou demais. O Colosso torna a encaixar o ombro no lugar, os cabos esticam e "
    "tudo volta ao começo. A luta terá de recomeçar do início."
)

# Câmara da Regência (Ato 6), do documento de 26/12/2026.
_A6_ENTRY = _i(
    "As folhas do manto se agitam sem vento, e o Regente já está de pé em dois lugares."
)
_A6_WON = _i(
    "O último golpe atravessa o manto e encontra papel, metal, pedra. Os dois vultos "
    "tentam dar o mesmo passo e se encontram no meio dele. O que resta é um só, e ele "
    "dobra os joelhos."
)
_A6_LATE = _i(
    "Você demorou demais. O Regente fecha o manto, volta uma folha atrás e começa a mesma "
    "página. A luta terá de recomeçar do início."
)

LAIR_TEXTS = {
    CAMARA_LAIR_ID: {
        "openings": {
            1: {
                "solo": (
                    _i(
                        "O Vigia Partido vem na sua direção uma metade de cada vez. A primeira "
                        "pisa, a segunda arrasta, e o chão treme nas duas."
                    ),
                ),
                "group": (
                    _i(
                        "O Vigia Partido olha um por um, como quem confere uma lista. Depois vem, "
                        "uma metade de cada vez, na direção de quem está mais perto."
                    ),
                ),
            }
        },
        "entry": {"solo": _ENTRY, "group": _ENTRY},
        "brazier": {"solo": "", "group": ""},
        "completed": {"solo": _WON, "group": _WON},
        "defeat_final": {
            "solo": _i(
                "O golpe chega duas vezes, uma de cada metade. Você sente a pedra do piso contra "
                "o rosto e, por cima dela, os passos se afastando. Para o Vigia, foi só mais "
                "alguém que passou da linha.",
                _LOST_END,
            ),
            "group": _i(
                "O último de vocês cai perto do centro da sala, e o Vigia para sobre ele por um "
                "instante. Não termina o golpe. Vira as costas e volta para o sulco, porque a "
                "linha está livre outra vez.",
                _LOST_END,
            ),
        },
        "expired": {"solo": _LATE, "group": _LATE},
        "abandon": {
            "solo": _i(_LEAVE_ASK),
            "group": _i(
                "A soleira ainda está às suas costas. Se você sair agora, os outros continuam "
                "sem você, e o que acontecer lá dentro já não será seu."
            ),
        },
        "left": {
            "solo": _i(
                "Você recua sem dar as costas até sentir a soleira no calcanhar. O Vigia para na "
                "linha, espera um pouco e volta para o sulco. O passo dele não mudou em nada."
            ),
            "group": _i(
                "Você recua sem dar as costas até sentir a soleira no calcanhar. Lá dentro, a "
                "luta continua, e cada golpe chega até você pela pedra do corredor."
            ),
        },
    },
    BERCO_LAIR_ID: {
        "openings": {
            1: {
                "solo": (
                    _i(
                        "A Matriarca se ergue por partes: primeiro a cabeça, depois o peito, "
                        "por último as raízes que a seguravam ao teto. A pata fica onde estava, "
                        "fechando a brecha para as folhas."
                    ),
                ),
                "group": (
                    _i(
                        "O olho passa por vocês, um depois do outro, e se detém em quem está "
                        "mais perto das folhas. Ela se ergue por partes, sem tirar a pata da "
                        "brecha."
                    ),
                ),
            }
        },
        "entry": {"solo": _A2_ENTRY, "group": _A2_ENTRY},
        "brazier": {"solo": "", "group": ""},
        "completed": {"solo": _A2_WON, "group": _A2_WON},
        "defeat_final": {
            "solo": _i(
                "A raiz passa pela sua cintura e levanta você do chão sem pressa. De cima, dá "
                "para ver as folhas, muito pequenas. Depois a pedra vem de encontro às suas "
                "costas, e a luz se apaga.",
                _A2_WAKE,
            ),
            "group": _i(
                "O último de vocês cai entre ela e as folhas. A Matriarca empurra o corpo para "
                "longe com o focinho, do jeito que se tira um galho da cama, e torna a se "
                "deitar.",
                _A2_WAKE,
            ),
        },
        "expired": {"solo": _A2_LATE, "group": _A2_LATE},
        "abandon": {
            "solo": _i(
                "A escada está às suas costas. Se você subir agora, ela volta a dormir, e a "
                "luta vai recomeçar do início quando você voltar."
            ),
            "group": _i(
                "A escada está às suas costas. Se você subir agora, os outros continuam sem "
                "você, e o que acontecer aqui embaixo já não será seu."
            ),
        },
        "left": {
            "solo": _i(
                "Você sobe de frente para a câmara, degrau por degrau. Ela acompanha até a sua "
                "bota sair do último palmo de musgo. Então recolhe a cabeça."
            ),
            "group": _i(
                "Você sobe de frente para a câmara, degrau por degrau. Lá embaixo a luta "
                "continua, e cada pancada faz cair terra do teto da escada."
            ),
        },
    },
    ARCONTE_LAIR_ID: {
        "openings": {
            1: {
                "solo": (
                    _i(
                        "O Arconte encosta a ponta da régua na sua bota e traça dali uma "
                        "linha até a própria base. Não gosta do ângulo. Recolhe o manto, "
                        "ergue o braço e começa a corrigir."
                    ),
                ),
                "group": (
                    _i(
                        "A régua passa por vocês, um depois do outro, procurando quem está "
                        "mais fora do lugar. O Arconte risca um traço no chão para cada "
                        "par de botas. Nenhum traço combina com os outros."
                    ),
                ),
            }
        },
        "entry": {"solo": _A3_ENTRY, "group": _A3_ENTRY},
        "brazier": {"solo": "", "group": ""},
        "completed": {"solo": _A3_WON, "group": _A3_WON},
        "defeat_final": {
            "solo": _i(
                "A régua desce e põe você em cima da linha, deitando o seu corpo no "
                "comprimento certo. A pedra fria é a última coisa medida.",
                _A3_WAKE,
            ),
            "group": _i(
                "O último de vocês cai atravessado sobre os três riscos. O Arconte alinha "
                "os corpos pelos pés, um ao lado do outro, confere e se afasta.",
                _A3_WAKE,
            ),
        },
        "expired": {"solo": _A3_LATE, "group": _A3_LATE},
        "abandon": {
            "solo": _i(
                "A porta está às suas costas. Se você sair agora, ele apaga o que mediu, e "
                "a luta vai recomeçar do início quando você voltar."
            ),
            "group": _i(
                "A porta está às suas costas. Se você sair agora, os outros continuam sem "
                "você, e o que acontecer neste salão já não será seu."
            ),
        },
        "left": {
            "solo": _i(
                "Você recua sem virar o corpo, pisando onde já pisou. A régua acompanha a "
                "sua bota até a soleira. Ali o Arconte perde o interesse e apaga o traço."
            ),
            "group": _i(
                "Você recua até a soleira. Lá dentro a luta continua, e a cada golpe da "
                "régua o chão vibra sob os seus pés."
            ),
        },
    },
    MATRIZ_LAIR_ID: {
        "openings": {
            1: {
                "solo": (
                    _i(
                        "Os braços da Matriz se abrem em volta da cama. Um deles traz o ferro "
                        "aquecido. Ela achou um paciente de pé e vai deitá-lo."
                    ),
                ),
                "group": (
                    _i(
                        "Os braços contam vocês, um por um, e há uma cama só. A batida acelera. "
                        "Nos três tanques, a água começa a subir."
                    ),
                ),
            }
        },
        "entry": {"solo": _A4_ENTRY, "group": _A4_ENTRY},
        "brazier": {"solo": "", "group": ""},
        "completed": {"solo": _A4_WON, "group": _A4_WON},
        "defeat_final": {
            "solo": _i(
                "As pinças fecham nos seus ombros e deitam você na cama. O lençol sobe até o "
                "queixo, e a batida passa a contar o seu pulso.",
                "Você acorda na porta redonda, sem força nas mãos, com uma marca de agulha no "
                "braço. Lá dentro, a cama está arrumada outra vez."
            ),
            "group": _i(
                "O último de vocês cai, e os braços recolhem os corpos para junto do centro, "
                "alinhados, cada um com o seu ferro.",
                "Vocês acordam na porta redonda, sem força nas mãos, com marcas de agulha nos "
                "braços. Lá dentro, a cama está arrumada outra vez."
            ),
        },
        "expired": {"solo": _A4_LATE, "group": _A4_LATE},
        "abandon": {
            "solo": _i(
                "A porta redonda está às suas costas. Se você sair agora, ela recupera o que "
                "perdeu, e a luta vai recomeçar do início quando você voltar."
            ),
            "group": _i(
                "A porta redonda está às suas costas. Se você sair agora, os outros continuam "
                "sem você, e o que acontecer nesta câmara já não será seu."
            ),
        },
        "left": {
            "solo": _i(
                "Você recua pela grade. Um braço segue o seu pulso até a porta e para no "
                "limite dos trilhos, com o ferro ainda na mão."
            ),
            "group": _i(
                "Você recua até a porta. Lá dentro a luta continua, e cada batida da Matriz "
                "chega às solas dos seus pés."
            ),
        },
    },
    COLOSSO_LAIR_ID: {
        "openings": {
            1: {
                "solo": (
                    _i(
                        "O Colosso tira um braço do teto, e a mão livre desce aberta sobre o "
                        "lugar onde você está. Ele não vai deixar ninguém chegar perto do que"
                        " segura."
                    ),
                ),
                "group": (
                    _i(
                        "A cabeça enorme passa de um em um. Vocês são mais gente do que ele "
                        "esperava, e o braço livre já vem varrendo o piso para juntar todos."
                    ),
                ),
            }
        },
        "entry": {"solo": _A5_ENTRY, "group": _A5_ENTRY},
        "brazier": {"solo": "", "group": ""},
        "completed": {"solo": _A5_WON, "group": _A5_WON},
        "defeat_final": {
            "solo": _i(
                "A mão de basalto fecha em volta de você, levanta sem pressa e leva até a "
                "boca do poço, longe dos cabos.",
                "Você acorda na descida, com o corpo moído e pó na boca. Lá embaixo, ele "
                "voltou a pôr os dois braços no teto."
            ),
            "group": _i(
                "O último de vocês cai, e o braço recolhe os corpos um a um e os arrasta para"
                " fora dos caminhos de carga.",
                "Vocês acordam na descida, com o corpo moído e pó na boca. Lá embaixo, ele "
                "voltou a pôr os dois braços no teto."
            ),
        },
        "expired": {"solo": _A5_LATE, "group": _A5_LATE},
        "abandon": {
            "solo": _i(
                "A descida está às suas costas. Se você sair agora, ele recupera o que "
                "perdeu, e a luta vai recomeçar do início quando você voltar."
            ),
            "group": _i(
                "A descida está às suas costas. Se você sair agora, os outros continuam sem "
                "você, e o que acontecer neste poço já não será seu."
            ),
        },
        "left": {
            "solo": _i(
                "Você recua até a descida. O Colosso acompanha com a cabeça até você passar "
                "do último risco, e então devolve o braço ao teto."
            ),
            "group": _i(
                "Você recua até a descida. Lá dentro a luta continua, e cada golpe faz chover"
                " pedra no seu caminho."
            ),
        },
    },
    REGENCIA_LAIR_ID: {
        "openings": {
            1: {
                "solo": (
                    _i(
                        "O Regente abre o manto nos dois lugares ao mesmo tempo. Uma das "
                        "mãos aponta para você, a outra aponta para onde você vai estar, e "
                        "as duas vozes leem a mesma linha com um passo de atraso."
                    ),
                ),
                "group": (
                    _i(
                        "As duas cabeças contam vocês, uma pela esquerda, outra pela "
                        "direita, e chegam a números diferentes. O Regente abre o manto e "
                        "começa a corrigir a conta."
                    ),
                ),
            }
        },
        "entry": {"solo": _A6_ENTRY, "group": _A6_ENTRY},
        "brazier": {"solo": "", "group": ""},
        "completed": {"solo": _A6_WON, "group": _A6_WON},
        "defeat_final": {
            "solo": _i(
                "A mão desce sobre a sua cabeça, sem raiva, e uma voz diz que o seu turno "
                "não terminou. As pernas obedecem antes de você. Depois cedem.",
                "Você acorda nos degraus, com tinta fresca nos dedos. Lá embaixo, o "
                "Regente voltou aos dois lugares gastos no piso."
            ),
            "group": _i(
                "O último de vocês cai, e as duas vozes leem os nomes de todos, um por um, "
                "na ordem em que caíram.",
                "Vocês acordam nos degraus, com tinta fresca nos dedos. Lá embaixo, o "
                "Regente voltou aos dois lugares gastos no piso."
            ),
        },
        "expired": {"solo": _A6_LATE, "group": _A6_LATE},
        "abandon": {
            "solo": _i(
                "A escada está às suas costas. Se você sair agora, ele recupera o que "
                "perdeu, e a luta vai recomeçar do início quando você voltar."
            ),
            "group": _i(
                "A escada está às suas costas. Se você sair agora, os outros continuam sem "
                "você, e o que acontecer nesta Câmara já não será seu."
            ),
        },
        "left": {
            "solo": _i(
                "Você recua até o último degrau. Um dos vultos acompanha com a cabeça. O "
                "outro continua olhando para onde você estava."
            ),
            "group": _i(
                "Você recua até o último degrau. Lá dentro a luta continua, e cada golpe "
                "chega aos seus ouvidos duas vezes."
            ),
        },
    },
}
LAIR_CLOSED = {
    CAMARA_LAIR_ID: (
        "O corredor continua frio, mas não há mais passos no fundo dele. O sulco ficou no chão "
        "da sala redonda, e ninguém anda nele."
    ),
    BERCO_LAIR_ID: (
        "A câmara continua morna. O zumbido sobe pela pedra, e o monte coberto de folhas não "
        "se mexe."
    ),
    ARCONTE_LAIR_ID: (
        "O salão está quieto. As linhas continuam no chão, quase se encontrando, e ninguém "
        "as apaga."
    ),
    MATRIZ_LAIR_ID: (
        "A câmara está quieta. A água escorre devagar pelos anéis parados, e a cama "
        "continua arrumada, sem ninguém."
    ),
    COLOSSO_LAIR_ID: (
        "O poço está quieto. Os contrapesos pendem nos trilhos, esticando os cabos, e o "
        "gigante continua dobrado de lado, sem nada nas costas."
    ),
    REGENCIA_LAIR_ID: (
        "A Câmara está quieta. No meio do piso ficou um manto de papel dobrado sobre si "
        "mesmo, e nos arcos a névoa entra e sai devagar."
    ),
}
