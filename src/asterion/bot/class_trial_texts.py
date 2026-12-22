"""Textos aprovados das Provações de Classe (docs/auditoria_visual/MOLDES_PROVACOES.md)."""

INTRO_NARRATION = (
    "Vael arrasta a ponta do bastão pela terra batida até fechar um círculo largo. A cinza se "
    "assenta no sulco, e o ar lá dentro fica parado, como se esperasse por alguém. Sem pisar na "
    "linha, o veterano aponta o centro."
)
INTRO_SPEECH = (
    "— São três ecos, um de cada vez. Bater até ele cair não basta: cada um testa uma coisa que "
    "a sua classe precisa saber fazer. Observe o que ele faz antes de responder. Você entra em "
    "cada tentativa com a vida cheia e de bolsa fechada: nenhum consumível passa dessa linha. Se "
    "cair, repete só aquela etapa. Vença as três, e eu lhe mostro os dois caminhos da sua classe."
)
MISSING_ARTS_NARRATION = (
    "Antes que o seu pé cruze o sulco, o bastão de Vael desce atravessado diante do seu "
    "peito. Ele nem olha para a sua arma. Olha para as suas mãos, paradas no gesto errado."
)
MISSING_ARTS_SPEECH = (
    "— Espere. A lição que vai lá dentro não está nas suas mãos. Para os três ecos você vai "
    "precisar de algumas habilidades específicas. Diga que sim, e eu mesmo ajeito os seus gestos "
    "antes de você entrar."
)
ARTS_READY_NARRATION = (
    "Vael larga o bastão no chão, segura os seus pulsos e corrige um movimento de cada vez, "
    "sem pressa, até o corpo parar de estranhar."
)
ARTS_READY_SPEECH = (
    "— Pronto, está tudo no lugar. As suas mãos já sabem o que precisam saber. O resto você "
    "descobre lá dentro. O círculo espera."
)
STAGE_ORDINALS = {1: "primeira", 2: "segunda", 3: "terceira"}
TARGET_NARRATION = (
    "Os ecos se movem em volta de você, e a cinza acompanha cada passo. Fixe os olhos em um "
    "deles antes de soltar o golpe."
)
STAGE_WON_NARRATION = (
    "O eco perde a forma de baixo para cima e desaba em cinza fina. O sulco engole o pó sem um "
    "som. Vael desencosta o bastão do ombro e, por um momento, quase parece satisfeito."
)
STAGE_WON_SPEECH = (
    "— Essa você entendeu. Não foi força: foi fazer a coisa certa na hora certa. Respire e "
    "sacuda as mãos. O próximo eco cobra outra lição e não aceita a mesma resposta."
)
DEFEAT_NARRATION = (
    "A terra batida está fria contra o seu rosto, e o gosto de cinza demora a sair da boca. O "
    "eco já se desfez. Vael para na beira do sulco e estende a ponta do bastão para você se "
    "apoiar."
)
DEFEAT_SPEECH = (
    "— Levante. Cair aqui sai barato; na estrada, não. O que você já venceu continua vencido, e "
    "só esta etapa recomeça. Antes de entrar de novo, pense no momento em que perdeu o passo."
)
STALLED_NARRATION = (
    "O eco tomba e se desmancha, mas o sulco não se apaga. A cinza gira devagar rente à terra, "
    "volta a se juntar no centro e fica ali, esperando. Vael nem se move."
)
COMPLETED_NARRATION = (
    "Vael cruza a linha pela primeira vez. Passa a sola da bota sobre o sulco, de um lado a "
    "outro, até a terra ficar lisa. O ar volta a se mover, e os ruídos do Refúgio chegam outra "
    "vez."
)
COMPLETED_SPEECH = (
    "— Três ecos, três respostas. Já vi gente forte parar na primeira por não saber olhar. Você "
    "soube. Daqui em diante a sua classe se parte em dois caminhos. Ouça os dois antes de "
    "escolher."
)
RESUME_NARRATION = (
    "O círculo continua riscado na terra, com o sulco meio coberto de cinza trazida pelo vento. "
    "Sentado num cepo, Vael esfrega o bastão com um pano velho e só levanta os olhos quando a "
    "sua sombra o alcança."
)
RESUME_SPEECH = (
    "— Voltou. O círculo guardou o seu lugar, e o que você venceu não se perdeu. O eco da "
    "{stage} etapa ainda está aí dentro, esperando. Entre quando a cabeça estiver no lugar, "
    "não só os pés."
)

