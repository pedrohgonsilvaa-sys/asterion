# Missões Secundárias: Planícies de Nareth e Várzeas Carmesins

**Status:** PROPOSTA, para aprovação do Pedro.
**Segue:** `docs/MOLDES_HISTORIA_6_ATOS.md` e `docs/specs/ASTERION_SECUNDARIAS_E_CONTRATOS_BRIEFING_2026-12-27.md`.

| Missão | Emoji | NPC | Ideia antiga aproveitada | Resumo |
|---|---|---|---|---|
| S3.1 Pedras Apontadas | 🪧 | Talen Orm | S13 Pedras que Apontam | Conferir três marcos cujas setas não concordam. |
| S3.2 Sementes Tardias | 🌱 | Lira Mav | S15 Sob o Mesmo Céu | Achar o colhedor de sementes que não voltou. |
| S3.3 O Posto Calado | 🏮 | Varek Ios | S14 O Peso da Distância e S18 Os Caminhos que Não Coincidem | Reabrir um posto de estrada abandonado. |
| S4.1 Tábuas Comidas | 🧂 | Oris Pell | S19 Sal nas Feridas | Descobrir o que corrói as passarelas. |
| S4.2 Rastro Vermelho | 🩸 | Niva Sol | S20 Um Corpo que Continua | Seguir um Portador Rubro que não recua. |
| S4.3 A Quarentena | 🔒 | Ilyan Korr | S24 A Porta de Quarentena | Abrir a ala que ficou lacrada e trazer os nomes. |

## Como ler

- **Bastidor** é só para nós. O jogador nunca vê.
- ⚔️ no bastidor = depois do botão vem uma luta normal da região, com as telas que já existem.
- **Marca** = o que o jogo guarda sobre a escolha. A lista está no fim.
- A ordem dos 3 botões de cena é embaralhada pelo jogo.
- Se o jogador perder a luta de uma cena, a cena continua esperando no Desbravar.
- A segunda cena vem logo depois da primeira, sem procurar de novo.
- O botão da missão fica no menu do NPC e só aparece quando há missão para receber ou entregar.
- S3.1, S3.2, S4.1 e S4.2 abrem para quem chegar à Região. S3.3 abre depois do Ato 3 concluído, e S4.3 depois do Ato 4 concluído. Nenhuma tem nível mínimo.
- Recompensa: `{xp}` = 25% de XP(n) e `{coroas}` = 0,5 × C(n), uma vez só. Sem item e sem material.
- Para o código: o `HEADING` de `scripts/build_story_catalog.py` hoje aceita só numeração do tipo `1.1A`. Precisa passar a aceitar `S3.1-2A`. O corpo das telas segue o formato atual.

# S3.1 — Pedras Apontadas

## S3.1-1 Conversa com Talen
Imagem: `talen_orm.jpg` · pelo botão `🪧 Pedras Apontadas`

**🪧 Pedras Apontadas**

_Talen tem três folhas presas na mesma tacha, cada uma com um desenho de marco e uma seta. Ele as sobrepõe contra o lampião. As setas se abrem como os dedos de uma mão._

— Três carroceiros, três marcos, três direções para a mesma cisterna. Um deles eu mesmo desenhei.

_Ele enrola um cordel de prumo e o põe na sua mão, junto com um toco de carvão. O carvão é novo, o cordel tem nós gastos._

— Vá aos três e copie o que está na pedra. Não copie o que acha que deveria estar.

