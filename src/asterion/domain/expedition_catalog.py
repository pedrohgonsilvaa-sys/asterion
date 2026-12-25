"""As cinco Rotas da Expedição: textos, escolhas e o chefe do fim do caminho.

Rotas e qualidade das opções aprovadas pelo autor em 2026-11-12. Em 2026-12-24 o autor pediu
textos mais imersivos, botões de 2 a 3 palavras com emoji e um chefe no final; os chefes são
os mesmos da Provação do Juramento (``OATH_TRIAL_CATALOG``), um por Rota.

Nos avisos do grupo, ``{guild}``, ``{route}`` e ``{boss}`` são trocados pela tela.
"""

from __future__ import annotations

from asterion.domain.expeditions import (
    ExpeditionBoss,
    ExpeditionOption,
    ExpeditionRoute,
    ExpeditionStage,
    OptionQuality,
)
from asterion.domain.oaths import OATH_TRIAL_CATALOG

_F = OptionQuality.FAVORABLE
_N = OptionQuality.NEUTRAL
_P = OptionQuality.POOR
_TRIALS = {trial.trial_id: trial for trial in OATH_TRIAL_CATALOG}


def _stage(flavor: str, *options: tuple[str, str, str, OptionQuality]) -> ExpeditionStage:
    return ExpeditionStage(
        flavor,
        tuple(
            ExpeditionOption(option_id, label, quality, emoji)
            for option_id, emoji, label, quality in options
        ),
    )


def _boss(trial_id: str, emoji: str, **texts: str) -> ExpeditionBoss:
    return ExpeditionBoss(_TRIALS[trial_id].encounter(3).creature, emoji, **texts)


