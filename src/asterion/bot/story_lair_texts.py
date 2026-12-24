"""Textos da luta no covil (abertura, derrota, saída). Mesmo formato dos das Masmorras."""

from asterion.domain.story_lair import CAMARA_LAIR_ID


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
    }
}
LAIR_CLOSED = (
    "O corredor continua frio, mas não há mais passos no fundo dele. O sulco ficou no chão da "
    "sala redonda, e ninguém anda nele."
)