BEFORE_STAGE = {
    "sentinela": {
        1: (
            (
                "A primeira etapa começa. A cinza do sulco se ergue e toma a forma de um eco de "
                "ombros largos. Ele planta os pés, puxa o braço para trás devagar, e a terra "
                "range sob o peso."
            ),
            (
                "— O nome desta é Suportar. Repare no corpo dele: antes do golpe pesado, ele "
                "avisa. Quando o aviso vier, não tente ser mais rápido. Firme os pés e defenda, "
                "ou levante a Muralha Breve. Quero ver esse golpe morrer na sua guarda."
            ),
        ),
        2: (
            (
                "A segunda etapa começa. O eco se ergue coberto de placas opacas, sobrepostas "
                "como telhas velhas. Quando se move, o metal raspa no metal, e o som fica preso "
                "dentro do círculo."
            ),
            (
                "— Esta se chama Abrir a Guarda. Pode bater nessa casca até o braço pesar, que "
                "ela aguenta. Primeiro use Quebra-Postura e desfaça o apoio dele. Depois acerte, "
                "enquanto a guarda ainda estiver aberta. Se o golpe chegar tarde, não serve."
            ),
        ),
        3: (
            (
                "A terceira etapa começa. O eco se levanta mais inteiro que os anteriores e rola "
                "os ombros, como quem já conhece a sua guarda. Vael recua um passo e apoia as "
                "duas mãos no bastão."
            ),
            (
                "— Guardar e Revidar. É o nome da última e também o serviço. Receba um golpe "
                "dele na defesa, sem ceder terreno. Depois devolva com Impacto Resoluto. Quem só "
                "se cobre apenas adia a queda. Quero a defesa e a resposta."
            ),
        ),
    },
    "errante": {
        1: (
            (
                "A primeira etapa começa. A cinza se junta num vulto esguio, que anda rente à "
                "linha sem cruzá-la. Os pés quase não marcam a terra, e a cabeça acompanha cada "
                "movimento da sua lâmina."
            ),
            (
                "— Primeiro Corte. Um corte bem feito continua trabalhando depois que a mão já "
                "saiu. Use Ferida Profunda e não encerre a conversa cedo demais. Quero ver o "
                "sangramento ferir o eco ao menos uma vez."
            ),
        ),
        2: (
            (
                "A segunda etapa começa. O eco toma forma já de arma erguida. O peso passa para "
                "a perna de trás, e um risco fundo se abre na terra onde o calcanhar gira."
            ),
            (
                "— Passo entre Golpes. Ele vai anunciar o que pretende. Não dispute força com "
                "esse anúncio: responda com Passo Velado e saia do lugar onde o golpe vai cair. "
                "Depois ataque. Fugir do aço é metade. A outra metade é cobrar por ele."
            ),
        ),
        3: (
            (
                "A terceira etapa começa. O eco se move em cortes curtos e secos, sempre "
                "fechado. A poeira sobe a cada passada, e só de vez em quando um flanco fica à "
                "mostra."
            ),
            (
                "— A Brecha. Pressa aqui custa sangue. Aguente os cortes e olhe para o corpo "
                "dele, não para a lâmina. Quando o eco ficar Vulnerável, use Golpe Oportuno. Antes "
                "disso é só barulho. Depois disso, a porta já fechou."
            ),
        ),
    },
    "vigia": {
        1: (
            (
                "A primeira etapa começa. O eco surge do outro lado do círculo e não para "
                "quieto. A silhueta treme na luz baixa, e a cinza que solta embaralha o contorno."
            ),
            (
                "— Marcar. Primeiro os olhos, depois o disparo. Ponha a Marca da Presa nele, "
                "para não perder o alvo no meio da poeira. Com a marca no lugar, acerte. Marcar "
                "e errar o momento é só avisar a presa de que você está olhando."
            ),
        ),
        2: (
            (
                "A segunda etapa começa. O eco se ergue envolto em cascas de cinza endurecida, "
                "uma por cima da outra. Elas estalam quando ele respira e se ajustam para cobrir "
                "cada fresta."
            ),
            (
                "— Três Disparos. Ele se cobre em camadas e confia nelas. Não procure o coração "
                "antes da hora. Derrube cada proteção, até não sobrar nenhuma entre a sua mira e "
                "o que há embaixo. Uma que fique de pé, e o serviço não está feito."
            ),
        ),
        3: (
            (
                "A terceira etapa começa. O eco alterna o passo: ora se fecha atrás dos braços, "
                "ora dispara e deixa o peito descoberto. O círculo fica tão quieto que se ouve a "
                "corda ranger."
            ),
            (
                "— O Momento do Tiro. Ative o Olho da Vigília e tenha paciência. Quando o eco "
                "ficar Vulnerável, acerte com uma das suas Artes. Um disparo comum não basta, "
                "e uma "
                "Arte contra a guarda fechada também não. Olho aberto, alvo vulnerável, mão firme."
            ),
        ),
    },
    "tecelao": {
        1: (
            (
                "A primeira etapa começa. A cinza se divide: um eco maior toma o centro, e duas "
                "manifestações menores se arrastam ao lado. O ar cheira a lenha velha, mesmo sem "
                "fogo por perto."
            ),
            (
                "— Acender. Há três coisas se mexendo aí dentro, mas só uma é o centro delas. "
                "Encontre o eco principal e acerte nele a Chama Tecida. Fogo jogado no primeiro "
                "que se aproxima não ensina nada. Escolha antes de acender."
            ),
        ),
        2: (
            (
                "A segunda etapa começa. Três ecos menores brotam do sulco e se espalham pelo "
                "círculo. Os passos vêm de lados diferentes, secos e fora de ritmo, e a cinza "
                "não assenta."
            ),
            (
                "— Romper. São vários, então não os trate como um. Use a Ruptura da Trama de "
                "modo que um único uso alcance dois deles. Acertar um de cada vez derruba, mas "
                "não é o que estou pedindo. Quero ver dois sentirem o mesmo rasgo."
            ),
        ),
        3: (
            (
                "A terceira etapa começa. Um só eco se ergue, trançado em cordões de cinza que "
                "se apertam e se soltam. Quando ele reúne força, os cordões zunem como corda "
                "esticada."
            ),
            (
                "— Entrelaçar. Um fio puxa o outro: alterne Artes diferentes, até usar duas "
                "vezes uma Arte fortalecida pela Trama. E não se esqueça de si. Quando ele "
                "anunciar o golpe, receba com o Véu Entrelaçado e deixe o véu beber o impacto. "
                "Quero as duas coisas."
            ),
        ),
    },
    "oraculo": {
        1: (
            (
                "A primeira etapa começa. O eco se forma de cabeça baixa e levanta o rosto sem "
                "feições na sua direção. Os dedos se fecham um a um, e a cinza range entre eles."
            ),
            (
                "— O Sinal. Enfraqueça a mão antes que ela desça. Lance o Sinal Funesto sobre "
                "ele e depois aguente um golpe, com o sinal ainda pesando. Não basta marcar: "
                "quero que sinta no corpo a diferença que você fez."
            ),
        ),
        2: (
            (
                "A segunda etapa começa. O eco repete pequenos movimentos, como se ensaiasse o "
                "que vai fazer. Então um deles se alonga: o braço sobe, e a poeira ao redor para "
                "no ar."
            ),
            (
                "— Antes do Golpe. Você vê o aviso, e ver sem agir não serve de nada. Quando o "
                "golpe for anunciado, responda: Defender, Vislumbre ou Véu Premonitório. Escolha "
                "o que quiser entre os três, mas escolha antes que o braço desça."
            ),
        ),
        3: (
            (
                "A terceira etapa começa. O eco pressiona, recua e volta a pressionar. Depois de "
                "cada investida o corpo demora a se recompor, e por um instante a guarda fica "
                "aberta."
            ),
            (
                "— O Futuro Possível. Há hora de ferir e hora de se preservar. Quando o eco "
                "ficar Vulnerável, use Ruína Predita. Depois, no próximo golpe que ele anunciar, "
                "reaja. Quero as duas coisas na mesma luta. Quem só enxerga o ataque não "
                "enxergou o bastante."
            ),
        ),
    },
    "luminar": {
        1: (
            (
                "A primeira etapa começa. Dois vultos se erguem da cinza. Um fica do seu lado, "
                "curvado, com a respiração falhando. O outro, à frente, avança sobre ele sem "
                "pressa."
            ),
            (
                "— Sustentar. Esse ao seu lado precisa continuar de pé. Se estiver ferido, traga "
                "o fôlego de volta com Renovação. Ou cubra-o com Égide Solar antes do golpe, e "
                "deixe a proteção segurar o impacto. Uma luz que chega tarde não serve a ninguém."
            ),
        ),
        2: (
            (
                "A segunda etapa começa. O eco se ergue rachado, e das rachaduras sai uma cinza "
                "fina que tenta voltar ao lugar. Aos poucos as bordas se procuram, como carne "
                "fechando."
            ),
            (
                "— Julgar. Essa coisa sabe se remendar. Não espere que ela se recomponha para "
                "depois bater de novo. Use Julgamento antes que o eco se cure, para que a cura "
                "chegue enfraquecida. Leia o momento e corte o remendo na origem."
            ),
        ),
        3: (
            (
                "A terceira etapa começa. O eco se levanta alto, e o vulto aliado volta ao seu "
                "lado. A primeira investida vem larga, feita para alcançar os dois de uma vez."
            ),
            (
                "— Escolha de Prioridade. Depois que os dois forem atingidos, decida o que vem "
                "primeiro: Renovação, Égide Solar, Julgamento ou Fulgor. Não lhe darei a "
                "resposta. Só exijo que os dois continuem vivos depois do golpe seguinte."
            ),
        ),
    },
}

