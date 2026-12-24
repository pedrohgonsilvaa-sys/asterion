"""Refúgio e NPCs das Regiões 2 a 6: textos, retratos e a voz de cada NPC.

As Terras do Ocaso são o molde e continuam em ``refuge_ui``. Nomes, funções e traços vêm das
Fontes Regionais e da Bíblia Canônica v4.0.7. Cada NPC ocupa uma função do molde (``NpcRole``).
As telas compartilhadas (loja, treino e Ofícios) são escritas para Sila, Darian e Thorin;
``localize`` troca o nome, o pronome e o retrato pelo NPC da Região em que o jogador está.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace

from asterion.bot.asset_catalog import location_key, npc_key
from asterion.bot.creation_ui import Screen
from asterion.domain.region_hubs import REGION_HUBS, NpcRole


@dataclass(frozen=True, slots=True)
class RegionNpc:
    role: NpcRole
    button: str
    title: str
    portrait: str
    lines: tuple[str, ...]
    feminine: bool = False

    @property
    def first_name(self) -> str:
        return self.title.split(" ", 1)[1].split(",", 1)[0]


@dataclass(frozen=True, slots=True)
class Artisan:
    """Quem cuida dos Ofícios. Sem ``portrait``, é a oficina do refúgio, sem NPC próprio."""

    button: str
    name: str
    title: str
    portrait: str | None
    feminine: bool = False


@dataclass(frozen=True, slots=True)
class RegionRefuge:
    adventure_text: str
    refuge_text: str
    npcs: tuple[RegionNpc, ...]
    artisan: Artisan

    def npc(self, role: NpcRole) -> RegionNpc | None:
        found = next((row for row in self.npcs if row.role is role), None)
        if found is None and role is NpcRole.MENTOR:
            # Sem Mentor próprio, a referência de Caminhos da Região acumula a função.
            return self.npc(NpcRole.TRAINER)
        return found


R = NpcRole
REFUGES: dict[str, RegionRefuge] = {
    "vde": RegionRefuge(
        "Além das passarelas da Vigília, o vale se fecha. Raízes descem pelos paredões, "
        "atravessam a estrada e seguram no alto o que restou de outras construções. A água "
        "escura corre onde ninguém vê, e cada corda esticada pode ser caminho ou aviso. Quem "
        "entra nos Vales aprende depressa a olhar também para cima.",
        "Plataformas de madeira tratada se apoiam na pedra, acima da lama, ligadas por "
        "passarelas e cordas que alguém confere todos os dias. A chuva escorre pelas coberturas "
        "inclinadas e some nos drenos, longe do braseiro.\n\n"
        "A Vigília do Vale fica onde o terreno ainda aceita ser vigiado. Aqui se anota quem "
        "saiu, por qual rota e com quanta corda. Quando alguém volta, o nome é riscado da lista, "
        "e o fogo ganha mais um lugar ocupado.",
        (
            RegionNpc(
                R.LEADER, "🛡️ Dara", "🛡️ Dara, a Guardiã das Rotas", "dara venn",
                (
                    "Dara puxa uma corda da passarela, escuta o estalo da madeira e só então "
                    "olha para você. As botas dela têm lama até o tornozelo.",
                    "— Se a corda canta, você volta. Não me importa quanta coragem trouxe.",
                    "Ela aponta para o vale, onde as raízes cortam a estrada.",
                    "— Atalho que sempre funcionou já me levou gente boa. Descanse, confira o "
                    "que carrega e saia por onde eu disser que dá para sair.",
                ),
                True,
            ),
            RegionNpc(
                R.REGISTRAR, "🖋️ Iven", "🖋️ Iven, o Registrador dos Vales", "iven raal",
                (
                    "Iven alinha três placas riscadas a carvão e compara as marcas, sem pressa. "
                    "Ao lado, um mural guarda pedidos presos com cera, protegidos da umidade.",
                    "— Duas pessoas viram a mesma raiz em lugares diferentes. Anotei as duas "
                    "versões. Uma testemunha assustada ainda pode estar certa.",
                    "Ele vira uma folha limpa na sua direção.",
                    "— Os pedidos do vale estão no mural. Traga o que viu, e não o que acha que "
                    "eu quero ouvir.",
                ),
            ),
            RegionNpc(
                R.TRAINER, "⚔️ Edras", "⚔️ Edras, o Conselheiro de Caminhos", "edras vhal",
                (
                    "Edras apoia o peso na perna boa e folheia um caderno pequeno, cheio de "
                    "anotações de treino. Lê uma linha, olha para a sua postura e fecha o caderno.",
                    "— Já me prometeram a forma perfeita de lutar umas vinte vezes. Enterrei "
                    "metade de quem prometeu.",
                    "Ele abre espaço diante dos suportes de treino.",
                    "— Trocar de arma é fácil. Difícil é trocar de hábito. Escolha o que quer "
                    "aprender e a gente descobre o que o seu corpo vai ter que esquecer.",
                ),
            ),
            RegionNpc(
                R.MERCHANT, "🧪 Saera", "🧪 Saera, a Herborista dos Vales", "saera nol",
                (
                    "Saera separa folhas úmidas em potes de cerâmica e descarta metade da "
                    "colheita sem hesitar. O cheiro de turfa e de erva cortada toma a bancada.",
                    "— A mesma planta cura aqui e envenena três passos adiante. Depende da pedra "
                    "em que cresceu. Por isso eu provo, anoto e só depois vendo.",
                    "Ela limpa as mãos e puxa uma caixa de frascos.",
                    "— Diga para onde vai. Eu digo o que vale a pena levar.",
                ),
                True,
            ),
        ),
        Artisan("⚒️ Mira", "Mira", "⚒️ <b>Mira, a Artesã da Vigília</b>", "mira sel", True),
    ),
    "nareth": RegionRefuge(
        "Fora do Posto, a planície parece simples. O capim alto se dobra ao vento, os marcos de "
        "pedra seguem em linhas retas demais, e o horizonte nunca chega. Há valas secas mais "
        "fundas do que parecem e distâncias que mudam entre a ida e a volta. Em Nareth, quem "
        "confia só nos olhos anda em círculos.",
        "Paredes baixas cercam o antigo posto viário e quebram o vento antes que ele chegue ao "
        "braseiro. Há água nas cisternas reparadas, feno nos estábulos e mapas abertos em todas "
        "as mesas, cheios de correções.\n\n"
        "No Posto de Nareth ninguém diz que um lugar fica perto. Diz quantos passos contou, em "
        "que dia, e quem contou junto. É assim que se dorme tranquilo numa terra em que o "
        "caminho nem sempre concorda com o mapa.",
        (
            RegionNpc(
                R.LEADER, "🧭 Nera", "🧭 Nera, a Coordenadora do Posto", "nera voss",
                (
                    "Nera estica uma corda de medição entre dois marcos, confere o nó e anota um "
                    "número. Risca o anterior sem cerimônia.",
                    "— Ontem este trecho tinha doze passos a menos. Então hoje ninguém usa o "
                    "mapa de ontem.",
                    "Ela prende o lenço contra o vento e indica o portão.",
                    "— Rota óbvia é a que ninguém conferiu. Se achar um marco fora do lugar, "
                    "volte e me conte antes de seguir por ele.",
                ),
                True,
            ),
            RegionNpc(
                R.REGISTRAR, "🖋️ Talen", "🖋️ Talen, o Cartógrafo Técnico", "talen orm",
                (
                    "Talen deixa o fio de prumo parar sozinho antes de marcar o papel. Na "
                    "parede, pedidos do Posto dividem espaço com levantamentos corrigidos.",
                    "— Este mapa está errado. Fui eu que fiz. Assinei a correção com o mesmo "
                    "nome.",
                    "Ele enrola a folha e a guarda no tubo certo.",
                    "— O que a planície precisa está no mural. Traga medida, e não impressão. Se "
                    "tiver só a impressão, diga que é uma.",
                ),
            ),
            RegionNpc(
                R.TRAINER, "⚔️ Varek", "⚔️ Varek, o Instrutor de Campo", "varek ios",
                (
                    "Varek ajusta uma correia, testa o peso no ombro e solta tudo no chão de "
                    "terra batida. Só então percebe você e faz um aceno curto.",
                    "— Campo aberto não perdoa. Não há parede para as suas costas nem canto para "
                    "se esconder.",
                    "Ele risca um círculo com a ponta da bota.",
                    "— Entre aí e me mostre como se move. Depois a gente fala de arma.",
                ),
            ),
            RegionNpc(
                R.MERCHANT, "🧪 Lira", "🧪 Lira, a Herborista de Nareth", "lira mav",
                (
                    "Lira espalha sementes sobre um pano claro e separa as boas com a unha. "
                    "Debaixo do chapéu, sorri antes de levantar o rosto.",
                    "— Isto aqui nasceu onde não chove há meses. Se a planta deu um jeito, a "
                    "gente também dá.",
                    "Ela ergue um frasco fosco e confere a medida duas vezes.",
                    "— Só não brinque com a dose. Remédio demais é outro nome para veneno. O que "
                    "vai levar?",
                ),
                True,
            ),
        ),
        Artisan("⚒️ Kessa", "Kessa", "⚒️ <b>Kessa, a Artesã do Posto</b>", "kessa dorn", True),
    ),
    "varzeas": RegionRefuge(
        "Depois do último cais, a água fica vermelha de ferrugem. Diques antigos ainda decidem "
        "para onde ela corre, tubos enterrados estalam sob a turfa, e os juncos se fecham atrás "
        "de quem passa. O que foi construído para curar continua funcionando lá fora, e já não "
        "sabe quando parar.",
        "Passarelas de madeira escura ligam o cais às oficinas, um palmo acima da cheia. Barcos "
        "rasos batem de leve nas estacas, e os tanques de água limpa ficam trancados perto do "
        "braseiro.\n\n"
        "O Porto da Salmoura vive da travessia e da manutenção. Aqui se lavam as botas antes de "
        "entrar, confere-se a corrente antes de dormir, e ninguém pergunta de quem é a culpa pela "
        "cor da água. Perguntam se você consegue ajudar a segurá-la.",
        (
            RegionNpc(
                R.LEADER, "🔑 Sera", "🔑 Sera, a Guardiã dos Diques", "sera morn",
                (
                    "Sera gira uma chave de comporta até o fim, escuta a água mudar de rumo e "
                    "solta o ar. O cansaço no rosto dela é antigo.",
                    "— Mais meio palmo e o cais de baixo teria ido embora. Boa noite para você "
                    "também.",
                    "Ela enxuga as mãos no casaco encerado.",
                    "— Água não escolhe culpado, então aqui ninguém escolhe. Descanse. Se ouvir "
                    "o sino três vezes, suba.",
                ),
                True,
            ),
            RegionNpc(
                R.REGISTRAR, "🖋️ Ilyan", "🖋️ Ilyan, o Pesquisador das Várzeas", "ilyan korr",
                (
                    "Ilyan copia uma placa corroída, letra por letra, e deixa em branco as que "
                    "não consegue ler. Atrás dele, os pedidos do Porto secam num varal.",
                    "— Aqui dizia para que serviu. Aqui, no que virou. São duas coisas, e quase "
                    "todo mundo só me pergunta de quem foi a culpa.",
                    "Ele pousa a pena.",
                    "— Os pedidos estão ali. Se encontrar um registro, traga inteiro. O que "
                    "falta também conta.",
                ),
            ),
            RegionNpc(
                R.TRAINER, "⚔️ Oris", "⚔️ Oris, o Instrutor de Posição", "oris pell",
                (
                    "Oris está parado no meio da passarela molhada, com o peso igual nos dois "
                    "pés. Nada nele se mexe quando você chega.",
                    "— Você pisou em três tábuas soltas para vir até aqui. Eu contei.",
                    "Ele indica um trecho seco, marcado com giz.",
                    "— Em chão ruim, quem escolhe onde pisar escolhe quem cai. Comece por aí. A "
                    "arma vem depois.",
                ),
            ),
            RegionNpc(
                R.MERCHANT, "🧪 Niva", "🧪 Niva, a Alquimista do Porto", "niva sol",
                (
                    "Niva mergulha as luvas numa bacia, conta em voz baixa e só depois toca nos "
                    "frascos. Cada recipiente tem etiqueta, data e uma tampa bem presa.",
                    "— Mostre as mãos. Algum corte aberto? Então não encoste na água lá fora.",
                    "Ela alinha as poções por tamanho sobre o balcão.",
                    "— Já perdi gente que tinha certeza de que não era nada. Leve o que precisa "
                    "e use antes de precisar muito.",
                ),
                True,
            ),
        ),
        Artisan("⚒️ Dema", "Dema", "⚒️ <b>Dema, o Artesão do Porto</b>", "dema rask"),
    ),
    "altos": RegionRefuge(
        "Acima do Abrigo, a estrada vira degrau, e o degrau vira ponte. O vento traz cinza "
        "mineral, os cabos antigos gemem com um peso que ninguém mais usa, e cada pedra parece "
        "segurar outra. Os Altos foram feitos para não cair. As marcas nos paredões contam as "
        "vezes em que isso não bastou.",
        "O Abrigo do Peso se encaixa numa dobra da montanha, onde o vento passa por cima. Muros "
        "de contenção, vigas duplas, coberturas baixas: tudo aqui tem um segundo apoio, para "
        "quando o primeiro falhar.\n\n"
        "As pessoas se organizam do mesmo jeito. Ninguém fica de guarda sozinho, ninguém carrega "
        "até o limite, e quem chega da escarpa senta perto do braseiro antes de contar o que viu. "
        "A pedra aguenta muito. Eles aprenderam a não pedir o mesmo de gente.",
        (
            RegionNpc(
                R.LEADER, "📜 Maro", "📜 Maro, o Herdeiro do Concordato", "maro keln",
                (
                    "Maro segura dois documentos lado a lado, com o mesmo selo e ordens opostas. "
                    "Sorri como quem perdeu uma aposta antiga.",
                    "— Vim até aqui atrás da versão oficial. Encontrei quatro.",
                    "Ele guarda as folhas no estojo, uma por vez.",
                    "— O Concordato decidia muito e lembrava pouco. Se alguém lhe contar que "
                    "aquela época foi gloriosa, pergunte quem carregava a pedra.",
                ),
            ),
            RegionNpc(
                R.REGISTRAR, "🖋️ Sel", "🖋️ Sel, a Leitora de Ordens", "sel ardan",
                (
                    "Sel lê uma ordem gasta, vira a folha e procura a data. Não encontra. "
                    "Carimba o verso e a coloca numa pilha separada.",
                    "— Ordem sem data ainda manda em muita gente por aqui. Eu prefiro saber quem "
                    "escreveu e quando deixou de valer.",
                    "Ela aponta para o mural, com pedidos em fileiras exatas.",
                    "— Estes têm data, nome e motivo. São os que merecem o seu tempo.",
                ),
                True,
            ),
            RegionNpc(
                R.TRAINER, "⚔️ Hesa", "⚔️ Hesa, a Guia da Escarpa", "hesa tor",
                (
                    "Hesa enrola uma corda no antebraço, por cima de uma cicatriz, e confere os "
                    "ganchos um a um. Fala sem parar o que está fazendo.",
                    "— O manual dizia que a ponte aguentava. Eu vi a ponte cair com o manual em "
                    "cima.",
                    "Ela joga a corda no ombro e encara você.",
                    "— Aqui se treina para o que acontece, e não para o que está escrito. Pegue "
                    "uma arma e me mostre onde você perde o equilíbrio.",
                ),
                True,
            ),
            RegionNpc(
                R.MERCHANT, "🧪 Rava", "🧪 Rava, a Coordenadora do Abrigo", "rava kern",
                (
                    "Rava conta os frascos da prateleira, anota o que falta e separa uma parte "
                    "para o próximo resgate. O resto fica no balcão.",
                    "— Esta caixa é de quem ainda está lá fora. Desta outra você pode comprar.",
                    "Ela apoia as mãos calejadas na madeira.",
                    "— Já perdi uma equipe porque alguém achou que dava para aguentar mais um "
                    "pouco. Leve o bastante para voltar, e não só para chegar.",
                ),
                True,
            ),
        ),
        Artisan("⚒️ Doren", "Doren", "⚒️ <b>Doren, o Mantenedor das Pontes</b>", "doren vask"),
    ),
    "confins": RegionRefuge(
        "Depois do último sino, a estrada deixa de prometer. Marcos aparecem na névoa e somem no "
        "passo seguinte, pontes chegam a margens sem caminho, e há placas gêmeas que não dizem a "
        "mesma coisa. Os Confins não escondem nada. Só não garantem que o lugar de onde você saiu "
        "ainda esteja lá.",
        "Cordas ligam cada porta à seguinte, e cada poste tem número, data e a letra de quem "
        "conferiu. Os sinos tocam em horas certas, para que ninguém precise confiar na própria "
        "conta. No centro, o braseiro arde entre duas cadeiras.\n\n"
        "Uma é para quem chega. A outra é da testemunha. No Último Refúgio, toda história é "
        "contada a alguém que escreve, porque lembrar sozinho já custou caro demais.",
        (
            RegionNpc(
                R.LEADER, "🧭 Sera", "🧭 Sera, a Coordenadora da Vigília", "sera nol",
                (
                    "Sera anota a sua chegada num registro, fecha a bolsa e repete tudo num "
                    "segundo caderno, do outro lado do cinto. Compara os dois.",
                    "— Iguais. Bom. Diga o seu nome mais uma vez, por favor.",
                    "Ela escuta, e só então relaxa os ombros.",
                    "— Não é desconfiança de você. É de mim. Aqui, ninguém sai sem que duas "
                    "pessoas saibam por onde.",
                ),
                True,
            ),
            RegionNpc(
                R.REGISTRAR, "🖋️ Roven", "🖋️ Roven, o Registrador do Último Refúgio",
                "roven pell",
                (
                    "Roven amarra dois relatos do mesmo dia com um único cordão e marca o nó com "
                    "cera. Nenhum deles foi riscado.",
                    "— Um diz que a ponte existe. O outro diz que nunca existiu. Guardei juntos, "
                    "para que discutam entre si.",
                    "Ele indica o mural com um gesto gentil.",
                    "— Os pedidos estão ali. Se o que encontrar não combinar com o papel, não "
                    "conserte nada. Só me conte.",
                ),
            ),
            RegionNpc(
                R.TRAINER, "⚔️ Talen", "⚔️ Talen, o Cartógrafo da Ausência", "talen nyr",
                (
                    "Talen prende sinos pequenos numa corda, puxa de leve e espera o último "
                    "parar. Repete o gesto na direção contrária.",
                    "— Ida e volta. Já andei por uma estrada que só existia na volta. Nem todos "
                    "os meus companheiros descobriram a tempo.",
                    "Ele crava uma estaca no chão de treino.",
                    "— Primeiro você aprende a recuar sem se perder. Depois eu ensino a avançar.",
                ),
            ),
            RegionNpc(
                R.MERCHANT, "🧪 Haro", "🧪 Haro, o Guardador do Braseiro", "haro sen",
                (
                    "Haro ajeita a brasa com uma ferramenta gasta e empurra uma cadeira para "
                    "perto do fogo. Só fala depois que você se senta.",
                    "— Calor primeiro. Depois você me conta, eu conto de volta, e a gente vê se "
                    "é a mesma história.",
                    "Ele abre um armário baixo, cheio de frascos embrulhados em lã.",
                    "— Ninguém enlouquece sozinho enquanto eu estiver de pé. Mas leve um destes "
                    "por garantia.",
                ),
            ),
            RegionNpc(
                R.MENTOR, "🎖️ Eris", "🎖️ Eris, a Herdeira dos Registros", "eris val",
                (
                    "Eris encara duas folhas oficiais, com selos perfeitos e conclusões "
                    "contrárias. Demora a perceber que você chegou.",
                    "— Passei a vida achando que o documento certo resolveria tudo. As duas são "
                    "verdadeiras. Eu conferi.",
                    "Ela dobra as folhas com cuidado e respira fundo.",
                    "— Rever o que se sabia dói mais do que não saber. Se veio pôr à prova o que "
                    "aprendeu, está no lugar certo.",
                ),
                True,
            ),
        ),
        Artisan("⚒️ Ofícios", "O artesão", "⚒️ <b>Oficina do Último Refúgio</b>", None),
    ),
}

# Narração escrita no masculino (Thorin, Darian) ou no feminino (Sila). ``como ele responde``
# fala do couro, não de Thorin.
_TO_FEMININE = (
    (re.compile(r"\bEle\b"), "Ela"),
    (re.compile(r"(?<!como )\bele\b"), "ela"),
    (re.compile(r"\bsatisfeito\b"), "satisfeita"),
)
_TO_MASCULINE = ((re.compile(r"\bEla\b"), "Ele"), (re.compile(r"\bela\b"), "ele"))
_VOICES = {
    "Sila": (True, "sila renn"),
    "Darian": (False, "darian veyr"),
    "Thorin": (False, "torren vhal"),
}


def _voices(region_key: str):
    refuge = REFUGES[region_key]
    merchant = refuge.npc(NpcRole.MERCHANT)
    trainer = refuge.npc(NpcRole.TRAINER)
    artisan = refuge.artisan
    hub_image = location_key(REGION_HUBS[region_key].hub)
    yield "Sila", merchant.first_name, merchant.feminine, npc_key(merchant.portrait)
    yield "Darian", trainer.first_name, trainer.feminine, npc_key(trainer.portrait)
    yield (
        "Thorin",
        artisan.name,
        artisan.feminine,
        npc_key(artisan.portrait) if artisan.portrait else hub_image,
    )


def localize_text(text: str, region_key: str | None) -> str:
    """Troca Sila, Darian e Thorin (e o refúgio) pelos da Região. No Ocaso, nada muda."""
    if region_key not in REFUGES:
        return text
    refuge, hub = REFUGES[region_key], REGION_HUBS[region_key]
    text = text.replace("⚒️ <b>Thorin, o Mestre dos Ofícios</b>", refuge.artisan.title)
    text = text.replace("no Refúgio do Ocaso", f"{hub.at} {hub.hub}")
    for source, name, feminine, _image in _voices(region_key):
        if source not in text:
            continue
        source_feminine = _VOICES[source][0]
        swaps = ()
        if feminine != source_feminine:
            swaps = _TO_FEMININE if feminine else _TO_MASCULINE
        paragraphs = text.split("\n\n")
        for index, paragraph in enumerate(paragraphs):
            # O pronome só muda na narração (itálico); a fala pode citar outra pessoa.
            if paragraph.startswith("<i>"):
                for pattern, new in swaps:
                    paragraph = pattern.sub(new, paragraph)
            paragraphs[index] = paragraph.replace(source, name)
        text = "\n\n".join(paragraphs)
    return text


def localize(screen: Screen, region_key: str | None) -> Screen:
    """Tela compartilhada com o nome, o pronome e o retrato do NPC da Região."""
    if region_key not in REFUGES:
        return screen
    image = screen.image_key
    for source, _name, _feminine, portrait in _voices(region_key):
        if image == npc_key(_VOICES[source][1]):
            image = portrait
            break
    return replace(screen, text=localize_text(screen.text, region_key), image_key=image)
