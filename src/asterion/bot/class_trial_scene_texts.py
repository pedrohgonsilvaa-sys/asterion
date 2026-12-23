"""Cenas das Provações de Classe que mudam por Classe e etapa."""

WON = {
    "sentinela": {
        1: (
            (
                "O ombro largo do eco afunda, e o vulto inteiro desaba como um muro velho. A "
                "terra ainda treme sob as suas botas quando Vael bate o bastão no chão, uma vez."
            ),
            (
                "— O golpe veio inteiro, e você continuou no lugar. O próximo não vai querer "
                "derrubar você: vai se esconder atrás de uma casca. Guarde o fôlego e pense em "
                "como se abre o que está fechado."
            ),
        ),
        2: (
            (
                "As placas se soltam uma a uma e batem no chão com um som surdo. Antes de tocar a "
                "terra, já são cinza. Vael gira o bastão devagar e o apoia atravessado nos ombros."
            ),
            (
                "— Você abriu o que parecia não ter fresta. Agora vem a conta inteira: aguentar e "
                "devolver na mesma luta. Sacuda o braço da guarda antes de entrar."
            ),
        ),
    },
    "errante": {
        1: (
            (
                "O vulto esguio ainda dá dois passos antes de perceber que caiu. Um rastro escuro "
                "fica riscado junto à linha, e o vento o apaga aos poucos. Vael acompanha o "
                "rastro com os olhos."
            ),
            (
                "— Você feriu e soube deixar o corte trabalhar. O próximo não espera sangrar: ele "
                "avisa onde vai bater. Aprenda a não estar lá."
            ),
        ),
        2: (
            (
                "O último golpe do eco corta apenas ar e o leva junto, desfazendo braço, arma e "
                "tronco num redemoinho de cinza. Vael assobia baixo, entre os dentes."
            ),
            (
                "— Bonito de ver: ele bateu onde você já não estava. O que vem agora não abre a "
                "porta de graça. Vai ter que olhar muito antes de entrar."
            ),
        ),
    },
    "vigia": {
        1: (
            (
                "O contorno trêmulo se firma por um instante e então se esfarela no ar. A poeira "
                "baixa, e o outro lado do círculo fica limpo. Vael estreita os olhos para o ponto "
                "exato onde o eco caiu."
            ),
            (
                "— Você viu primeiro e atirou depois. O próximo não vai fugir do seu olho: vai "
                "se cobrir, camada sobre camada. Conte cada uma antes de sonhar com o que há "
                "embaixo."
            ),
        ),
        2: (
            (
                "A última casca racha de cima a baixo e não sobra nada para segurar o resto. Os "
                "estalos param de uma vez. No silêncio, ouve-se Vael soltar o ar."
            ),
            (
                "— Não ficou proteção de pé, e era isso que eu queria. O último troca de guarda "
                "quando bem entende. Descanse a mão da corda, porque vai precisar dela firme."
            ),
        ),
    },
    "tecelao": {
        1: (
            (
                "O eco maior se consome de dentro para fora, e as manifestações menores murcham "
                "junto dele. Um cheiro de brasa fica preso no círculo. Vael abana a fumaça com a "
                "mão aberta."
            ),
            (
                "— Havia muita coisa se mexendo, e o fogo foi aonde devia. Na próxima não há um "
                "centro para escolher. São várias pontas, e o rasgo precisa pegar mais de uma."
            ),
        ),
        2: (
            (
                "Os três ecos menores se desfiam ao mesmo tempo, como pano puído puxado pela "
                "barra. A cinza cai em linhas cruzadas sobre a terra. Vael as observa antes de "
                "apagá-las com o bastão."
            ),
            (
                "— Você tratou vários como uma coisa só, e deu certo. Agora é um eco apenas, mas "
                "ele cobra variedade e cuidado. Não repita o gesto só porque funcionou."
            ),
        ),
    },
    "oraculo": {
        1: (
            (
                "A mão do eco se abre sem força, e a cinza escorre entre os dedos até não sobrar "
                "braço. O rosto sem feições é o último a sumir. Vael inclina a cabeça, como quem "
                "ouve algo ao longe."
            ),
            (
                "— Você mexeu no golpe antes que ele existisse por inteiro. O próximo ensaia o "
                "que vai fazer e conta que você só assista. Não assista."
            ),
        ),
        2: (
            (
                "O braço erguido do eco se desmancha no alto, e a poeira parada no ar volta a "
                "cair de uma vez. O círculo parece respirar. Vael acena com o queixo, devagar."
            ),
            (
                "— O aviso veio e encontrou resposta. No último você vai ter duas coisas nas mãos, "
                "a ferida e a própria pele. Nenhuma das duas pode ficar para depois."
            ),
        ),
    },
    "luminar": {
        1: (
            (
                "O eco se apaga diante do vulto aliado, que ainda está de joelhos, mas inteiro. A "
                "figura de cinza ergue a cabeça para você e se desfaz em paz. Vael tira o capuz "
                "por um momento."
            ),
            (
                "— Ele continuou de pé porque você não olhou só para o inimigo. O próximo se "
                "remenda enquanto apanha. Vai ter que decidir a hora da sentença."
            ),
        ),
        2: (
            (
                "As rachaduras se alargam e não voltam a se fechar. O eco se parte em pedaços que "
                "perdem o brilho antes de tocar o chão. Vael cutuca um deles com a ponta do "
                "bastão."
            ),
            (
                "— Você cortou o remendo na hora certa. O último atinge mais de um de uma vez, e "
                "a escolha do que vem primeiro será sua. Respire antes que ela chegue."
            ),
        ),
    },
}