COMBAT_NARRATION = {
    "sentinela": {
        1: (
            "O eco puxa o braço para trás, devagar, e a terra range. O golpe vai ser pesado, e "
            "ele não o esconde. Quando vier o aviso, Defender ou Muralha Breve são o que se põe "
            "no caminho."
        ),
        2: (
            "As placas do eco rangem, fechadas sobre o peito. O aço resvala nelas sem deixar "
            "marca. Só um Quebra-Postura pode desfazer o apoio, e o golpe precisa vir antes que "
            "ele se refaça."
        ),
        3: (
            "O eco avança com o peso todo. Receba um golpe na defesa e sinta o braço dele voltar "
            "devagar. É nessa volta que o Impacto Resoluto encontra o caminho de resposta."
        ),
    },
    "errante": {
        1: (
            "O eco circula, seco como lenha velha. Abra nele uma Ferida Profunda e não encerre "
            "tudo de uma vez: o que sangra continua cobrando. Deixe o corte trabalhar ao menos "
            "uma vez."
        ),
        2: (
            "O calcanhar do eco risca a terra, e a arma sobe. O golpe já tem endereço. Um Passo "
            "Velado tira você de lá, e o ataque que vem depois cobra o erro dele."
        ),
        3: (
            "O eco corta curto e se fecha logo em seguida. Espere. Quando o flanco se abrir e "
            "ele ficar Vulnerável, o Golpe Oportuno entra. Antes disso, a lâmina só arranha a "
            "guarda."
        ),
    },
    "vigia": {
        1: (
            "O contorno do eco treme na poeira e some por um instante. A Marca da Presa prende o "
            "alvo ao seu olhar. Marque primeiro, e acerte enquanto a marca ainda pesa sobre ele."
        ),
        2: (
            "As cascas de cinza estalam, uma sobre a outra, cobrindo cada fresta do eco. "
            "Enquanto restar uma proteção de pé, o serviço não acabou. Quebre todas, camada por "
            "camada."
        ),
        3: (
            "O eco ora se fecha, ora dispara e se expõe. Abra o Olho da Vigília e guarde a sua "
            "Arte para o instante em que ele ficar Vulnerável. Fora desse instante, o tiro não "
            "conta."
        ),
    },
    "tecelao": {
        1: (
            "Duas manifestações menores se arrastam ao redor do eco maior, pedindo a sua "
            "atenção. Ignore o ruído. A Chama Tecida precisa alcançar o eco principal, no centro "
            "de tudo."
        ),
        2: (
            "Os três ecos menores se espalham e voltam a se aproximar. Quando houver dois ao "
            "alcance, um só uso da Ruptura da Trama pode rasgar ambos. Um por vez não basta."
        ),
        3: (
            "Os cordões do eco zunem. Alterne Artes diferentes para a Trama fortalecer duas "
            "delas, e guarde o Véu Entrelaçado para o golpe anunciado: o véu precisa beber o "
            "impacto."
        ),
    },
    "oraculo": {
        1: (
            "Os dedos do eco se fecham, um a um. Lance o Sinal Funesto antes que o braço desça e "
            "aguente o golpe enquanto o sinal ainda pesa. A força dele já não é a mesma."
        ),
        2: (
            "A poeira para no ar, e o braço do eco sobe sem pressa. O aviso está dado. Defender, "
            "Vislumbre ou Véu Premonitório: responda agora, antes que o golpe caia."
        ),
        3: (
            "O eco investe e demora a se recompor. Nessa abertura cabe a Ruína Predita. Mas não "
            "se perca na ferida: o próximo golpe anunciado também exige a sua resposta."
        ),
    },
    "luminar": {
        1: (
            "O vulto ao seu lado dobra os joelhos, e o eco já escolheu quem atacar. Renovação "
            "devolve o fôlego de quem se feriu; Égide Solar põe luz entre ele e o golpe."
        ),
        2: (
            "As rachaduras do eco começam a se procurar, e a cinza volta ao lugar. Ele vai se "
            "curar. O Julgamento precisa cair antes disso, enquanto as bordas ainda estão "
            "abertas."
        ),
        3: (
            "Você e o vulto aliado sentem o mesmo impacto, e outro já se arma. Renovação, Égide "
            "Solar, Julgamento ou Fulgor: escolha uma, e faça os dois atravessarem o próximo "
            "golpe."
        ),
    },
}

