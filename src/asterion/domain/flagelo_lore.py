"""O Despertar dos Flagelos: textos aprovados de Bestiário e Códice (espec. final §15–§16).

Copiados literalmente da especificação aprovada pelo autor. Não acrescentar lore: nada de
Avesso senciente, viagem temporal, Região 7, culpa coletiva dos Hemários ou explicação causal.
Bestiário e Códice registram o conhecimento do personagem (cada entrada é por personagem).
"""

from __future__ import annotations

from dataclasses import dataclass

# §15 Bestiário: descrição + "Conhecimento", por ``flagelo_id``.
BESTIARY_TEXTS: dict[str, tuple[str, str]] = {
    "varkhenn": (
        "Varkhenn não parece carregar cinzas. Parece ter sido construído por elas. O corpo é "
        "coberto por placas escuras, rachadas e impregnadas de fuligem. Entre as fissuras há "
        "pontos de calor baixo, como brasas que resistiram mais tempo do que deveriam. Ele "
        "avança sem pressa, e cada golpe parece carregar o peso de alguma coisa que já caiu. "
        "Os registros associam Varkhenn ao desgaste, queimaduras, redução ofensiva e golpes "
        "pesados.",
        "criatura anômala associada ao desgaste das Terras do Ocaso; origem desconhecida.",
    ),
    "nharvek": (
        "Nharvek parece uma criatura presa à própria estrutura. Fibras grossas atravessam seu "
        "corpo e desaparecem sob placas de matéria vegetal endurecida. Um puxão, uma tensão, "
        "um nó; depois o alvo percebe que já não se move como antes. Os registros associam "
        "Nharvek à redução de Agilidade e Defesa e à pressão sobre vários combatentes.",
        "criatura anômala associada a laços, pressão e alteração de ritmo.",
    ),
    "azharel": (
        "Azharel é difícil de descrever de frente. A posição das placas parece mudar conforme "
        "o ponto de observação. Uma linha pode parecer reta de um lado e inclinada de outro. "
        "Não há evidência de teletransporte ou viagem temporal. Há apenas referências que "
        "deixam de concordar.",
        "criatura anômala ligada a referências incompatíveis. Nenhuma conclusão sobre o "
        "Avesso deve ser extraída deste registro.",
    ),
    "hemrath": (
        "Hemrath apresenta anatomia que lembra estrutura médica deformada, mas não há "
        "evidência de que seja criação de Hemaris. Placas rubras, válvulas naturais e bolsas "
        "se contraem sob pressão. Quando ferido, parece reorganizar o próprio dano.",
        "criatura anômala de pressão biológica e sustentação. Relação com Hemaris não "
        "estabelecida.",
    ),
    "korvann": (
        "Korvann parece ter sido montado ao redor de um princípio: nada pode cair sem que "
        "alguma coisa carregue o peso. Placas de pedra, cabos e massas de metal estão presos "
        "ao corpo em pontos semelhantes a sistemas de sustentação. Seus golpes não são "
        "rápidos; são inevitáveis.",
        "criatura anômala associada a carga, sustentação e contrapeso.",
    ),
    "vaelith": (
        "Vaelith é difícil de registrar porque dois registros honestos podem discordar. Uma "
        "testemunha descreve uma lâmina; outra descreve duas. Uma registra uma postura; outra "
        "registra uma postura incompatível. O corpo, entretanto, permanece presente.",
        "criatura anômala associada a leituras incompatíveis e fraturas locais. Isso não prova "
        "que o Avesso seja senciente nem prova viagem temporal.",
    ),
}

# Fase C3 (MOLDES_FASE_C3_FLAGELOS.md, aprovado pelo autor): emoji próprio de cada Flagelo,
# usado no título do combate, nas barras do Despertar, nos botões e na Tela do Flagelo.
FLAGELO_EMOJI: dict[str, str] = {
    "varkhenn": "🔥",
    "nharvek": "🕸️",
    "azharel": "📐",
    "hemrath": "🩸",
    "korvann": "🗿",
    "vaelith": "🪞",
}