DEFEAT = {
    "sentinela": {
        1: (
            (
                "O golpe pesado encontra o seu peito, e o céu troca de lugar com a terra. Quando "
                "o ouvido para de zunir, Vael já está de cócoras ao seu lado."
            ),
            (
                "— Ele avisou, e o seu corpo não escutou. Só esta etapa recomeça: quando o braço "
                "dele recuar, firme os pés antes de pensar em bater."
            ),
        ),
        2: (
            (
                "O braço pesa e a guarda cede, enquanto as placas do eco seguem sem um arranhão. "
                "Você cai de joelhos na terra riscada. O bastão de Vael bate duas vezes num cepo."
            ),
            (
                "— Casca não se vence na teimosia. A primeira etapa continua vencida, e você "
                "repete esta: desfaça o apoio dele e acerte logo em seguida."
            ),
        ),
        3: (
            (
                "A guarda se abre um palmo, e é por ali que o eco entra. Visto do chão, o mundo "
                "parece feito só de botas e poeira. Vael firma o bastão diante do seu rosto para "
                "você agarrar."
            ),
            (
                "— Faltou pouco, e pouco também derruba. As duas etapas vencidas ficam com você; "
                "volte nesta, receba o golpe e só então devolva."
            ),
        ),
    },
    "errante": {
        1: (
            (
                "O eco passa rente, e você só percebe o corte quando as pernas já não obedecem. "
                "A terra sobe devagar ao seu encontro. Vael estala a língua na beira do sulco."
            ),
            (
                "— Você quis terminar antes de começar. Só esta etapa recomeça, então abra a "
                "ferida e tenha calma enquanto ela trabalha."
            ),
        ),
        2: (
            (
                "A arma desce exatamente onde o risco na terra prometia. Você ainda está ali "
                "quando ela chega. Depois há apenas cinza no rosto e a sombra de Vael sobre os "
                "olhos."
            ),
            (
                "— O chão contou para onde o golpe ia. O primeiro eco continua vencido; neste, "
                "saia da linha quando ele anunciar e cobre depois."
            ),
        ),
        3: (
            (
                "Os cortes curtos se somam até não haver mais para onde recuar. O flanco do eco "
                "se abre tarde demais, já visto do chão. Vael espera a poeira assentar para "
                "falar."
            ),
            (
                "— A brecha existia, mas a pressa chegou antes dela. O que você venceu não volta "
                "atrás: entre de novo, aguente e olhe para o corpo dele."
            ),
        ),
    },
    "vigia": {
        1: (
            (
                "O vulto some na poeira e reaparece perto demais. O tranco arranca o ar do seu "
                "peito e deixa a luz baixa girando. Vael caminha até você sem pressa alguma."
            ),
            (
                "— Você atirou em sombra e a presa agradeceu. Só esta etapa recomeça, e ela "
                "começa pelos olhos: marque antes de soltar a corda."
            ),
        ),
        2: (
            (
                "As cascas ainda estalam, inteiras o bastante, quando o seu joelho toca a terra. "
                "O eco não se apressa, protegido como está. O veterano interrompe a cena com uma "
                "pancada seca do bastão no chão."
            ),
            (
                "— Você mirou no que estava embaixo antes de limpar o caminho. A primeira etapa "
                "segue vencida; volte e derrube as proteções, uma por uma."
            ),
        ),
        3: (
            (
                "A corda range uma última vez, sem disparo que responda. O eco abre o peito, "
                "fecha e avança, e o círculo escurece de baixo para cima. Vael segura o seu "
                "ombro até a vista voltar."
            ),
            (
                "— Mão apressada não enxerga o momento. O que ficou para trás continua vencido: "
                "neste eco, abra o olho e espere que ele se exponha."
            ),
        ),
    },
    "tecelao": {
        1: (
            (
                "As manifestações menores se enroscam nos seus tornozelos enquanto o eco maior "
                "desce sobre você. O cheiro de lenha velha enche a boca. Vael espanta a cinza com "
                "o pé e se agacha."
            ),
            (
                "— Você gastou o olhar com o que fazia barulho. Só esta etapa recomeça, e o fogo "
                "precisa procurar o centro."
            ),
        ),
        2: (
            (
                "Os passos vêm de três lados e se fecham sobre você ao mesmo tempo. O círculo "
                "vira um borrão cinzento. Quando clareia, o bastão de Vael está fincado junto à "
                "sua mão."
            ),
            (
                "— Um por um, eles cobram mais do que você tem. O primeiro eco continua vencido; "
                "aqui, espere dois se juntarem e rasgue de uma vez."
            ),
        ),
        3: (
            (
                "Um cordão de cinza estica, zune e arrebenta contra o seu peito. A trama que você "
                "armava se solta fio por fio. Vael enrola o pano no punho e lhe oferece a mão."
            ),
            (
                "— Tecer sem se cobrir é fazer roupa para o outro. As duas etapas ficam com você: "
                "nesta, alterne os gestos e guarde o véu para o golpe."
            ),
        ),
    },
    "oraculo": {
        1: (
            (
                "Os dedos do eco terminam de se fechar, e o golpe chega com todo o peso que "
                "tinha. A cinza range perto do seu ouvido. Vael pousa o bastão na terra, ao lado "
                "da sua cabeça."
            ),
            (
                "— Aquela mão desceu inteira porque você deixou. Só esta etapa recomeça, e desta "
                "vez enfraqueça o golpe antes de o receber."
            ),
        ),
        2: (
            (
                "O braço se alonga, a poeira para, e você fica olhando até o fim. O fim vem de "
                "cima. Ao abrir os olhos, há o rosto cansado de Vael contra o céu."
            ),
            (
                "— Você viu tudo e não fez nada com o que viu. O primeiro eco continua vencido; "
                "neste, responda assim que ele anunciar."
            ),
        ),
        3: (
            (
                "A abertura aparece, você avança, e o golpe seguinte pega o seu corpo sem "
                "defesa. O chão chega frio e duro. Vael risca um traço curto na terra, diante "
                "dos seus olhos."
            ),
            (
                "— Este traço é onde você parou de olhar para a frente. O que já venceu não se "
                "apaga: volte, fira na abertura e guarde atenção para o aviso."
            ),
        ),
    },
    "luminar": {
        1: (
            (
                "O vulto aliado tomba primeiro, e o eco se volta para você sem pressa. A luz das "
                "suas mãos vacila e some. Vael ergue você pelo colarinho até os pés acharem o "
                "chão."
            ),
            (
                "— Quem estava ao seu lado esperou demais. Só esta etapa recomeça: proteja ou "
                "devolva o fôlego antes que o golpe chegue."
            ),
        ),
        2: (
            (
                "As bordas rachadas se fecham diante dos seus olhos, e o eco se levanta como se "
                "nada tivesse acontecido. As suas forças não voltam do mesmo jeito. Vael balança "
                "a cabeça na beira do círculo."
            ),
            (
                "— Ferida que fecha precisa ser julgada antes. A primeira etapa continua vencida; "
                "aqui, fique de olho na cinza que volta ao lugar."
            ),
        ),
        3: (
            (
                "O segundo impacto chega antes da sua resposta, e as duas figuras caem quase "
                "juntas. O brilho do círculo se apaga rente à terra. Vael fica em silêncio por "
                "um bom tempo antes de estender o bastão."
            ),
            (
                "— Demorar a escolher também é uma escolha, e das piores. As duas etapas seguem "
                "vencidas: nesta, decida depressa quem precisa de quê."
            ),
        ),
    },
}