STALLED_SPEECH = {
    "sentinela": {
        1: (
            "— Ele caiu, mas você não suportou nada. Espere o golpe anunciado e receba-o com "
            "Defender ou Muralha Breve. Derrubar antes disso é desviar da pergunta."
        ),
        2: (
            "— Você venceu a casca no cansaço. Pedi outra coisa: desfaça o apoio com "
            "Quebra-Postura e acerte enquanto a guarda ainda está aberta."
        ),
        3: (
            "— Ficou faltando a conversa inteira. Primeiro, defenda um golpe dele. Depois, "
            "responda com Impacto Resoluto. Uma metade sem a outra não me serve."
        ),
    },
    "errante": {
        1: (
            "— O eco caiu depressa demais, ou do jeito errado. Use Ferida Profunda e deixe o "
            "sangramento ferir ao menos uma vez. Quero ver o corte trabalhar."
        ),
        2: (
            "— Você ganhou parado no mesmo lugar. Quando ele anunciar o golpe, use Passo Velado. "
            "Só depois ataque. Primeiro saia da linha, depois cobre."
        ),
        3: (
            "— Derrubou na pressa. Espere o eco ficar Vulnerável e só então use Golpe Oportuno. A "
            "brecha é a lição, não a queda."
        ),
    },
    "vigia": {
        1: (
            "— Acertou, mas sem marcar o que acertava. Ponha a Marca da Presa nele e depois "
            "acerte o alvo marcado. Primeiro os olhos."
        ),
        2: (
            "— Ele caiu ainda vestido. Pedi que não sobrasse proteção alguma. Quebre todas elas. "
            "O que fica de pé sempre volta para cobrar."
        ),
        3: (
            "— Faltou o momento. Ative o Olho da Vigília e acerte com uma Arte enquanto o eco "
            "estiver Vulnerável. As três coisas juntas: olho, abertura e Arte."
        ),
    },
    "tecelao": {
        1: (
            "— Houve barulho e cinza, mas a chama não chegou onde devia. Acerte o eco principal "
            "com Chama Tecida. Os menores são distração."
        ),
        2: (
            "— Um de cada vez também derruba, só que não era essa a prova. Um único uso da "
            "Ruptura da Trama precisa acertar dois deles."
        ),
        3: (
            "— Ainda falta fio nessa trama. Alterne Artes diferentes até usar duas vezes uma "
            "Arte fortalecida por ela, e absorva o golpe anunciado com o Véu Entrelaçado. As "
            "duas coisas."
        ),
    },
    "oraculo": {
        1: (
            "— Você lutou contra a mão inteira. Use Sinal Funesto e receba um golpe do eco "
            "enquanto ele está enfraquecido. Quero ver o sinal pesar."
        ),
        2: (
            "— Ele caiu sem que você respondesse ao aviso. No golpe anunciado, use Defender, "
            "Vislumbre ou Véu Premonitório. Ver não basta."
        ),
        3: (
            "— Você escolheu um futuro só. Use Ruína Predita quando o eco ficar Vulnerável e "
            "depois reaja ao próximo golpe anunciado. Ferir e se preservar."
        ),
    },
    "luminar": {
        1: (
            "— O eco caiu, mas não vi você sustentar ninguém. Cure o aliado ferido com "
            "Renovação, ou cubra-o com Égide Solar e deixe a proteção segurar um golpe."
        ),
        2: (
            "— Faltou julgar na hora. Use Julgamento antes que o eco se cure. Depois que a "
            "ferida fecha, a sentença chega tarde."
        ),
        3: (
            "— Vencer não foi a escolha que pedi. Depois que os dois forem atingidos, use "
            "Renovação, Égide Solar, Julgamento ou Fulgor, e saiam vivos do golpe seguinte."
        ),
    },
}