# Textos das telas novas (modelos aprovados pelo autor em 2026-12-23).
# Abertura do combate: no máximo 3 linhas no celular (até 120 caracteres).
COMBAT_NARRATIONS: dict[str, str] = {
    "varkhenn": (
        "Varkhenn avança como uma muralha em brasa. As placas rangem, a cinza cai, e o calor "
        "chega antes do golpe."
    ),
    "nharvek": (
        "Nharvek não avança: ele se estende. As fibras correm pelo chão e se fecham em nós ao "
        "redor de cada passo."
    ),
    "azharel": (
        "Azharel muda de ângulo a cada olhar. O golpe parece vir de um lado, e o corpo já está "
        "inclinado para o outro."
    ),
    "hemrath": (
        "Hemrath respira como uma ferida aberta. As placas rubras se contraem, e o ar em volta "
        "fica pesado e quente."
    ),
    "korvann": (
        "Korvann chega devagar, e o chão sente antes de você. Os cabos se esticam, e a pedra "
        "começa a descer."
    ),
    "vaelith": (
        "Vaelith ergue uma lâmina, e depois são duas. Ambas parecem verdadeiras, e só uma delas "
        "vai cortar você."
    ),
}

# Tela do Flagelo desperto.
AWAKE_TEXTS: dict[str, str] = {
    "varkhenn": (
        "A cinza das Terras do Ocaso se abriu, e Varkhenn está de pé. As brasas ardem por dentro "
        "das placas rachadas, e cada passo faz o chão afundar um pouco mais. Quem chega perto "
        "sente primeiro o calor, depois o peso. Ele não recua e não se cansa: só vai parar "
        "quando alguém o derrubar."
    ),
    "nharvek": (
        "As raízes dos Vales dos Enforcados se retesaram, e Nharvek se soltou delas. As fibras "
        "se arrastam por entre as pedras, à procura de tornozelos, pulsos e gargantas. Quem "
        "chega perto sente primeiro um puxão, depois o nó. Ele não persegue ninguém: aperta, "
        "até que alguém o corte pela base."
    ),
    "azharel": (
        "O horizonte das Planícies de Nareth entortou, e Azharel está no meio dele. As placas "
        "mudam de ângulo a cada passo, e nenhuma linha concorda com a outra. Quem chega perto "
        "perde primeiro a mira, depois a certeza. Ele não foge e não se esconde: apenas espera "
        "que alguém erre."
    ),
    "hemrath": (
        "As águas das Várzeas Carmesins ficaram mornas, e Hemrath emergiu delas. As válvulas se "
        "abrem e se fecham sob as placas rubras, e cada corte se fecha quase tão depressa quanto "
        "foi aberto. Quem chega perto sente primeiro o cheiro, depois a pressão. Ele só cai se "
        "for ferido mais rápido do que se refaz."
    ),
    "korvann": (
        "A pedra dos Altos Cinéreos cedeu, e Korvann se ergueu com ela às costas. Cabos e massas "
        "de metal pendem do corpo, esticados até o limite. Quem chega perto sente primeiro o "
        "chão tremer, depois a sombra. Ele não tem pressa: cada golpe desce até o fim, haja ou "
        "não alguém embaixo."
    ),
    "vaelith": (
        "Algo se partiu nos Confins do Véu, e Vaelith está de pé diante da rachadura. Duas "
        "posturas ocupam o mesmo corpo, e cada testemunha jura ter visto a certa. Quem chega "
        "perto duvida primeiro dos olhos, depois da própria guarda. Não é preciso entendê-lo: é "
        "preciso derrubá-lo."
    ),
}

# Flagelo Derrotado (tela de quem lutou).
VICTORY_TEXTS: dict[str, str] = {
    "varkhenn": (
        "Varkhenn dobra os joelhos pela primeira vez. As brasas se apagam uma a uma, as placas "
        "se partem, e o corpo imenso volta a ser o que sempre pareceu: cinza. O silêncio demora "
        "a se quebrar. Então alguém respira fundo, alguém ri, e vocês entendem que acabou."
    ),
    "nharvek": (
        "O último fio se rompe com um estalo seco. Nharvek tenta se estender mais uma vez, mas "
        "já não há onde se prender, e as fibras caem frouxas sobre as pedras. Só então vocês "
        "percebem o quanto estavam presos. Alguém dá um passo, depois outro. Nada mais puxa de "
        "volta."
    ),
    "azharel": (
        "Pela primeira vez, todos os golpes acertam o mesmo lugar. As placas de Azharel param de "
        "girar, uma linha se endireita, depois outra, e o corpo inteiro cai como um desenho que "
        "perdeu a mão que o segurava. O horizonte volta ao lugar. Vocês também."
    ),
    "hemrath": (
        "Uma ferida se abre em Hemrath, e desta vez não se fecha. As válvulas falham, as bolsas "
        "murcham, e a respiração que enchia o ar vira um chiado, depois nada. O calor vai embora "
        "devagar. Vocês ficam ali, de mãos vermelhas, ouvindo apenas o próprio coração."
    ),
    "korvann": (
        "Um cabo se parte, e o som corre pela montanha. Korvann tenta segurar o próprio peso, "
        "mas nada mais o sustenta, e ele desaba com tudo o que carregava. O chão treme uma "
        "última vez e se aquieta. Quando a poeira baixa, os ombros de vocês parecem mais leves."
    ),
    "vaelith": (
        "As duas lâminas caem, e só uma toca o chão. As posturas de Vaelith se dobram uma sobre "
        "a outra até restar um corpo só, imóvel, igual aos olhos de todos. Vocês se entreolham, "
        "e pela primeira vez na luta todos viram a mesma coisa: ele caiu."
    ),
}