RESUME = {
    "sentinela": {
        1: (
            (
                "Vael está no centro do pátio, socando a terra batida com a base do bastão. Ao "
                "ouvir os seus passos, sai do círculo e bate o pó das botas."
            ),
            (
                "— Voltou para apanhar direito, pelo visto. Falta a primeira etapa, e o eco de "
                "ombros largos não perdeu a paciência. Venha com os pés firmes."
            ),
        ),
        2: (
            (
                "O sulco foi riscado de novo, mais fundo, e um cheiro de metal frio sobe lá de "
                "dentro. Vael mastiga um talo seco encostado num poste. Ele ergue dois dedos em "
                "saudação."
            ),
            (
                "— A primeira ficou para trás. Falta a segunda etapa, e aquela casca continua "
                "sem um arranhão. Entre quando souber onde vai quebrar o apoio."
            ),
        ),
        3: (
            (
                "O sol baixo estica a sombra do bastão através do círculo. Vael, de pé há sabe-se "
                "lá quanto tempo, não troca o peso de perna ao ver você."
            ),
            (
                "— Duas vencidas, e nenhuma se perdeu no caminho. Falta a terceira etapa: "
                "guardar e responder. Não entre pensando só na metade que gosta mais."
            ),
        ),
    },
    "errante": {
        1: (
            (
                "Vael atira pedrinhas para dentro do círculo, e a cinza se encolhe a cada uma. "
                "Sem olhar, ele diz que reconheceu o seu passo de longe."
            ),
            (
                "— Sumiu e voltou sem fazer alarde, como convém. Falta a primeira etapa, e o "
                "vulto magro segue rondando a linha. Leve a lâmina e a calma."
            ),
        ),
        2: (
            (
                "O risco do calcanhar ainda está na terra, meio coberto de folhas secas. Vael "
                "afia uma faca curta numa pedra e a guarda quando você se aproxima."
            ),
            (
                "— O primeiro corte já está no seu nome. Falta a segunda etapa, e ele continua "
                "batendo onde avisa. A questão é onde você vai estar."
            ),
        ),
        3: (
            (
                "A noite começa a descer sobre o pátio, e o círculo parece menor. Vael acende um "
                "toco de vela num cepo e protege a chama com a mão."
            ),
            (
                "— Você passou por dois sem perder o que ganhou. Falta a terceira etapa, a da "
                "brecha. Quem chega com pressa não a encontra."
            ),
        ),
    },
    "vigia": {
        1: (
            (
                "O vento atravessa o pátio e desmancha a borda do sulco. Vael refaz a linha com "
                "a ponta do bastão, agachado, e só então olha para você."
            ),
            (
                "— Demorou, mas os seus olhos ainda servem, imagino. Falta a primeira etapa, e o "
                "eco não parou de tremer na poeira. Ache-o antes de puxar a corda."
            ),
        ),
        2: (
            (
                "De dentro do círculo vêm estalos secos, espaçados, como lenha esfriando. Vael "
                "remenda uma correia de couro sentado no chão e a corta com os dentes."
            ),
            (
                "— Marcar você já sabe, e isso fica. Falta a segunda etapa, e as cascas se "
                "ajeitaram enquanto você esteve fora. Venha contando cada uma."
            ),
        ),
        3: (
            (
                "Uma névoa rala cobre o pátio e apaga os postes mais distantes. Vael é primeiro "
                "um contorno, depois um homem apoiado num bastão."
            ),
            (
                "— Duas etapas guardadas, sem desconto. Falta a terceira etapa: o momento do "
                "tiro. Ele não se anuncia para quem chega olhando para o chão."
            ),
        ),
    },
    "tecelao": {
        1: (
            (
                "Fios de cinza sobem do sulco e tornam a cair, sem vento que explique. Vael os "
                "corta no ar com o bastão, distraído, até notar a sua chegada."
            ),
            (
                "— Eles ficaram se enroscando à sua espera. Falta a primeira etapa, com um centro "
                "e muita sobra em volta. Saiba qual é qual antes de acender."
            ),
        ),
        2: (
            (
                "Pegadas miúdas marcam todo o interior do círculo, umas sobre as outras. Vael "
                "tenta contá-las com o bastão, desiste e resmunga."
            ),
            (
                "— O fogo você já pôs no lugar certo. Falta a segunda etapa, e os pequenos não "
                "sossegaram um instante. Pense em juntar, não em perseguir."
            ),
        ),
        3: (
            (
                "Um zumbido baixo, de corda esticada, enche o pátio vazio. Vael está com um pano "
                "enrolado nas orelhas e o retira quando vê você."
            ),
            (
                "— As duas primeiras continuam suas. Falta a terceira etapa, e ele passou o tempo "
                "apertando os próprios cordões. Entre com a cabeça desembaraçada."
            ),
        ),
    },
    "oraculo": {
        1: (
            (
                "Vael traça riscos curtos na terra, do lado de fora do círculo, como quem conta "
                "os dias. Apaga o último com a bota quando você para diante dele."
            ),
            (
                "— Achei que viria, mas não me pergunte como. Falta a primeira etapa, e a mão do "
                "eco segue fechando devagar. Chegue antes dela."
            ),
        ),
        2: (
            (
                "A poeira acima do sulco está imóvel, apesar do vento no resto do pátio. Vael "
                "atira um punhado de terra ali dentro e observa onde ela para."
            ),
            (
                "— O sinal você já mostrou que sabe pôr. Falta a segunda etapa, e o ensaio dele "
                "continua igual. Desta vez, aja no fim do ensaio."
            ),
        ),
        3: (
            (
                "O céu escurece sem chuva, e o círculo é a única coisa que ainda se distingue no "
                "chão. Vael fala antes mesmo de se virar para você."
            ),
            (
                "— Duas respostas certas continuam contando. Falta a terceira etapa, a que pede "
                "ferir e se preservar. Não escolha um lado só."
            ),
        ),
    },
    "luminar": {
        1: (
            (
                "Vael estende um manto velho sobre um banco, perto do sulco, e o alisa com a mão. "
                "Dentro do círculo, a cinza já desenha duas silhuetas."
            ),
            (
                "— Há alguém ali dentro que ficou esperando por você. Falta a primeira etapa, e o "
                "vulto ferido não vai aguentar sem ajuda. Entre com a luz à mão."
            ),
        ),
        2: (
            (
                "Um estalido úmido vem do centro do círculo, repetido, paciente. Vael aquece as "
                "mãos num braseiro baixo e aponta para lá com o queixo."
            ),
            (
                "— Sustentar você sustentou, e isso está guardado. Falta a segunda etapa, e "
                "aquele ali se remendou inteiro enquanto isso. Chegue com a sentença afiada."
            ),
        ),
        3: (
            (
                "A primeira estrela aparece sobre o pátio, e o sulco guarda um resto de brilho "
                "pálido. Vael se levanta com esforço, usando o bastão."
            ),
            (
                "— Dois ecos já não voltam para cobrar. Falta a terceira etapa, onde você terá "
                "mais de uma vida para cuidar. Entre sem a resposta decorada."
            ),
        ),
    },
}