EXPEDITION_ROUTE_CATALOG: tuple[ExpeditionRoute, ...] = (
    # Terras do Ocaso
    ExpeditionRoute(
        "expedition.rotas_sob_a_cinza",
        "Rotas sob a Cinza",
        (
            _stage(
                "A estrada antiga ainda mostra seus marcos, tortos e meio enterrados, mas na "
                "mesma linha de sempre. Ao lado, a encosta parece inteira. De perto, dá para ver "
                "que parte dela já desceu uma vez. A cinza cai devagar e cobre as pegadas assim "
                "que vocês levantam o pé.",
                ("a", "🪨", "Seguir Marcos", _F),
                ("b", "⛰️", "Contornar Encosta", _P),
                ("c", "🛠️", "Reforçar Rota", _N),
            ),
            _stage(
                "Um muro caído fecha a passagem, e cada pancada ecoa longe demais. Rente à "
                "parede, dentes de metal ainda se encaixam sob a fuligem, como se esperassem uma "
                "mão que soubesse girá-los. Existe também uma fenda lateral. O ar que sai dela "
                "é frio, e ninguém sabe onde termina.",
                ("a", "💥", "Forçar Passagem", _P),
                ("b", "⚙️", "Procurar Mecanismo", _F),
                ("c", "🚪", "Entrada Lateral", _N),
            ),
            _stage(
                "De longe, a travessia parece simples. De perto, algumas pedras estão gastas e "
                "outras parecem novas, porque ninguém voltou depois de pisar nelas. A cinza "
                "esconde a diferença de quem tem pressa. O silêncio à frente pede olhos antes de "
                "pés.",
                ("a", "🏃", "Avançar Logo", _N),
                ("b", "👁️", "Observar Antes", _F),
                ("c", "🦶", "Testar Estrutura", _P),
            ),
        ),
        "O Guardião desaba sem um som, e a cinza que ele segurava finalmente cai. Por trás dele "
        "não havia porta nenhuma, só a estrada seguindo em frente. Vocês voltam cobertos de "
        "fuligem, e desta vez as pegadas ficam.",
        lore=(
            "Antes da queda, estas estradas levavam pão, sal e cartas até o Ocaso. Hoje levam só "
            "o vento. Dizem que a cinza cobriu tudo, menos os sinais de quem prometeu voltar. "
            "Alguém ainda cuida deles, e ninguém sabe quem."
        ),
        boss=_boss(
            "jur_guardioes_do_limiar",
            "🪨",
            approach=(
                "A estrada termina diante de um arco sem muralha, sem porta e sem nada do outro "
                "lado. Mesmo assim, alguma coisa monta guarda ali. {boss} vira o rosto coberto de "
                "cinza na direção da sua Guilda e não sai da frente."
            ),
            room=(
                "Vocês param à sombra do último marco. À frente, pedra range contra pedra, como "
                "um portão que não quer abrir. Ainda há tempo de apertar as correias e respirar. "
                "Quando o último do grupo chegar, ninguém mais vai esperar."
            ),
            combat=(
                "O arco treme a cada passo da criatura, e a cinza levanta em volta dela. O "
                "Guardião não pergunta quem passa. Ele apenas permanece."
            ),
            defeat=(
                "Um a um, vocês caem antes do arco. A cinza cobre tudo com calma, como já cobriu "
                "tantos outros. Quando abrem os olhos, estão de volta à estrada, vivos, e os "
                "marcos apontam para casa."
            ),
            crowd_found=(
                (
                    "A Expedição da Guilda {guild} atravessou {route} até onde a estrada acaba. "
                    "Ali, sob um arco "
                    "que não protege nada, {boss} se ergue para guardá-lo.\n\n"
                    "Depois de dias de marcha, os expedicionários chegam devagar. A fuligem pesa "
                    "nos mantos, as correias rangem e ninguém desperdiça fôlego com palavras."
                ),
                (
                    "O último marco da Expedição da Guilda {guild} ficou para trás, e {route} se "
                    "fecha num arco "
                    "sem muralha. {boss} desperta da cinza, como se nunca tivesse deixado o "
                    "posto.\n\n"
                    "Primeiro surgem as pegadas, depois os vultos. Os expedicionários avançam "
                    "ombro a ombro, lâminas soltas na bainha e rostos cobertos contra o pó."
                ),
                (
                    "A Expedição da Guilda {guild} alcançou o fim de {route}: um arco, e do outro "
                    "lado não há "
                    "nada. Mesmo assim, {boss} não cede um passo.\n\n"
                    "Botas rachadas pela jornada, gargantas secas, mãos firmes. Os "
                    "expedicionários param diante da pedra e escutam a própria respiração antes "
                    "do primeiro golpe."
                ),
            ),
            crowd_won=(
                "O arco no fim de {route} está vazio pela primeira vez em muito tempo. {boss} "
                "caiu, e a Guilda {guild} atravessou o limiar e voltou para contar."
            ),
            crowd_lost=(
                "A Guilda {guild} chegou ao fim de {route}, mas não passou dele. {boss} continua "
                "de pé sob o arco, e a cinza já cobriu as marcas da luta."
            ),
        ),
    ),
    # Vales dos Enforcados
    ExpeditionRoute(
        "expedition.o_que_se_enreda",
        "O Que se Enreda",
        (
            _stage(
                "A ponte aparece na névoa, longa demais para se ver o outro lado. O musgo "
                "engoliu as cordas até virarem parte da madeira, mas as velhas amarras ainda "
                "seguram firme. Lá embaixo, entre as raízes, algo parece uma passagem. Nada "
                "indica o que a sustenta. O vento para, e a ponte continua rangendo.",
                ("a", "🪢", "Reforçar Cordas", _N),
                ("b", "🕳️", "Procurar Passagem", _P),
                ("c", "🌉", "Seguir Ponte", _F),
            ),
            _stage(
                "Alguém riscou os troncos em alturas diferentes, sempre com o mesmo desenho. "
                "Os sinais se respondem de árvore em árvore, como uma conversa que ninguém "
                "terminou. O mato fechado esconde o resto, e basta mexer nele para a trilha "
                "sumir. A mata engole os passos de quem não presta atenção.",
                ("a", "🔎", "Comparar Marcas", _F),
                ("b", "🌿", "Limpar Passagem", _P),
                ("c", "🥾", "Seguir Trilha", _N),
            ),
            _stage(
                "A trilha desce até o centro dos Vales, onde as raízes se cruzam como veias sobre "
                "a pedra. Acima de vocês, velhas plataformas ainda pendem das árvores, presas por "
                "nós que alguém soube dar. Fugir do centro leva a um mato onde nem os pássaros "
                "entram.",
                ("a", "↪️", "Evitar Centro", _P),
                ("b", "🪵", "Conferir Estruturas", _F),
                ("c", "🧭", "Manter Rota", _N),
            ),
        ),
        "A última placa cai e, por um instante, todos os nomes do Vale são ditos de uma vez. "
        "Depois, silêncio. As cordas afrouxam, a mata abre caminho, e vocês voltam para casa com "
        "o que ela não conseguiu prender.",
        lore=(
            "Nos Vales dos Enforcados, as cordas são mais velhas que as forcas. Dizem que cada nó "
            "guarda um nome, e que a mata aperta os que foram esquecidos. A última caravana "
            "entrou cantando. Só a canção voltou."
        ),
        boss=_boss(
            "jur_peso_dos_nomes",
            "🪵",
            approach=(
                "As raízes se abrem em uma clareira coberta de placas, e cada placa tem um nome. "
                "No centro, algo curvado grava mais uma. {boss} não esquece quem passa por aqui, "
                "e acaba de notar a sua Guilda."
            ),
            room=(
                "Vocês param antes da última curva. Do outro lado, madeira raspa em madeira, "
                "devagar, como quem vira páginas. Ainda há tempo de apertar as correias e "
                "respirar. Quando o último do grupo chegar, ninguém mais vai esperar."
            ),
            combat=(
                "Placas de madeira batem umas nas outras, cada uma com um nome que ninguém mais "
                "chama. O Arquivista ergue a cabeça e procura espaço para os seus."
            ),
            defeat=(
                "Um a um, vocês caem entre as placas. Antes de tudo escurecer, ouvem o som de "
                "madeira sendo entalhada. A mata devolve seus corpos à estrada, vivos. Os nomes, "
                "ela guardou."
            ),
            crowd_found=(
                (
                    "A Expedição da Guilda {guild} seguiu {route} entre cordas velhas e raízes. "
                    "Na clareira das "
                    "placas, {boss} interrompe o entalhe e ergue a cabeça.\n\n"
                    "Os expedicionários entram sem cantar. Há musgo nas botas, arranhões nos "
                    "braços e um cuidado estranho em não dizer nenhum nome."
                ),
                (
                    "No fim de {route}, a Expedição da Guilda {guild} encontra uma clareira onde "
                    "cada placa guarda "
                    "um nome. {boss} já separa madeira nova.\n\n"
                    "A mata se abre aos puxões. Os expedicionários surgem com cipós presos ao "
                    "equipamento, armas em punho e os olhos longe das inscrições."
                ),
                (
                    "Madeira raspa em madeira onde a Expedição da Guilda {guild} termina {route}. "
                    "É {boss}, "
                    "curvado sobre mais um nome que não pretende devolver.\n\n"
                    "Um passo, depois silêncio. Os expedicionários chegam em fila estreita, "
                    "cortando o último nó, cansados demais para recuar e despertos demais para "
                    "cair."
                ),
            ),
            crowd_won=(
                "As placas de {boss} estão no chão, e nenhuma leva o nome de quem o derrubou. A "
                "Guilda {guild} atravessou {route} e voltou para contar."
            ),
            crowd_lost=(
                "A Guilda {guild} chegou ao fim de {route}, mas não passou dele. No Vale, {boss} "
                "tem novas placas para pendurar."
            ),
        ),
    ),
    # Planícies de Nareth
    ExpeditionRoute(
        "expedition.medida_do_meridiano",
        "A Medida do Meridiano",
        (
            _stage(
                "Três marcos surgem no horizonte, quase na mesma linha. De longe, juram a mesma "
                "estrada. De perto, cada um inclina um pouco para o próprio lado, e o mais velho "
                "é o que mais se afasta. Em Nareth, uma só referência pode mentir sem deixar de "
                "parecer correta.",
                ("a", "🪨", "Marco Antigo", _P),
                ("b", "📐", "Comparar Marcos", _F),
                ("c", "🛤️", "Seguir Estrada", _N),
            ),
            _stage(
                "A comporta ainda geme quando o vento passa, mas a marca gravada no metal não "
                "aponta para onde a estrada vai. Quanto mais vocês andam, mais o caminho parece "
                "se corrigir sozinho. O erro está em algum lugar, e talvez não seja no chão. "
                "Fingir que a marca não existe seria fácil.",
                ("a", "🚧", "Conferir Comporta", _N),
                ("b", "🙈", "Ignorar Marca", _P),
                ("c", "🧮", "Recalcular Rota", _F),
            ),
            _stage(
                "A linha reta corta a planície como se nunca tivesse tido dúvida. O chão, porém, "
                "desce para onde o mapa diz que sobe. Atrás de vocês, o último marco confirmado "
                "ainda aparece, pequeno e firme. Em Nareth, às vezes voltar é a única forma de "
                "continuar.",
                ("a", "➡️", "Linha Reta", _N),
                ("b", "⛰️", "Confiar no Declive", _P),
                ("c", "↩️", "Voltar ao Marco", _F),
            ),
        ),
        "O Cartógrafo se desfaz em traços, e o horizonte volta ao lugar com um estalo. Por um "
        "instante, todas as estradas de Nareth apontam para casa. Vocês escolhem uma, conferem "
        "duas vezes e só então começam a andar.",
        lore=(
            "Em Nareth, o horizonte fica onde quer. Os antigos fincaram marcos para medir o "
            "mundo, e o mundo se mexeu mesmo assim. Quem se perde por lá não some: continua "
            "andando em linha reta, certo de que falta pouco."
        ),
        boss=_boss(
            "jur_medida_sem_norte",
            "🧭",
            approach=(
                "A planície acaba em um círculo de chão riscado, com caminhos que se cruzam e não "
                "levam a lugar nenhum. No meio, alguém desenha mais um. {boss} levanta a mão, e a "
                "estrada atrás da sua Guilda desaparece."
            ),
            room=(
                "Vocês param na borda do último traço. Lá dentro, as distâncias mudam cada vez "
                "que alguém pisca. Ainda há tempo de apertar as correias e respirar. Quando o "
                "último do grupo chegar, ninguém mais vai esperar."
            ),
            combat=(
                "Linhas se acendem no chão e trocam de lugar debaixo dos seus pés. O Cartógrafo "
                "não olha para vocês. Ele olha para onde vocês vão cair."
            ),
            defeat=(
                "Vocês caem em lugares que não deveriam existir, longe uns dos outros. O chão se "
                "redobra e, de repente, estão todos juntos no começo da estrada, vivos. No mapa, "
                "esta viagem nunca aconteceu."
            ),
            crowd_found=(
                (
                    "A Expedição da Guilda {guild} conferiu cada marco de {route} até o chão "
                    "virar um emaranhado "
                    "de riscos. No centro, {boss} desenha o caminho que falta.\n\n"
                    "A chegada é contida. Poeira nos mapas da jornada, bolhas nos pés e olhares "
                    "voltando para trás, só para saber se a estrada ainda existe."
                ),
                (
                    "O horizonte da Expedição da Guilda {guild} acaba num círculo riscado, no fim "
                    "de {route}. Ali, "
                    "{boss} levanta a mão, e as distâncias deixam de obedecer.\n\n"
                    "Passo contado, passo repetido. Os expedicionários avançam em formação "
                    "fechada, cada arma apontada para um lado que já não se sabe se é norte."
                ),
                (
                    "A Expedição da Guilda {guild} descobriu quem torcia os caminhos de {route}. "
                    "{boss} não se "
                    "escondia: esperava, e agora traça a última linha sobre a planície.\n\n"
                    "Os cantis da viagem estão quase mudos, as capas estalam no vento. Os "
                    "expedicionários firmam os pés na borda do traço e se recusam a piscar."
                ),
            ),
            crowd_won=(
                "O horizonte de Nareth voltou ao lugar. {boss} caiu sobre os próprios traços, e a "
                "Guilda {guild} saiu de {route} pelo caminho certo."
            ),
            crowd_lost=(
                "A Guilda {guild} chegou ao fim de {route}, mas não passou dele. {boss} já apagou "
                "a estrada por onde eles vieram."
            ),
        ),
    ),
    # Várzeas Carmesins
    ExpeditionRoute(
        "expedition.linhas_de_transferencia",
        "Linhas de Transferência",
        (
            _stage(
                "Tubos antigos cruzam a água vermelha como veias sobre o lodo. Alguns estão "
                "mortos. Outros ainda tremem com um ruído baixo e mostram onde o chão é firme. A "
                "água rasa parece um atalho, até algo se mexer embaixo dela. O dique dá a volta "
                "longe, muito longe.",
                ("a", "🧪", "Seguir Tubos", _F),
                ("b", "🌊", "Atravessar Água", _P),
                ("c", "🧱", "Contornar Dique", _N),
            ),
            _stage(
                "As válvulas ainda estão aqui, com os avisos comidos pela ferrugem. Ao lado do "
                "dique corre uma linha seca, limpa, como se alguém passasse por ela todas as "
                "noites. A rede antiga ainda respira. Cortar o que respira nunca foi boa ideia "
                "nas Várzeas.",
                ("a", "🔩", "Examinar Válvulas", _N),
                ("b", "🏜️", "Procurar Linha Seca", _F),
                ("c", "✂️", "Cortar Linha", _P),
            ),
            _stage(
                "Depois do canal, pequenas plantações crescem entre canos e água pesada. Alguém "
                "cuida delas, e deixou marcas para quem sabe andar sem pisar no que alimenta os "
                "vivos. O caminho reto passa por cima de tudo. A volta pelo canal custa o resto "
                "da luz do dia.",
                ("a", "➡️", "Seguir Direto", _P),
                ("b", "🌾", "Observar Cultivos", _F),
                ("c", "🛶", "Contornar Canal", _N),
            ),
        ),
        "A Matriz se rasga, e tudo que ela bebeu volta para a água de uma só vez. Os tubos "
        "silenciam, um por um, até o último. Vocês voltam com as botas vermelhas e o coração "
        "batendo no próprio ritmo.",
        lore=(
            "Nas Várzeas Carmesins, a água tem cor de ferro e gosto de lembrança. Os antigos "
            "ergueram tubos para levar vida de um lado a outro, e nunca disseram de onde ela "
            "saía. À noite, a rede ainda pulsa, como se alguém estivesse do outro lado."
        ),
        boss=_boss(
            "jur_sangue_que_permanece",
            "🩸",
            approach=(
                "Todos os tubos terminam no mesmo tanque, e o tanque está vivo. A superfície "
                "incha, escorre e fica de pé. {boss} sente o calor da sua Guilda antes de ver "
                "qualquer rosto."
            ),
            room=(
                "Vocês param sobre a última passarela. Lá embaixo, algo pulsa devagar, e os canos "
                "respondem. Ainda há tempo de apertar as correias e respirar. Quando o último do "
                "grupo chegar, ninguém mais vai esperar."
            ),
            combat=(
                "A água sobe até os tornozelos, morna demais. A Matriz se espalha, se junta e "
                "avança, como uma ferida que aprendeu a caminhar."
            ),
            defeat=(
                "O frio chega primeiro, depois o sono. A correnteza leva vocês pelos canos "
                "antigos e os deixa na margem, pálidos e vivos. Lá no fundo, o tanque pulsa um "
                "pouco mais forte."
            ),
            crowd_found=(
                (
                    "A Expedição da Guilda {guild} seguiu os tubos de {route} até o último "
                    "tanque. A água vermelha "
                    "incha, fica de pé e toma a forma de {boss}.\n\n"
                    "A passarela geme sob os passos cautelosos dos expedicionários. Botas "
                    "encharcadas, mantos pesados de lama e o gosto de ferro preso na boca."
                ),
                (
                    "Todos os canos de {route} levaram a Expedição da Guilda {guild} ao mesmo "
                    "lugar. Lá, {boss} "
                    "pulsa devagar, à espera de calor.\n\n"
                    "Vem primeiro o som de água rompida. Depois os expedicionários, vadeando em "
                    "silêncio, com o aço erguido acima do lodo."
                ),
                (
                    "O ruído que acompanhou a Expedição da Guilda {guild} sob o metal tinha dono. "
                    "No fim de "
                    "{route}, {boss} se levanta do tanque como uma ferida que aprendeu a "
                    "andar.\n\n"
                    "Pálidos pela longa jornada, os expedicionários apertam fivelas com dedos "
                    "manchados de ferrugem. Ninguém olha para o próprio reflexo."
                ),
            ),
            crowd_won=(
                "Os tubos das Várzeas estão em silêncio. {boss} secou, e a Guilda {guild} voltou "
                "de {route} com as botas vermelhas e todos de pé."
            ),
            crowd_lost=(
                "A Guilda {guild} chegou ao fim de {route}, mas não passou dele. Nas Várzeas, "
                "{boss} pulsa um pouco mais forte esta noite."
            ),
        ),
    ),
    # Altos Cinéreos
    ExpeditionRoute(
        "expedition.carga_sem_fim",
        "Carga sem Fim",
        (
            _stage(
                "O vento faz os cabos cantarem sobre o abismo. Os apoios são velhos, mas ainda "
                "dividem entre si o peso da montanha, e um pouco de cuidado os deixaria firmes "
                "por mais uma travessia. Há uma trilha mais baixa, longa e escura. Correr por "
                "cima de tudo isso seria apostar com a pedra.",
                ("a", "🛠️", "Reforçar Apoios", _F),
                ("b", "🥾", "Trilha Inferior", _N),
                ("c", "🏃", "Cruzar Já", _P),
            ),
            _stage(
                "O mecanismo da passagem está parado, e esse silêncio pesa mais do que o vento. "
                "Os contrapesos pendem imóveis enquanto todo o resto range em volta. Por ora, "
                "nada se move. Há momentos em que tocar menos é a forma mais segura de "
                "atravessar.",
                ("a", "⚖️", "Ajustar Equilíbrio", _N),
                ("b", "🤫", "Passar em Silêncio", _F),
                ("c", "💥", "Forçar Estrutura", _P),
            ),
            _stage(
                "O caminho passa rente a uma coluna rachada que ainda segura metade do teto. Ela "
                "não pede pressa, pede distância. Ao lado, uma passagem estreita dá a volta sem "
                "fazer perguntas. Ninguém precisa descobrir hoje quanto peso aquela pedra ainda "
                "aguenta.",
                ("a", "👣", "Seguir sem Tocar", _F),
                ("b", "🚪", "Passagem Lateral", _N),
                ("c", "🪨", "Testar Peso", _P),
            ),
        ),
        "O Sustentador dobra os joelhos, e por um momento a montanha inteira prende a "
        "respiração. Nada cai. Vocês entendem então que ela já se sustentava sozinha, e descem "
        "devagar, sem olhar para cima.",
        lore=(
            "Nos Altos Cinéreos, tudo pende de alguma coisa. Cabos seguram pontes, pontes seguram "
            "torres, e ninguém lembra o que segura os cabos. Os velhos mineiros deixavam uma "
            "moeda antes de subir. Não era para dar sorte. Era para pagar o peso."
        ),
        boss=_boss(
            "jur_o_que_sustenta",
            "⛰️",
            approach=(
                "O caminho acaba em um salão onde todos os cabos se encontram. Quem os segura não "
                "é uma coluna. {boss} abre os olhos sob o peso da montanha e, para enfrentar a "
                "sua Guilda, solta uma das mãos."
            ),
            room=(
                "Vocês param na entrada do salão. Lá dentro, algo respira tão devagar que parece "
                "o vento. Ainda há tempo de apertar as correias e respirar. Quando o último do "
                "grupo chegar, ninguém mais vai esperar."
            ),
            combat=(
                "Pedra cai do teto a cada golpe, e os cabos gritam. O Sustentador luta com um "
                "braço só, porque o outro ainda segura a montanha."
            ),
            defeat=(
                "O chão falta, e os cabos os apanham no meio da queda. Vocês acordam na trilha de "
                "baixo, doloridos e vivos. Lá em cima, a montanha continua exatamente onde sempre "
                "esteve."
            ),
            crowd_found=(
                (
                    "A Expedição da Guilda {guild} seguiu os cabos de {route} até o salão onde "
                    "todos se encontram. "
                    "{boss} abre os olhos e solta uma das mãos.\n\n"
                    "Os expedicionários entram quase sem tocar o chão. Há poeira da subida nos "
                    "ombros, cordas gastas na cintura e medo de qualquer ruído."
                ),
                (
                    "No fim de {route}, a Expedição da Guilda {guild} descobre que não era uma "
                    "coluna o que "
                    "segurava a montanha. {boss} se move, e todo o teto reclama.\n\n"
                    "Os joelhos ardem da subida. Os expedicionários cruzam a entrada um passo "
                    "por vez, escudos baixos e armas presas para não cantarem cedo demais."
                ),
                (
                    "Os cabos param de cantar quando a Expedição da Guilda {guild} chega ao fim "
                    "de {route}. Sob o "
                    "peso da pedra, {boss} encara quem ousou ir tão longe.\n\n"
                    "O vento empurra os expedicionários para dentro. Mãos esfoladas, respiração "
                    "curta e nenhum olhar para o abismo que ficou atrás."
                ),
            ),
            crowd_won=(
                "{boss} caiu, e a montanha continua de pé. A Guilda {guild} desceu de {route} com "
                "a poeira dos Altos nos ombros e a história para contar."
            ),
            crowd_lost=(
                "A Guilda {guild} chegou ao fim de {route}, mas não passou dele. Nos Altos, "
                "{boss} voltou a segurar os cabos com as duas mãos."
            ),
        ),
    ),
)