# Aviso de nascimento no grupo da comunidade (dois parágrafos).
SPAWN_TEXTS: dict[str, str] = {
    "varkhenn": (
        "Primeiro veio o calor. Depois, um silêncio que calou até os corvos. Então o chão das "
        "Terras do Ocaso se partiu, e da cinza que ninguém ousava remexer ergueu-se Varkhenn, "
        "com placas negras no lugar da pele e brasas no lugar das veias."
    ),
    "nharvek": (
        "Primeiro as árvores pararam de balançar. Depois, as cordas dos Vales dos Enforcados se "
        "esticaram sem que ninguém as tocasse. Então a terra soltou o que segurava, e entre "
        "fibras e nós ergueu-se Nharvek, arrastando consigo tudo o que havia prendido."
    ),
    "azharel": (
        "Primeiro as sombras deixaram de concordar com o sol. Depois, os marcos das Planícies de "
        "Nareth passaram a apontar para lugares diferentes. Então uma linha se partiu no "
        "horizonte, e dela saiu Azharel, inclinado em um ângulo que nenhum olho consegue medir."
    ),
    "hemrath": (
        "Primeiro a água esquentou. Depois, as margens das Várzeas Carmesins começaram a "
        "pulsar, devagar, como um peito adormecido. Então a lama se abriu como um corte, e dela "
        "emergiu Hemrath, coberto de placas rubras, respirando o que não era ar."
    ),
    "korvann": (
        "Primeiro foi um estalo, longe, no alto. Depois, as pedras dos Altos Cinéreos "
        "começaram a descer sem vento que as empurrasse. Então a encosta inteira se levantou, e "
        "era Korvann, com a montanha presa às costas por cabos que gemiam a cada passo."
    ),
    "vaelith": (
        "Primeiro, dois vigias contaram a mesma noite de formas diferentes. Depois, os registros "
        "dos Confins do Véu passaram a se contradizer. Então algo se partiu sem fazer som, e da "
        "fratura saiu Vaelith, com uma lâmina na mão, ou talvez duas."
    ),
}
SPAWN_CALL = (
    "Cada caçada, cada luta e cada passo na estrada o trouxeram até aqui. Agora ele caminha, e "
    "não vai parar sozinho. Que se levantem todos os que ainda têm força para lutar."
)

# Aviso de morte no grupo: ``{fought}`` é "Foram N os que ficaram" ou "Uma só pessoa ficou";
# ``{them}`` é "deles" ou "dela".
DEFEAT_NOTICE_TEXTS: dict[str, str] = {
    "varkhenn": (
        "A cinza enfim baixou sobre as Terras do Ocaso. {fought} diante de Varkhenn quando o "
        "mais sensato era correr, e foi diante {them} que a última brasa se apagou."
    ),
    "nharvek": (
        "As cordas dos Vales dos Enforcados voltaram a balançar com o vento. {fought} diante de "
        "Nharvek quando o mais sensato era correr, até que o último nó se desfez."
    ),
    "azharel": (
        "O horizonte das Planícies de Nareth voltou a ser uma linha só. {fought} diante de "
        "Azharel quando o mais sensato era correr, até que o último ângulo se fechou."
    ),
    "hemrath": (
        "As águas das Várzeas Carmesins esfriaram outra vez. {fought} diante de Hemrath quando o "
        "mais sensato era correr, até que a última ferida deixou de se fechar."
    ),
    "korvann": (
        "As pedras dos Altos Cinéreos pararam de cair. {fought} diante de Korvann quando o mais "
        "sensato era correr, até que o último cabo se partiu."
    ),
    "vaelith": (
        "Os registros dos Confins do Véu voltaram a contar a mesma história. {fought} diante de "
        "Vaelith quando o mais sensato era correr, até que a última lâmina caiu."
    ),
}
DEFEAT_NOTICE_END = (
    "A Região volta a respirar, por enquanto. Sob a terra, o próximo Despertar já começou a "
    "contar os passos."
)