STALLED_NARRATION = {
    "sentinela": {
        1: (
            "O vulto largo desaba sem ter testado a sua guarda. A cinza se arrasta de volta ao "
            "centro e torna a erguer os ombros, pesada. Vael cruza os braços."
        ),
        2: (
            "O eco cai com as placas ainda encaixadas umas nas outras. Elas rangem no chão, "
            "arrastam-se e voltam a subir, fechadas como antes. Vael esfrega o queixo, sem "
            "sorrir."
        ),
        3: (
            "O eco tomba, mas o círculo não o solta. Os ombros se refazem primeiro, depois a "
            "postura, atenta à sua guarda. Vael bate o bastão no chão e não diz nada ainda."
        ),
    },
    "errante": {
        1: (
            "O vulto esguio se desfaz sem deixar rastro na linha. Logo a cinza recomeça a "
            "rondar, leve, como se zombasse do corte que faltou. Vael acompanha a volta com os "
            "olhos."
        ),
        2: (
            "O eco cai ainda com a arma na mão. No mesmo lugar, o calcanhar de cinza reaparece e "
            "torna a riscar a terra. Vael aponta o risco com o bastão."
        ),
        3: (
            "A queda é rápida, rápida demais. A poeira gira fechada, e dela sai de novo o eco, "
            "cortando curto e escondendo o flanco. Vael solta um suspiro pelo nariz."
        ),
    },
    "vigia": {
        1: (
            "O contorno se quebra sem nunca ter sido fixado. A poeira treme do outro lado do "
            "círculo e o devolve, ainda mais difícil de firmar com os olhos. Vael coça a barba."
        ),
        2: (
            "O eco despenca vestido nas próprias cascas. Elas se chocam, se procuram e tornam a "
            "se sobrepor, uma a uma. Vael conta em silêncio, mexendo os lábios."
        ),
        3: (
            "O vulto cai num instante qualquer, que não era o seu. A cinza se levanta outra vez, "
            "fecha os braços e aguarda. Vael nem descruza as pernas."
        ),
    },
    "tecelao": {
        1: (
            "O ruído cessa, mas o centro nunca ardeu como devia. As manifestações menores se "
            "arrastam de volta e erguem entre elas o eco maior. Vael fareja o ar e torce o "
            "nariz."
        ),
        2: (
            "Os ecos menores caem um depois do outro, cada qual no seu canto. Do sulco brotam "
            "três de novo, com os mesmos passos fora de ritmo. Vael ergue dois dedos e espera."
        ),
        3: (
            "Os cordões afrouxam, mas não arrebentam. Em seguida tornam a se trançar no meio do "
            "círculo, esticados, zunindo mais fino. Vael balança a cabeça de um lado a outro."
        ),
    },
    "oraculo": {
        1: (
            "O eco cai sem que o peso tenha saído da mão dele. A cinza torna a se juntar, baixa "
            "a cabeça e recomeça a fechar os dedos. Vael mostra o próprio punho, em silêncio."
        ),
        2: (
            "O vulto se desmancha antes que o aviso receba resposta. No centro, a poeira volta a "
            "parar no ar, e um braço novo começa o mesmo ensaio. Vael tamborila no bastão."
        ),
        3: (
            "O eco tomba com metade da lição por aprender. A cinza recua, avança e se recompõe "
            "no mesmo vaivém de antes. Vael olha para você e depois para o centro."
        ),
    },
    "luminar": {
        1: (
            "O inimigo cai, mas o vulto aliado continua curvado, sem alívio algum. As duas "
            "figuras se desfazem e tornam a se erguer nos mesmos lugares. Vael aponta a que "
            "está ferida."
        ),
        2: (
            "O eco desaba, e as rachaduras se fecham mesmo no chão. Inteiro outra vez, ele se "
            "põe de pé no centro do sulco. Vael passa o polegar por uma fenda do bastão."
        ),
        3: (
            "O eco se apaga sem que a escolha tenha sido feita. A cinza refaz as duas figuras, "
            "lado a lado, e a investida larga volta a se armar. Vael aguarda, imóvel."
        ),
    },
}

