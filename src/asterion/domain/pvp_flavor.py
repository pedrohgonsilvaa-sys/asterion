"""Micro-combat Flavor Text for PvP results (GDD §49.17; Crônica I proposal §10).

40–120 characters, no spoiler layer. The line is chosen from a stable seed, so the
same result screen always shows the same line.
"""

from __future__ import annotations

import hashlib

PVP_FLAVOR: dict[str, dict[str, tuple[str, ...]]] = {
    "arena": {
        "win": (
            "A Vigília registra seu nome. Amanhã, alguém virá buscá-lo.",
            "Você continua de pé. Ninguém aplaude; a Vigília apenas anota.",
            "O Renome sobe como brasa soprada: quente agora, frágil depois.",
        ),
        "loss": (
            "Caído, você ouve a Vigília anotar. Derrota também é registro.",
            "A Arena guarda mais nomes vencidos que vitoriosos.",
            "Levante-se. A janela ainda está aberta, e o erro já tem nome.",
        ),
        "draw": (
            "Caíram juntos. A Vigília registra dois nomes na mesma linha.",
            "Nenhum dos dois ficou de pé. Nenhum dos dois perdeu sozinho.",
            "A pedra não decide o que os golpes não decidiram.",
        ),
    },
    "duel": {
        "win": (
            "O desafio foi aceito e respondido. A última palavra é sua.",
            "O outro sabe agora o que você sabe.",
            "Lâmina baixa, fôlego curto: a vitória pesa menos que o golpe.",
        ),
        "loss": (
            "Você aceitou o duelo e perdeu. Aceitar já foi coragem.",
            "Perder um duelo é aprender o preço exato de um erro.",
            "A mão estendida, ou não. A derrota é sua de qualquer jeito.",
        ),
        "draw": (
            "Dois corpos no chão, nenhum vencedor. O desafio continua aberto.",
            "Caíram ao mesmo tempo. Fica a pergunta para outro dia.",
            "Ninguém venceu. Os dois vão lembrar.",
        ),
    },
    "guild_battle": {
        "win": (
            "O último choque de lâminas se perde na noite, e o estandarte ainda erguido é o "
            "de vocês.",
            "A poeira baixa. Alguém começa a gritar o nome da Guilda, e logo todos gritam juntos.",
            "Ninguém venceu sozinho: cada escudo e cada golpe abriram caminho para o próximo.",
        ),
        "loss": (
            "O estandarte toca o chão, mas mãos cansadas o levantam. Vocês recuam juntos, com a "
            "promessa de voltar.",
            "Do outro lado, os rivais comemoram. Contem os feridos, não os culpados: haverá "
            "outra noite.",
            "A linha se partiu onde ninguém esperava. Fica a dor, e fica a lição para a próxima "
            "batalha.",
        ),
        "draw": (
            "Dois estandartes seguem de pé no mesmo campo. A noite termina sem dizer quem era "
            "mais forte.",
            "Golpe por golpe, queda por queda, tudo terminou igual. Ninguém dá as costas ao "
            "outro.",
            "Não restou quem erguesse a vitória. As duas Guildas partem sabendo quanto a outra "
            "vale.",
        ),
    },
}


def pvp_flavor(mode: str, outcome: str, seed: str) -> str:
    lines = PVP_FLAVOR[mode][outcome]
    index = int.from_bytes(hashlib.sha256(seed.encode()).digest()[:4], "big") % len(lines)
    return lines[index]