[ ✍️ Aceitar Missão ]\
[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

## S3.1-2 Cena: O Terceiro
Imagem: `s13_pedras_que_apontam.v01.jpg` · aparece no Desbravar

**🪨 O Terceiro**

_Os dois primeiros marcos estavam de pé, e as cópias já vão na sua bolsa. As setas concordam. O terceiro está enterrado até a metade, inclinado, com a terra revolvida de um lado só._

_A seta dele aponta para trás, para o caminho por onde você veio. Na face virada para o chão há outro risco, do qual só se vê a ponta. Sob a pedra, alguma coisa abriu uma toca, e o capim em volta está deitado há pouco tempo._

[ 🪏 Desenterrar a Pedra ]\
[ ✏️ Copiar como Está ]\
[ 🛞 Ler os Rastros ]

### S3.1-2A Desenterrar a Pedra
Bastidor: ⚔️. Marca `s31_desenterrou`

**🪏 A Toca**

_Você cava com as mãos e depois com o que tem. A pedra se mexe, gira um quarto e mostra a face de baixo: uma seta antiga, gasta, que concorda com as outras duas. A de cima foi riscada muito depois, por outra mão._

_Você mal termina de copiar quando a terra cede do outro lado. O dono da toca não gostou de perder o teto._

[ 👣 Continuar ]

### S3.1-2B Copiar como Está
Bastidor: sem luta. Marca `s31_copiou`

**✏️ A Cópia**

_Você copia a seta que se vê, com a inclinação da pedra, a fundura da terra e o lado revolvido. Não endireita nada no desenho. Onde a face some no chão, deixa o papel em branco e escreve que não viu._

_O carvão acaba antes da última linha. Você termina com a ponta suja do dedo. A seta continua apontando para as suas costas enquanto você se afasta._

[ 👣 Continuar ]

### S3.1-2C Ler os Rastros
Bastidor: sem luta. Marca `s31_rastros`

**🛞 A Roda**

_Você se abaixa e procura no chão antes de olhar a pedra. Há um sulco de roda que passa rente ao marco, fundo num ponto, como se a carga tivesse batido ali. Ao lado, pegadas de duas pessoas, de calcanhares cravados._

_Alguém derrubou o marco com a carroça e tentou pô-lo de pé sem ver para que lado ficava a frente. Você copia a seta, o sulco e as pegadas na mesma folha._

[ 👣 Continuar ]

## S3.1-4 Entrega
Imagem: `talen_orm.jpg` · pelo botão `🪧 Pedras Apontadas`

**🪧 Pedras Apontadas**

_Talen estende as suas cópias ao lado das três folhas e compara linha por linha. Demora no terceiro marco. Depois pega o próprio desenho, escreve no alto uma palavra curta e o assina embaixo dela._

— Errado. Dois marcos servem, o terceiro não serve. Vou dizer isso a quem sai amanhã.

_Ele prende a folha nova por cima das antigas, sem tirar nenhuma._

— Sabemos menos do que ontem e andamos mais seguros. Em Nareth isso conta como bom dia.

[ ✅ Concluir Missão ]\
[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

## S3.1-5 Recompensa
Imagem: `talen_orm.jpg`

**🪧 Pedras Apontadas**

_Talen conta as moedas em cima do mapa, confere a soma e anota a saída num canto da folha, com a data._

**🎁 Recompensas:**

✨ `{xp} XP`\
🪙 `{coroas} Coroas`

[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

# S3.2 — Sementes Tardias

## S3.2-1 Conversa com Lira
Imagem: `lira_mav.jpg` · pelo botão `🌱 Sementes Tardias`

**🌱 Sementes Tardias**

_Lira separa sementes sobre o pano claro, mas os montes estão misturados. Ela percebe, junta tudo de novo com o lado da mão e tira o chapéu._

— Bento saiu para colher a última leva há três dias. Ele sempre volta em um.

_Ela dobra um saquinho vazio, de costura torta, e o alisa sobre o balcão. Há outro igual preso no cinto dela._

— Seguiu o marco grande, para o lado do poente. Se ele estiver bravo comigo, ótimo. Quero ele bravo e aqui.

[ ✍️ Aceitar Missão ]\
[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

## S3.2-2 Cena: A Carga
Imagem: `s15_sob_o_mesmo_ceu.v02.jpg` · aparece no Desbravar

**🧺 A Carga**

_Um cesto de vime está tombado no capim, com metade das vagens abertas pelo sol. A alça arrebentou. Ao lado, um saquinho de costura torta, igual ao de Lira, meio cheio._

_Dali partem dois rastros. Um é largo, de capim amassado, e segue direto para o horizonte. O outro é quase nada: cascas de vagem, uma aqui, outra muito adiante, descendo para onde o chão parece plano. O céu fica cinza nas bordas._

[ 📣 Gritar o Nome ]\
[ 🌾 Seguir as Cascas ]\
[ 🛤️ Seguir o Amassado ]

### S3.2-2A Gritar o Nome
Bastidor: ⚔️. Marca `s32_chamou`

**📣 A Resposta**

_Você sobe numa pedra e grita o nome dele. O vento leva. Grita outra vez, e de muito baixo, de um lado onde não há nada para ver, vem um assobio curto. Depois outro._

_Você marca a direção com o braço. Não é a única coisa que ouviu o seu grito: o capim se abre em linha, rápido, vindo para a pedra._

[ 👣 Continuar ]

### S3.2-2B Seguir as Cascas
Bastidor: sem luta. Marca `s32_cascas`

**🌾 As Cascas**

_Você anda curvado, de casca em casca. Algumas o vento já levou, e você volta à anterior e procura em roda até achar a seguinte. É lento. A luz baixa enquanto isso._

_As cascas descem, e o chão que parecia plano se dobra numa vala funda, protegida do vento. Lá embaixo sobe um fio de cheiro de fumaça._

[ 👣 Continuar ]

### S3.2-2C Seguir o Amassado
Bastidor: ⚔️. Marca `s32_largo`

**🛤️ O Engano**

_O rastro largo é fácil, e você anda depressa por ele. Acaba numa cama de capim pisado, grande demais para um homem, ainda morna, com ossos roídos na beirada._

_O dono da cama volta pelo mesmo caminho que você usou. Na corrida para o lado, o chão some numa dobra, e lá embaixo há uma brasa acesa._

[ 👣 Continuar ]

## S3.2-3 Cena: A Vala
Imagem: `s15_sob_o_mesmo_ceu.v04.jpg` · vem logo depois

**🔥 A Vala**

_Bento está sentado junto de um fogo pequeno, com o tornozelo inchado, enrolado em tiras de camisa. É velho, magro, e abraça um segundo cesto contra a barriga. Comeu parte da própria colheita e separou as cascas num monte limpo._

— Se Lira mandou você, diga que eu não larguei a leva. Larguei a outra. Essa aqui não largo.

_Ele tenta se levantar, fica branco e senta de novo. Para subir a vala ele precisa de um ombro, e você tem dois braços só. O cesto está cheio e pesa._

[ 🧺 Levar o Cesto ]\
[ 🤝 Carregar o Velho ]\
[ 🌱 Encher os Bolsos ]

### S3.2-3A Levar o Cesto
Bastidor: ⚔️. Marca `s32_cesto`

**🧺 A Subida**

_Você passa a alça do cesto no peito e dá a ele um galho para apoiar. Sobem devagar, parando a cada dez passos. Bento reclama do galho, do tornozelo e da sua maneira de segurar o cesto._

_Na borda da vala, o peso dos dois faz a terra descer com barulho. Alguma coisa que passava por ali para e vira a cabeça._

[ 👣 Continuar ]

### S3.2-3B Carregar o Velho
Bastidor: sem luta. Marca `s32_bento`

**🤝 O Ombro**

_Você põe o braço dele sobre os seus ombros. Bento olha para o cesto, olha para você e não pede. Fica calado a subida inteira._

_Lá em cima, ele pede um instante. Escolhe uma única pedra chata e a deita sobre a boca do cesto, para o vento não levar. Depois vai embora sem olhar para trás._

[ 👣 Continuar ]

### S3.2-3C Encher os Bolsos
Bastidor: sem luta. Marca `s32_bolsos`

**🌱 Os Bolsos**

_Vocês passam o resto da luz abrindo vagens e enchendo bolsos, saquinhos e o forro do chapéu dele. O cesto fica vazio. Sobra semente no chão, mais do que você gostaria._

_A subida sai no escuro. Bento vai no seu ombro, chacoalhando, e a cada tropeço apalpa o bolso do peito para conferir se não caiu nada._

[ 👣 Continuar ]

## S3.2-4 Entrega
Imagem: `lira_mav.jpg` · pelo botão `🌱 Sementes Tardias`

**🌱 Sementes Tardias**

_Lira está no portão com uma lanterna que não precisa mais estar acesa. Vê Bento, vê o tornozelo, e a primeira coisa que faz é chamá-lo de teimoso, com a voz falhando no meio._

— Três dias. Você podia ter comido tudo e voltado leve.

_Bento responde que semente comida não nasce. Ela o senta, desenrola as tiras e apalpa o osso. Só depois de enfaixar ergue os olhos para você._

— Obrigada. Plantar a gente planta outra vez. Ele eu não tinha como.

[ ✅ Concluir Missão ]\
[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

## S3.2-5 Recompensa
Imagem: `lira_mav.jpg`

**🌱 Sementes Tardias**

_Lira tira as moedas de um pote onde também guarda sementes e sopra as cascas antes de entregar. Bento, do banco, confere a conta em voz alta e acha que ela pagou pouco pelo ombro._

**🎁 Recompensas:**

✨ `{xp} XP`\
🪙 `{coroas} Coroas`

[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

# S3.3 — O Posto Calado

Bastidor: abre só depois do Ato 3 concluído. Não depende de nenhuma escolha do ato.

## S3.3-1 Conversa com Varek
Imagem: `varek_ios.jpg` · pelo botão `🏮 O Posto Calado`

**🏮 O Posto Calado**

_Varek aponta com a ponta da bota uma linha riscada no chão de terra, que sai do Posto, faz um cotovelo e termina num xis. Desde a Câmara, as contas de Nera têm fechado mais vezes, e ele andou conferindo estradas velhas._

— Havia um posto de vigia na estrada de serviço. Guia nenhum chegava lá. Ontem eu cheguei à vista dele.

_Ele aperta uma correia que já está apertada e olha para o portão._

— Não entrei. Quem entra em lugar fechado há tanto tempo vai com alguém para puxar. Vá ver se serve de parada. Eu fico com os novatos.

[ ✍️ Aceitar Missão ]\
[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

## S3.3-2 Cena: A Ponte
Imagem: `s14_o_peso_da_distancia.v01.jpg` · aparece no Desbravar

**🌉 A Ponte**

_A estrada de serviço chega a uma ponte estreita de pedra, sobre uma vala seca. Falta o parapeito de um lado, e uma das lajes do meio está solta. Do outro lado já se vê o telhado do posto._

_Existe um caminho por baixo, pelo fundo da vala, mais comprido. Lá embaixo há esterco fresco e marcas de casco. Uma caravana de carroças cheias passaria por um dos dois._

[ 🪨 Calçar a Laje ]\
[ 🐾 Descer à Vala ]\
[ 🏃 Atravessar Correndo ]

### S3.3-2A Calçar a Laje
Bastidor: sem luta. Marca `s33_ponte`

**🪨 O Calço**

_Você junta pedras no fundo da vala, sobe com elas e as enfia sob a laje solta, uma a uma, batendo com o calcanhar. Leva a tarde. Quando pisa no meio, a pedra não responde._

_Fica faltando o parapeito. Você enfileira na beirada as pedras que sobraram, para que um condutor veja de longe onde o chão acaba._

[ 👣 Continuar ]

### S3.3-2B Descer à Vala
Bastidor: ⚔️. Marca `s33_vala`

**🐾 O Bebedouro**

_Você desce e anda pelo fundo, medindo a largura com os braços abertos. Carroça passa, com folga. Na curva há um resto de água numa bacia de pedra, e o esterco se junta em volta._

_O caminho serve. Só que já tem dono, e ele está de cabeça baixa, bebendo, entre você e a subida._

[ 👣 Continuar ]

### S3.3-2C Atravessar Correndo
Bastidor: sem luta. Marca `s33_correu`

**🏃 A Laje**

_Você toma distância e passa de uma vez. A laje solta vira debaixo do seu pé e você cai do outro lado sobre o joelho. Atrás, ela escorrega da beirada e bate no fundo da vala._

_Agora há um buraco no meio da ponte, do tamanho de um homem deitado. A pé se salta. Carroça vai ter que ir por baixo, e alguém precisa saber disso antes de chegar aqui._

[ 👣 Continuar ]

## S3.3-3 Cena: O Posto
Imagem: `s14_o_peso_da_distancia.v01.jpg` · vem logo depois

**🏚️ O Posto**

_O posto é uma sala só, com uma janela para cada lado. A mesa tem um livro de passagens aberto, e a última linha parou no meio de um nome. No gancho da porta há um casaco. Na janela do poente, uma lanterna grande, de vidro grosso, sem óleo há muito tempo._

_Não há corpo nem sangue. A caneca foi emborcada no prato, como faz quem pretende voltar. Você traz no cantil de óleo o bastante para uma noite, e a tarde está acabando._

[ 🏮 Acender a Lanterna ]\
[ 📖 Levar o Livro ]\
[ 🧥 Guardar os Pertences ]

### S3.3-3A Acender a Lanterna
Bastidor: ⚔️. Marca `s33_lanterna`

**🏮 A Luz**

_Você limpa o vidro com a manga, enche o fundo e acende. A luz sai larga pela janela e alcança a estrada, a ponte, um bom pedaço de capim. Qualquer um que venha do poente agora sabe onde fica a porta._

_Qualquer um. Passos pesados param do lado de fora, rodeiam a parede e voltam à janela acesa._

[ 👣 Continuar ]

### S3.3-3B Levar o Livro
Bastidor: sem luta. Marca `s33_livro`

**📖 As Passagens**

_Você folheia antes de fechar. São anos de nomes, cargas e destinos, com a mesma letra miúda anotando o tempo de cada trecho. Na última semana, os tempos vêm riscados e refeitos, todos os dias._

_A linha interrompida diz o primeiro nome de um viajante e a palavra "espera". Você fecha o livro, embrulha no forro do casaco e encosta a porta._

[ 👣 Continuar ]

### S3.3-3C Guardar os Pertences
Bastidor: sem luta. Marca `s33_casaco`

**🧥 O Casaco**

_Você tira o casaco do gancho, sacode a poeira e dobra com a caneca dentro. No bolso há um pião de madeira, sem ponta, gasto de tanto rodar._

_Embaixo do catre você acha um par de botas e as põe junto. Tudo cabe numa trouxa pequena. O livro fica aberto na mesa, onde estava._

[ 👣 Continuar ]

## S3.3-4 Entrega
Imagem: `varek_ios.jpg` · pelo botão `🏮 O Posto Calado`

**🏮 O Posto Calado**

_Varek manda os novatos beberem água e senta no chão de terra para ouvir. Com a bota, vai refazendo a sua estrada: a ponte, a vala, o telhado. Para onde você hesita, ele para também._

— Então há onde dormir a meio caminho. Isso salva perna e salva gente.

_Ele fica olhando o desenho. Depois arranca um punhado de capim e o larga em cima do xis._

— Quem estava lá não voltou. Vou mandar dois de cada vez, com óleo e comida para três. Um posto vazio a gente ocupa direito ou deixa fechado.

[ ✅ Concluir Missão ]\
[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

## S3.3-5 Recompensa
Imagem: `varek_ios.jpg`

**🏮 O Posto Calado**

_Varek paga com moedas quentes, tiradas de dentro da bota. Não pede desculpa por isso. Atrás dele, um novato já separa corda e uma lata de óleo._

**🎁 Recompensas:**

✨ `{xp} XP`\
🪙 `{coroas} Coroas`

[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

# S4.1 — Tábuas Comidas

## S4.1-1 Conversa com Oris
Imagem: `oris_pell.jpg` · pelo botão `🧂 Tábuas Comidas`

**🧂 Tábuas Comidas**

_Oris está agachado na passarela, com três pregos na palma. Dois são escuros e inteiros. O terceiro se desfaz em escamas quando ele fecha os dedos._

— Ferrugem velha eu conheço. Esta comeu um prego novo em nove dias.

_Ele limpa a mão na perna e marca três pontos com giz numa tábua solta, sem pressa._

— Três trechos dos diques. Olhe cada um e me diga o que mudou. Pise só onde o prego segurar.

[ ✍️ Aceitar Missão ]\
[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

## S4.1-2 Cena: As Estacas
Imagem: `s19_sal_nas_feridas.v01.jpg` · aparece no Desbravar

**🪵 As Estacas**

_Nos dois primeiros trechos há sal seco e madeira cinzenta, coisa de muitos anos. No terceiro é diferente. Os pregos viraram pó alaranjado, e uma crosta branca, úmida, sobe pelas estacas até um palmo acima da água._

_Acima do trecho passa um cano de drenagem rachado, que goteja. Debaixo da passarela, no escuro, a crosta parece mais grossa, e a água ali se mexe sem vento._

[ 👅 Provar a Crosta ]\
[ 🔦 Olhar por Baixo ]\
[ 🚰 Seguir a Goteira ]

### S4.1-2A Provar a Crosta
Bastidor: sem luta. Marca `s41_salmoura`

**👅 O Gosto**

_Você raspa um grão com a unha, encosta na ponta da língua e cospe na mesma hora. É sal, muito forte, com um azedo no fundo que sal de cozinha não tem._

_A língua fica dormente até o fim do dia. Você guarda um punhado da crosta num pano dobrado e amarra longe da comida._

[ 👣 Continuar ]

### S4.1-2B Olhar por Baixo
Bastidor: ⚔️. Marca `s41_embaixo`

**🔦 O Ninho**

_Você se deita na passarela e desce a cabeça com a lanterna. A travessa do meio está quase partida, fina como um pulso. Mais um mês e alguém cai aqui com carga e tudo._

_A lanterna pega dois reflexos atrás da estaca. O que mora ali embaixo sobe antes que você termine de se levantar._

[ 👣 Continuar ]

### S4.1-2C Seguir a Goteira
Bastidor: sem luta. Marca `s41_cano`

**🚰 A Goteira**

_Você acompanha o cano até onde ele sai do muro do dique. A rachadura é nova, de borda clara, e há uma estaca de atracação amarrada nele, puxando a cada onda._

_Alguém prendeu um barco no lugar errado, e o cano abriu. Você solta a corda, leva o barco três passos adiante e risca um xis de giz na tábua._

[ 👣 Continuar ]

## S4.1-4 Entrega
Imagem: `oris_pell.jpg` · pelo botão `🧂 Tábuas Comidas`

**🧂 Tábuas Comidas**

_Oris escuta sem se mexer. Depois apanha o giz, redesenha os três trechos no chão e risca dois deles. No terceiro, traça um círculo e passa o dedo em volta._

— Dois são velhice. Este é dano de agora, e dano de agora se conserta.

_Ele chama dois rapazes que enrolavam corda e aponta a madeira empilhada._

— Fecha-se o trecho hoje. Ninguém passa até ter prego novo. Se reclamarem do caminho comprido, mandem vir reclamar comigo.

[ ✅ Concluir Missão ]\
[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

## S4.1-5 Recompensa
Imagem: `oris_pell.jpg`

**🧂 Tábuas Comidas**

_Oris paga em moedas secas, guardadas num saco encerado. Antes de soltá-las, olha os seus pés e indica a tábua que cede, para você não voltar por ela._

**🎁 Recompensas:**

✨ `{xp} XP`\
🪙 `{coroas} Coroas`

[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

# S4.2 — Rastro Vermelho

## S4.2-1 Conversa com Niva
Imagem: `niva_sol.jpg` · pelo botão `🩸 Rastro Vermelho`

**🩸 Rastro Vermelho**

_Niva lava um gancho de barco numa bacia à parte e não põe a mão sem luva. A água da bacia fica turva e rosada. Ela a derrama num barril tampado._

— Um barqueiro cravou isto num Portador Rubro. O bicho nem parou de andar.

_Ela pendura o gancho para secar e olha o caderno aberto, onde há um desenho de ombros largos e pernas riscado duas vezes._

— Todo mundo me conta que é enorme. Ninguém me conta como anda. Siga, olhe, derrube se precisar, e volte com o que viu. Sem encostar ferida aberta nele.

[ ✍️ Aceitar Missão ]\
[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

## S4.2-2 Cena: O Rastro
Imagem: `s20_um_corpo_que_continua.v01.jpg` · aparece no Desbravar

**🐾 O Rastro**

_As pegadas são fundas e regulares, com um arrasto do lado esquerdo. Entram num trecho de juncos quebrados e de espinhos de ferro, de um dique que caiu. Qualquer viajante teria dado a volta. Elas passam reto._

_Nas pontas de ferro ficaram tiras escuras, ainda molhadas. Ali adiante há um outeiro seco. O vento vem de frente._

[ ⛰️ Subir ao Outeiro ]\
[ 🔍 Examinar as Tiras ]\
[ 🌿 Entrar nos Juncos ]

### S4.2-2A Subir ao Outeiro
Bastidor: sem luta. Marca `s42_outeiro`

**⛰️ A Vista**

_Do alto dá para ver os juncos se deitando numa linha só, muito longe. O dorso escuro aparece e some. Ele não contorna poça, pedra nem estaca, e quando tropeça não muda o passo seguinte._

_Você conta: puxa a perna esquerda a cada três passadas. Anota isso e desce pelo lado seco, onde o rastro volta a cruzar o caminho._

[ 👣 Continuar ]

### S4.2-2B Examinar as Tiras
Bastidor: sem luta. Marca `s42_tiras`

**🔍 A Carne**

_Você ergue uma tira com a ponta da faca. É pele grossa, com fibra por baixo, e nas bordas já há pele nova, fina e lisa, fechando sobre o que rasgou. Num dos fios de fibra, a ferrugem ficou presa por dentro._

_Aquilo sara andando. Você embrulha a tira em duas voltas de pano, sem tocar com os dedos, e segue o arrasto._

[ 👣 Continuar ]

### S4.2-2C Entrar nos Juncos
Bastidor: ⚔️. Marca `s42_juncos`

**🌿 O Atalho**

_Você passa por onde ele passou. O ferro morde o couro da bota, os juncos se fecham atrás, e por um bom pedaço não há céu. O cheiro fica mais forte a cada passo._

_Não era só ele que seguia o cheiro. Alguma coisa vem cortando os juncos pelo lado, sem se importar com o barulho._

[ 👣 Continuar ]

## S4.2-3 Cena: O Portador
Imagem: `s20_um_corpo_que_continua.v03.jpg` · vem logo depois

**🩸 O Portador**

_O Portador Rubro está parado diante de um muro caído, empurrando. Empurra, recua meio passo e empurra de novo, no mesmo ponto. Feridas que matariam um boi se abrem e se fecham nos ombros. Não há roupa, nome nem coisa alguma que diga de onde veio._

_Atrás do muro passa a trilha dos catadores. A pedra já cede. Ele ainda não notou você._

[ 🗡️ Atacar pela Perna ]\
[ 📝 Desenhar o Andar ]\
[ 🔔 Avisar a Trilha ]

### S4.2-3A Atacar pela Perna
Bastidor: ⚔️. Marca `s42_perna`

**🗡️ A Perna**

_Você chega por trás, pelo lado que arrasta. O primeiro golpe entra fundo, e ele não geme. Termina o empurrão que tinha começado, só então se vira, e apoia o peso na perna ferida como se ela estivesse inteira._

[ 👣 Continuar ]

### S4.2-3B Desenhar o Andar
Bastidor: ⚔️. Marca `s42_desenho`

**📝 O Desenho**

_Você apoia o papel no joelho e desenha o passo, o arrasto, a ordem em que os ombros se movem. Fica ali até a folha encher. É a primeira vez que alguém o olha com tempo._

_Uma pedra do muro cai e rola até a sua bota. Ele acompanha a pedra com a cabeça, e acaba em você._

[ 👣 Continuar ]

### S4.2-3C Avisar a Trilha
Bastidor: ⚔️. Marca `s42_aviso`

**🔔 O Alarme**

_Você dá a volta e grita para os catadores largarem as sacas e correrem. Eles correm. Um volta para buscar a dele, xingando, e você o puxa pela gola._

_O muro cai no lugar onde a saca estava. O Portador passa por cima das pedras, no passo de sempre, e o único que ficou na trilha é você._

[ 👣 Continuar ]

## S4.2-4 Entrega
Imagem: `niva_sol.jpg` · pelo botão `🩸 Rastro Vermelho`

**🩸 Rastro Vermelho**

_Antes de qualquer pergunta, Niva manda você mergulhar as mãos na bacia e conta em voz baixa. Vira as palmas, aperta as unhas. Só quando termina puxa o caderno._

— Agora. Ele parou quando se feriu? Desviou de alguma coisa? Fez barulho?

_Ela escreve cada resposta numa linha, com data. Onde você não sabe, ela deixa o espaço e não insiste._

— Não vou dar nome ao que não entendo. Mas agora sei dizer aos barqueiros: não adianta ferir e esperar. Saiam do caminho.

[ ✅ Concluir Missão ]\
[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

## S4.2-5 Recompensa
Imagem: `niva_sol.jpg`

**🩸 Rastro Vermelho**

_Niva conta a paga sobre um pano fervido, empurra a pilha com as costas da luva e já volta os olhos para as suas botas._

— Deixe as botas lá fora. Essas eu lavo.

**🎁 Recompensas:**

✨ `{xp} XP`\
🪙 `{coroas} Coroas`

[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

# S4.3 — A Quarentena

Bastidor: abre só depois do Ato 4 concluído. Não depende do destino dos registros nem de Edda.

## S4.3-1 Conversa com Ilyan
Imagem: `ilyan_korr.jpg` · pelo botão `🔒 A Quarentena`

**🔒 A Quarentena**

_Ilyan junta três pedaços de chapa gravada sobre a mesa, um achado nos diques, um no brejo, um nas galerias. Encaixados, mostram um corredor atrás da porta de isolamento, e no fim dele outra porta._

— Há uma ala que ninguém abriu. O que sobrou do texto fala em fechar. Não diz por quê.

_Ele passa o polegar na emenda das chapas e não levanta os olhos._

— No cais já dizem que prendiam lá quem merecia. Gente da minha rua ouve isso. Vá ler o que está escrito na parede, e traga o que estiver, mesmo que seja ruim.

[ ✍️ Aceitar Missão ]\
[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

## S4.3-2 Cena: O Corredor
Imagem: `s24_a_porta_de_quarentena.v01.jpg` · aparece no Desbravar

**🚪 O Corredor**

_Passada a porta de isolamento, o corredor desce, e a água chega à cintura. No fim há uma porta estanque, com uma roda de ferro. Uma placa ao lado está coberta de limo._

_A água empurra a porta deste lado. Na parede há uma válvula de escoamento, emperrada. Do fundo alagado, atrás de você, sobe uma fileira de bolhas._

[ 🧽 Limpar a Placa ]\
[ 🔧 Soltar a Válvula ]\
[ 💪 Forçar a Roda ]

### S4.3-2A Limpar a Placa
Bastidor: sem luta. Marca `s43_placa`

**🧽 O Texto**

_Você esfrega o limo com a manga. A placa manda fechar a ala enquanto houver febre ou tosse, levar água duas vezes ao dia e abrir depois de quarenta dias limpos. Nenhuma linha fala em culpa ou castigo._

_Há também a ordem de abertura: primeiro a válvula, depois a roda. Você faz como está escrito, e a água desce sem pressa._

[ 👣 Continuar ]

### S4.3-2B Soltar a Válvula
Bastidor: ⚔️. Marca `s43_valvula`

**🔧 O Escoamento**

_Você bate na haste com o cabo da arma até ela ceder. A água começa a sair com um ronco que enche o corredor, e o nível desce pela sua cintura, pelos joelhos._

_O que soltava bolhas fica a descoberto junto com o piso, e não gosta de perder a água._

[ 👣 Continuar ]

### S4.3-2C Forçar a Roda
Bastidor: ⚔️. Marca `s43_roda`

**💪 O Tranco**

_Você firma o pé na parede e puxa até os ombros arderem. A roda cede de repente, a porta abre um palmo, e a água se atira pela fresta, levando você junto._

_Você para contra o degrau, do lado de dentro, sem fôlego. A enxurrada trouxe mais alguém pela porta, e não é gente._

[ 👣 Continuar ]

## S4.3-3 Cena: A Ala
Imagem: `s24_a_porta_de_quarentena.v03.jpg` · vem logo depois

**🛏️ A Ala**

_A ala é seca do degrau para cima. Doze camas, todas arrumadas, cada uma com um nome pintado na parede. Ao lado dos nomes, riscos em grupos de cinco. Alguns passam de quarenta. A porta do fundo, para o ar livre, está aberta._

_Numa mesa há um caderno de cuidados, inchado de umidade, que já começa a se desfazer. Sobre o primeiro travesseiro, uma boneca de pano._

[ 🖋️ Copiar os Nomes ]\
[ 📒 Levar o Caderno ]\
[ 🧮 Contar os Riscos ]

### S4.3-3A Copiar os Nomes
Bastidor: sem luta. Marca `s43_nomes`

**🖋️ A Parede**

_Você copia os doze nomes como estão, com a letra torta de um e o borrão de outro. Onde a tinta escorreu, escreve só o que dá para ler e deixa o resto em branco._

_O décimo segundo nome foi pintado mais baixo que os outros, por mão pequena. Você copia na mesma altura, no pé da folha._

[ 👣 Continuar ]

### S4.3-3B Levar o Caderno
Bastidor: sem luta. Marca `s43_caderno`

**📒 As Páginas**

_Você embrulha o caderno em lona e o prende alto, nas costas. Na subida, abre uma vez para conferir se secou. Quem cuidava deles anotava tudo: febre, caldo, quem dormiu, quem pediu para escrever à família._

_As últimas folhas vêm coladas num bloco. A última que se solta diz que três saíram andando, e a letra é firme._

[ 👣 Continuar ]

### S4.3-3C Contar os Riscos
Bastidor: sem luta. Marca `s43_riscos`

**🧮 Os Dias**

_Você conta cama por cama, com o dedo, sem encostar. Sete passam de quarenta, e um risco atravessa cada uma dessas contas, de ponta a ponta. As outras cinco param antes._

_Você não tem como saber o que houve com quem parou de riscar. Anota os doze números e os nomes ao lado, e não escreve mais do que isso._

[ 👣 Continuar ]

## S4.3-4 Entrega
Imagem: `ilyan_korr.jpg` · pelo botão `🔒 A Quarentena`

**🔒 A Quarentena**

_Ilyan lê o que você trouxe em pé, depois senta. Volta ao começo. Separa numa folha o que está provado e, em outra, o que só parece, e a segunda fica bem maior._

— Fecharam para a doença não sair. Havia quem levasse água. É o que se pode afirmar.

_Ele molha a pena e hesita sobre o papel._

— Nem todos saíram, e isso vai junto. Vou pregar no cais as duas coisas, do mesmo tamanho. Quem tiver um desses sobrenomes que venha ler sem baixar a cabeça.

[ ✅ Concluir Missão ]\
[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

## S4.3-5 Recompensa
Imagem: `ilyan_korr.jpg`

**🔒 A Quarentena**

_Ilyan paga com o que tira da gaveta das penas, moedas manchadas de tinta. Junta mais uma, confere a soma e, antes de você sair, já está passando os nomes a limpo._

**🎁 Recompensas:**

✨ `{xp} XP`\
🪙 `{coroas} Coroas`

[ ↩️ Retornar ]\
[ 🏠 Menu Principal ]

# DIÁRIO DAS SECUNDÁRIAS

## S3.1 Pedras Apontadas

#### S3.1 Em andamento
🪧 **Missão Atual** · `Pedras Apontadas`

_Talen tem três desenhos que mandam para lados diferentes. Desbrave as Planícies de Nareth e copie o que está nos marcos._

#### S3.1 Pronta para entregar
🪧 **Missão Atual** · `Pedras Apontadas`

_As cópias estão na sua bolsa. Volte ao Posto de Nareth e fale com Talen._

#### S3.1 Concluída
🪧 **Missão Atual** · `Pedras Apontadas`

_Dois marcos ainda servem e um não. Talen assinou a correção sobre o próprio desenho._

## S3.2 Sementes Tardias

#### S3.2 Em andamento
🌱 **Missão Atual** · `Sementes Tardias`

_Bento saiu para colher sementes há três dias e não voltou. Desbrave as Planícies de Nareth para o lado do poente._

#### S3.2 Pronta para entregar
🌱 **Missão Atual** · `Sementes Tardias`

_Bento está vivo, com o tornozelo ruim. Volte ao Posto de Nareth e fale com Lira._

#### S3.2 Concluída
🌱 **Missão Atual** · `Sementes Tardias`

_Lira enfaixou o tornozelo de Bento e chamou o velho de teimoso até a voz falhar._

## S3.3 O Posto Calado

#### S3.3 Em andamento
🏮 **Missão Atual** · `O Posto Calado`

_Varek avistou um antigo posto de vigia na estrada de serviço. Desbrave as Planícies de Nareth e veja se ele serve de parada._

#### S3.3 Pronta para entregar
🏮 **Missão Atual** · `O Posto Calado`

_Você entrou no posto, e não havia ninguém. Volte ao Posto de Nareth e fale com Varek._

#### S3.3 Concluída
🏮 **Missão Atual** · `O Posto Calado`

_Varek vai ocupar o posto, dois de cada vez, com óleo e comida para três._

## S4.1 Tábuas Comidas

#### S4.1 Em andamento
🧂 **Missão Atual** · `Tábuas Comidas`

_Um prego novo se desfez em nove dias. Desbrave as Várzeas Carmesins e examine os diques que Oris marcou._

#### S4.1 Pronta para entregar
🧂 **Missão Atual** · `Tábuas Comidas`

_Você achou o trecho com dano recente. Volte ao Porto da Salmoura e fale com Oris._

#### S4.1 Concluída
🧂 **Missão Atual** · `Tábuas Comidas`

_Dois trechos eram velhice. O terceiro foi fechado para receber prego novo._

## S4.2 Rastro Vermelho

#### S4.2 Em andamento
🩸 **Missão Atual** · `Rastro Vermelho`

_Um Portador Rubro levou um golpe de gancho e não parou. Desbrave as Várzeas Carmesins e observe como ele anda._

#### S4.2 Pronta para entregar
🩸 **Missão Atual** · `Rastro Vermelho`

_O Portador foi derrubado. Volte ao Porto da Salmoura e conte a Niva o que viu._

#### S4.2 Concluída
🩸 **Missão Atual** · `Rastro Vermelho`

_Niva anotou o que se pôde observar e avisou os barqueiros: ferir não basta, é preciso sair do caminho._

## S4.3 A Quarentena

#### S4.3 Em andamento
🔒 **Missão Atual** · `A Quarentena`

_Há uma ala fechada atrás da porta de isolamento. Desbrave as Várzeas Carmesins e leia o que ficou lá._

#### S4.3 Pronta para entregar
🔒 **Missão Atual** · `A Quarentena`

_Você esteve na ala das doze camas. Volte ao Porto da Salmoura e fale com Ilyan._

#### S4.3 Concluída
🔒 **Missão Atual** · `A Quarentena`

_A ala foi fechada contra a doença, e havia quem levasse água. Nem todos saíram. Ilyan vai pregar as duas coisas no cais._

# MARCAS

Cada escolha grava uma marca, uma única vez. Nenhuma muda XP, Coroas ou força de inimigo, e nenhuma é lida por outra tela nesta leva.

| Missão | Cena | Marcas | Levam à luta (⚔️) |
|---|---|---|---|
| S3.1 | S3.1-2 | `s31_desenterrou`, `s31_copiou`, `s31_rastros` | 2A |
| S3.2 | S3.2-2 | `s32_chamou`, `s32_cascas`, `s32_largo` | 2A, 2C |
| S3.2 | S3.2-3 | `s32_cesto`, `s32_bento`, `s32_bolsos` | 3A |
| S3.3 | S3.3-2 | `s33_ponte`, `s33_vala`, `s33_correu` | 2B |
| S3.3 | S3.3-3 | `s33_lanterna`, `s33_livro`, `s33_casaco` | 3A |
| S4.1 | S4.1-2 | `s41_salmoura`, `s41_embaixo`, `s41_cano` | 2B |
| S4.2 | S4.2-2 | `s42_outeiro`, `s42_tiras`, `s42_juncos` | 2C |
| S4.2 | S4.2-3 | `s42_perna`, `s42_desenho`, `s42_aviso` | 3A, 3B, 3C |
| S4.3 | S4.3-2 | `s43_placa`, `s43_valvula`, `s43_roda` | 2B, 2C |
| S4.3 | S4.3-3 | `s43_nomes`, `s43_caderno`, `s43_riscos` | nenhuma |

# DÚVIDAS PARA O AUTOR

1. **S4.2:** o Portador Rubro aparece nas três saídas da última cena, porque a antiga S20 pede que ele seja derrubado. Para a luta ser contra ele, o código precisa fixar o inimigo (um Portador Rubro normal). Se a luta tiver de ser sorteada entre os inimigos da Região, essa cena precisa ser reescrita. Pode fixar?
2. **S4.3:** a ala das doze camas, a regra dos quarenta dias e os doentes que não saíram são criação desta proposta. A fonte antiga só diz que era contenção de doença, e não castigo. Aprova?
3. **Personagem novo:** Bento, o colhedor de sementes da S3.2, não existe nas fontes. Aprova?