MISSING_ARTS_NARRATION = {
    "sentinela": {
        1: (
            "Você dá um passo, e Vael empurra o seu ombro com dois dedos. O corpo balança mais "
            "do que devia. Ele olha para os seus pés e depois para as mãos, e barra o caminho."
        ),
        2: (
            "Vael segura a borda do seu equipamento antes que você cruze a linha. Faz você "
            "repetir o movimento no ar e franze a testa: com esses gestos, casca nenhuma se abre."
        ),
        3: (
            "O bastão sobe de repente na direção do seu rosto e para a um palmo. O seu braço "
            "responde pela metade. Vael baixa a madeira e se planta entre você e o círculo."
        ),
    },
    "errante": {
        1: (
            "Vael observa você empunhar a lâmina e estala a língua. Com a ponta do bastão, "
            "afasta o seu pulso para o lado e não deixa a sua bota passar do sulco."
        ),
        2: (
            "Antes da linha, Vael atira uma pedrinha aos seus pés e vê para onde você pisa. O "
            "passo sai pesado, sem saída. Ele estende o braço e fecha a entrada."
        ),
        3: (
            "Vael circula você uma vez, lendo os ombros e os dedos. Falta alguma coisa no jeito "
            "de esperar e de atacar. Ele para diante do círculo e não sai dali."
        ),
    },
    "vigia": {
        1: (
            "Vael manda você mirar num prego fincado num poste distante. Os seus dedos procuram "
            "um gesto que não vem, e o bastão dele se atravessa na sua frente."
        ),
        2: (
            "O veterano examina a forma como você arma o braço. Balança a cabeça, encosta o "
            "bastão na sua cintura e faz você recuar um passo do sulco."
        ),
        3: (
            "Vael se põe atrás de você e acompanha a sua respiração enquanto a mão sobe. Nela "
            "falta o que o momento exige. Ele contorna e tampa a passagem."
        ),
    },
    "tecelao": {
        1: (
            "Vael segura o seu pulso no ar, antes da linha, e vira a palma para cima. Os dedos "
            "não sabem por onde começar. Ele não solta até você parar."
        ),
        2: (
            "Uma rajada leva cinza até os seus pés, e o seu gesto sai curto, voltado para um "
            "ponto só. Vael finca o bastão na terra, bem no seu caminho."
        ),
        3: (
            "O veterano pede que você mexa os dedos como faria lá dentro. A sequência tropeça e "
            "se repete. Ele fecha a mão sobre a sua e impede o passo."
        ),
    },
    "oraculo": {
        1: (
            "Vael olha para as suas mãos antes mesmo de você chegar à linha. Toca um dedo, "
            "depois outro, e não encontra o que procura. O bastão desce como uma tranca."
        ),
        2: (
            "Sem aviso, Vael ergue a mão aberta como se fosse bater. Os seus braços demoram e "
            "param no meio. Ele recolhe a mão e ocupa a entrada do círculo."
        ),
        3: (
            "Vael pede que você feche os olhos e mostre o que faria em seguida. O movimento fica "
            "pela metade. Quando você os abre, o bastão está atravessado no caminho."
        ),
    },
    "luminar": {
        1: (
            "Vael finge mancar e se apoia no seu braço, à beira do sulco. As suas mãos hesitam "
            "sem saber o que oferecer. Ele se endireita e barra a entrada."
        ),
        2: (
            "O veterano arranha a terra com o bastão e alisa o risco com o pé, depressa. Pede "
            "que você responda ao gesto e não gosta do que vê. A passagem fica fechada."
        ),
        3: (
            "Vael aponta para si e depois para o centro, alternando cada vez mais rápido. Os "
            "seus dedos não acompanham. Ele baixa o bastão diante do seu peito."
        ),
    },
}