# Textos comuns a todos os Flagelos (``{name}`` é o nome curto; ``{felt}``, o que se sentia).
FELT = {"varkhenn": "o calor"}
RANKING_TEXT = (
    "Cada golpe, cada escudo erguido e cada ferida fechada pesou nesta queda. Estes são os nomes "
    "que mais fizeram por ela."
)
NO_REWARD_TEXT = (
    "{name} caiu, mas foram outras mãos que decidiram a luta. Você esteve perto o bastante para "
    "sentir {felt}, não o bastante para deixar sua marca. Os restos do Flagelo ficam com quem "
    "mais feriu, protegeu e curou. Da próxima vez, entre cedo e lute até o fim."
)
DEFEAT_TEXT = (
    "O golpe tira o chão de você, e o mundo escurece por um instante. Mãos amigas arrastam você "
    "para longe do Flagelo, enquanto os outros seguram a linha. Quando o ar voltar ao "
    "peito e as pernas firmarem, você se levanta outra vez, com a vida cheia, para lutar."
)
IDLE_TEXT = (
    "Diante de um Flagelo, hesitar também é uma escolha. Foram 3 turnos sem agir, e o grupo "
    "fechou a linha sem você. Recupere o fôlego e firme as mãos: em 1 minuto você pode voltar."
)
ALLY_TEXT = (
    "O Flagelo não dá trégua, mas um gesto seu ainda pode manter alguém de pé. Quem vai receber "
    "o seu apoio?"
)

def bestiary_note(flagelo_id: str) -> str:
    description, knowledge = BESTIARY_TEXTS[flagelo_id]
    return f"{description}\n\nConhecimento: {knowledge}"


@dataclass(frozen=True, slots=True)
class CodexText:
    entry_id: str
    fragment_id: str
    title: str
    text: str
    order: int


GENERAL_CODEX = CodexText(
    "codex.flagelo.despertar",
    "codex.flagelo.despertar.registro",
    "O Despertar dos Flagelos",
    "Seis ocorrências anômalas surgem após atividade regional acumulada. Não são os seis "
    "Chefes de Campanha e não os substituem. A cada derrota, o ciclo regional reinicia. Ainda "
    "não existe explicação única para o fenômeno.",
    400,
)

# §16 por ``flagelo_id``: a entrada ``codex.flagelo.<id>`` (``FlageloDefinition.codex_key``).
FLAGELO_CODEX: dict[str, CodexText] = {
    "varkhenn": CodexText(
        "codex.flagelo.varkhenn",
        "codex.flagelo.varkhenn.registro",
        "Cinzas e Varkhenn",
        "Varkhenn concentra características das Terras do Ocaso: desgaste, fuligem, peso e "
        "persistência. Sua relação exata com a atividade regional permanece desconhecida.",
        401,
    ),
    "nharvek": CodexText(
        "codex.flagelo.nharvek",
        "codex.flagelo.nharvek.registro",
        "Laços e Nharvek",
        "Nharvek apresenta estruturas semelhantes à rede subterrânea dos Vales. Isso não "
        "demonstra que a Matriarca das Raízes o criou nem que faça parte da mesma rede.",
        402,
    ),
    "azharel": CodexText(
        "codex.flagelo.azharel",
        "codex.flagelo.azharel.registro",
        "Meridiano e Azharel",
        "Azharel reproduz o problema de referências que deveriam concordar e deixam de "
        "concordar. Não há evidência suficiente para concluir deslocamento temporal, duplicação "
        "física ou consciência independente.",
        403,
    ),
    "hemrath": CodexText(
        "codex.flagelo.hemrath",
        "codex.flagelo.hemrath.registro",
        "Hemaris e Hemrath",
        "Semelhança visual não estabelece origem. Hemários modernos não são experimentos vivos "
        "nem culpados coletivos pelo Projeto Hemaris.",
        404,
    ),
    "korvann": CodexText(
        "codex.flagelo.korvann",
        "codex.flagelo.korvann.registro",
        "Peso e Korvann",
        "Korvann reproduz princípios de carga, sustentação e contrapeso conhecidos dos Altos. "
        "Isso não prova que seja máquina antiga ou fabricação asteriana.",
        405,
    ),
    "vaelith": CodexText(
        "codex.flagelo.vaelith",
        "codex.flagelo.vaelith.registro",
        "Fraturas e Vaelith",
        "Vaelith demonstra que registros incompatíveis podem continuar sendo testemunhos "
        "honestos. Sua existência não prova consciência do Avesso nem viagem temporal.",
        406,
    ),
}

ALL_CODEX: tuple[CodexText, ...] = (GENERAL_CODEX, *FLAGELO_CODEX.values())