ARTS_READY = {
    "sentinela": {
        1: (
            (
                "Vael chuta os seus calcanhares até a base ficar larga e ajeita o seu cotovelo. "
                "Depois empurra o seu peito com força. Desta vez, o corpo não sai do lugar."
            ),
            (
                "— Agora há raiz nesses pés. Os seus gestos estão em ordem para o que vem. Entre "
                "e deixe que ele bata primeiro."
            ),
        ),
        2: (
            (
                "O veterano faz você repetir o mesmo movimento contra o poste, até a madeira "
                "responder com um estalo. Ele confere a lasca aberta e grunhe."
            ),
            (
                "— Assim uma casca se abre. Está tudo nas suas mãos agora, na ordem que precisa. "
                "O círculo é seu."
            ),
        ),
        3: (
            (
                "Vael ataca devagar, uma, duas, várias vezes, corrigindo o seu braço no meio de "
                "cada uma. Na última, baixa o bastão sem comentar."
            ),
            (
                "— Guarda e resposta, as duas no lugar. Não falta nada do que se leva para lá "
                "dentro. Falta só você atravessar a linha."
            ),
        ),
    },
    "errante": {
        1: (
            (
                "Vael gira o seu pulso, corrige o ângulo da lâmina e risca no ar o caminho do "
                "corte. Você repete até o movimento sair sem ruído."
            ),
            (
                "— Essa mão agora sabe o que começa. Está tudo arrumado para o primeiro eco. Não "
                "me faça repetir a lição lá de fora."
            ),
        ),
        2: (
            (
                "Os dois andam em círculo, fora do sulco, enquanto Vael tenta pisar no seu pé. "
                "Quando ele erra pela terceira vez, para e acena."
            ),
            (
                "— Melhor: o seu corpo já acha a saída. Os gestos estão onde devem estar. Vá e "
                "deixe o aço dele procurar você."
            ),
        ),
        3: (
            (
                "Vael fecha a própria guarda e manda você esperar. A cada vez que ela se abre, "
                "ele ajusta a sua mão, até o gesto sair no tempo."
            ),
            (
                "— Agora você tem com que esperar e com que entrar. Está tudo preparado. A "
                "paciência, essa eu não posso pôr na sua mão."
            ),
        ),
    },
    "vigia": {
        1: (
            (
                "Vael pousa uma pinha sobre o poste e endireita o seu ombro com a palma. Você "
                "refaz o gesto até o olhar e a mão chegarem juntos ao alvo."
            ),
            (
                "— Pronto, olho e mão conversando. Não falta nenhum gesto para o primeiro eco. "
                "Pode entrar quando quiser."
            ),
        ),
        2: (
            (
                "O veterano empilha cascas de árvore num cepo e manda você tirá-las na "
                "imaginação, uma a uma. Corrige os seus dedos até a sequência correr."
            ),
            (
                "— A mão já não se perde no meio do serviço. Está tudo acertado para aquela "
                "couraça. O resto é não deixar nada de pé."
            ),
        ),
        3: (
            (
                "Vael deixa cair pedrinhas sem avisar e ajusta o seu braço entre uma e outra. "
                "Pouco a pouco, o gesto para de se adiantar."
            ),
            (
                "— Está tudo em ordem, da corda ao olhar. O momento certo é com você. Entre em "
                "silêncio."
            ),
        ),
    },
    "tecelao": {
        1: (
            (
                "Vael conduz as suas mãos como quem ensina um nó, puxando um dedo e dobrando "
                "outro. Um calor curto passa entre elas e se aquieta."
            ),
            (
                "— Aí está: agora o gesto sai inteiro. Tudo o que o primeiro eco pede já está "
                "com você. Só não se distraia com o resto."
            ),
        ),
        2: (
            (
                "O veterano finca três gravetos na terra e move os seus braços em arco, várias "
                "vezes. Quando dois deles tremem juntos, ele solta você."
            ),
            (
                "— Essa largura serve. Os seus gestos estão arrumados para o que há lá dentro. "
                "Espere a hora de juntar."
            ),
        ),
        3: (
            (
                "Vael desembaraça um cordel enquanto dita o ritmo das suas mãos com o pé. Ao fim "
                "do cordel, a sequência já corre sem tropeço."
            ),
            (
                "— Cada fio no seu lugar, e nenhum sobrando. Está tudo preparado para a última "
                "trama. Entre sem puxar com força."
            ),
        ),
    },
    "oraculo": {
        1: (
            (
                "Vael encosta dois dedos na sua testa, depois no seu pulso, e reordena a posição "
                "das suas mãos. O gesto passa a sair antes do pensamento."
            ),
            (
                "— Melhor assim: as mãos já sabem chegar primeiro. Não falta nada para este eco. "
                "Entre e observe a dele."
            ),
        ),
        2: (
            (
                "O veterano levanta o braço muitas vezes, em tempos diferentes, e corrige a sua "
                "resposta a cada uma. Por fim, os dois movimentos param juntos no ar."
            ),
            (
                "— Agora há o que fazer quando o aviso vier. Está tudo no lugar. Ver você já via."
            ),
        ),
        3: (
            (
                "Vael alterna um tapa lento e uma abertura de guarda, guiando a sua mão de um "
                "tempo ao outro. A passagem deixa de ter emenda."
            ),
            (
                "— Para ferir e para se guardar, os gestos estão aí. Nada mais me cabe arrumar. O "
                "que vem depois, você lê lá dentro."
            ),
        ),
    },
    "luminar": {
        1: (
            (
                "Vael senta num cepo, faz-se de ferido e guia as suas mãos até elas pararem no "
                "lugar certo. Uma luz morna pisca entre os seus dedos."
            ),
            (
                "— Essas mãos já servem a quem está ao lado. Está tudo preparado. Lembre que há "
                "mais alguém lá dentro."
            ),
        ),
        2: (
            (
                "O veterano risca fendas na terra e as apaga com o pé, cada vez mais depressa. "
                "Ele corrige o seu gesto até chegar antes da bota."
            ),
            (
                "— Desta vez você chega antes do remendo. Os gestos estão em ordem. Entre e não "
                "dê tempo à ferida."
            ),
        ),
        3: (
            (
                "Vael anda de um lado para outro, pedindo coisas diferentes, e ajeita os seus "
                "dedos a cada pedido. Quando cessa, as suas mãos já vão sem hesitar."
            ),
            (
                "— Tem com que cuidar e com que castigar. Está tudo no lugar, e a ordem é "
                "decisão sua. O círculo espera."
            ),
        ),
    },
}

TARGET_NARRATION = {
    "sentinela": {
        1: "O eco de ombros largos espera, de pés plantados. Escolha o alvo antes de se mover.",
        2: "As placas rangem e viram na sua direção. Aponte onde vai cair o próximo gesto.",
        3: "O eco mede a sua guarda e não desvia o rosto. Firme os olhos no alvo.",
    },
    "errante": {
        1: "O vulto esguio ronda a linha, sem parar. Escolha o alvo antes que ele passe.",
        2: "O calcanhar do eco gira na terra. Fixe o alvo e decida o seu próximo passo.",
        3: "A poeira sobe entre um corte e outro. Aponte o alvo por entre ela.",
    },
    "vigia": {
        1: "O contorno treme na luz baixa. Escolha com os olhos onde o gesto vai chegar.",
        2: "Cascas estalam do outro lado do círculo. Defina o alvo da sua mira.",
        3: "A corda range no silêncio do círculo. Escolha o alvo e segure a respiração.",
    },
    "tecelao": {
        1: "Um vulto maior no centro, sombras menores ao redor. Escolha qual vai receber o fogo.",
        2: "Três ecos pisam fora de ritmo, por todos os lados. Escolha em qual começar.",
        3: "Os cordões se apertam e zunem. Aponte o alvo do próximo fio.",
    },
    "oraculo": {
        1: "Os dedos de cinza se fecham devagar. Escolha onde pousar o seu gesto.",
        2: "A poeira hesita no ar, à espera. Fixe o alvo antes que o braço desça.",
        3: "O eco avança e recua no mesmo vaivém. Escolha o alvo do que você já prevê.",
    },
    "luminar": {
        1: "Um vulto falha ao seu lado, outro avança à frente. Escolha quem recebe o seu gesto.",
        2: "A cinza corre pelas rachaduras. Aponte o alvo antes que as bordas se fechem.",
        3: "Aliado e inimigo dividem a mesma poeira. Escolha onde a sua luz vai cair.",
    },
}

COMPLETED = {
    "sentinela": (
        (
            "Vael entra no círculo e empurra o seu ombro com a mão inteira, sem aviso. Você não "
            "cede. Ele assente, apaga o sulco com a bota, e os sons do Refúgio voltam."
        ),
        (
            "— Suportou, abriu e respondeu. Agora a guarda pode tomar dois rumos, e nenhum "
            "desfaz o que você aprendeu aqui. Sente e escute os dois antes de escolher."
        ),
    ),
    "errante": (
        (
            "O vento leva o que resta de cinza antes que Vael toque no sulco. Ele desmancha a "
            "linha com um arrasto longo do pé e joga para você um pano limpo para a lâmina."
        ),
        (
            "— Feriu, saiu da linha e esperou a brecha. Daqui o seu caminho se bifurca, e cada "
            "lado corta de um jeito. Ouça os dois sem pressa."
        ),
    ),
    "vigia": (
        (
            "Vael apanha um punhado da cinza, sopra e acompanha o pó até ele sumir. Só então "
            "varre o círculo com o bastão. Ao longe, alguém volta a martelar, e o pátio desperta."
        ),
        (
            "— Marcou, despiu a presa e soube o momento. Há duas trilhas para um olho como o "
            "seu. Conheça ambas antes de pôr o pé numa."
        ),
    ),
    "tecelao": (
        (
            "Os últimos fios de cinza se soltam e pousam na terra sem peso. Vael os varre para "
            "fora do círculo e desfaz a linha. O ar perde o cheiro de queimado."
        ),
        (
            "— Acendeu, rompeu e entrelaçou. A Trama agora se abre em dois caminhos, e eles não "
            "puxam para o mesmo lado. Escute cada um até o fim."
        ),
    ),
    "oraculo": (
        (
            "Vael olha por um longo momento para o centro vazio, como se esperasse um quarto eco "
            "que não vem. Depois apaga o sulco, e o vento do pátio volta a soprar."
        ),
        (
            "— Pesou a mão, ouviu o aviso e guardou um futuro para si. Adiante há dois caminhos "
            "para a sua classe. Nem eu sei qual você vai tomar, então ouça os dois."
        ),
    ),
    "luminar": (
        (
            "A figura aliada faz uma reverência curta antes de se desfazer em cinza clara. Vael "
            "a espera sumir por inteiro e só então fecha o sulco com a mão nua."
        ),
        (
            "— Sustentou, julgou e escolheu sob pressão. A sua luz pode seguir por dois "
            "caminhos diferentes. Ouça o que cada um pede antes de responder."
        ),
    ),
}
