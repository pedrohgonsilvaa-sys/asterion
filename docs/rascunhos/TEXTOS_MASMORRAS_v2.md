# Textos das Masmorras v2 (as 12 Masmorras)

> **PROPOSTA, aprovada pelo autor com ajustes (revisão 2).** Nada aqui está no jogo. Nenhum arquivo de `src/` foi alterado. Substitui o piloto (`TEXTOS_MASMORRAS_PILOTO.md`).

## Origem do texto (leia primeiro)

| Masmorra | Origem |
|---|---|
| Cripta do Ocaso | Lore da Bíblia + tom aprovado (fuligem e luto) |
| Galerias do Vigia | Lore da Bíblia + tom aprovado (protocolo e ordem) |
| Fosso das Raízes | **TEXTO INVENTADO** (ambientação e tom) |
| Santuário do Nó Antigo | **TEXTO INVENTADO** |
| Galerias do Meridiano | **TEXTO INVENTADO** |
| Observatório Afundado | **TEXTO INVENTADO** |
| Enfermaria Afundada | **TEXTO INVENTADO** |
| Cisterna de Transferência | **TEXTO INVENTADO** |
| Pedreira do Contrapeso | **TEXTO INVENTADO** |
| Bastilha Profunda | **TEXTO INVENTADO** |
| Arquivo do Retorno | **TEXTO INVENTADO** |
| Câmara das Contradições | **TEXTO INVENTADO** |

"Inventado" quer dizer: usei só a linha da Bíblia para cada Masmorra, os nomes de criaturas e de encontros do código e a Região. A escrita, as imagens e o tom são meus.

## Limites de lore que respeitei (Bíblia v4.0.7)

- Cripta: não prova pós-vida nem a identidade de O Sem-Nome. Texto nunca diz que ele é morto, Peregrino ou ex-guardião.
- Galerias do Vigia: protocolos persistem sem prova de consciência. Texto descreve rotina, nunca vontade nem ódio.
- Santuário do Nó Antigo: "santuário" é nome moderno, não prova religiosa. Sem oração, altar, fé nem culto. "Prelado Enraizado" aparece só como nome da criatura.
- Galerias do Meridiano: circuitos retornam fisicamente ao mesmo eixo. Sem loop temporal consciente.
- Observatório Afundado: calibração e comparação de referências, não astronomia.
- Enfermaria Afundada: manutenção clínica que perdeu a capacidade de encerrar. O Persistente não é pessoa.
- Cisterna de Transferência: o Coração de Transferência é nó biotécnico, não coração literal.
- Pedreira do Contrapeso: ciclos autônomos seguem sem demanda.
- Bastilha Profunda: protocolos incompatíveis disputam prioridade (nas Galerias do Vigia a ordem é única).
- Arquivo do Retorno: estados repetidos permanecem materialmente presentes. Sem afirmar viagem no tempo.
- Câmara das Contradições: versões mutuamente excludentes, nenhuma cede.

## Convenções

- **Solo** = "você". **Grupo** = "o grupo".
- **Narrações fora de combate** (Entrada, Braseiro, Derrota final, Expiração, Abandono, Conclusão): 4 a 5 frases curtas, variante Solo e Grupo.
- **Derrota com Braseiro:** 3 variantes Solo + 3 variantes Grupo por Masmorra. O personagem é trazido de volta recuperado ao fogo, sem marcar gênero.
- **Abertura de combate:** 1 a 2 frases diretas, **3 variantes Solo + 3 variantes Grupo por encontro**. O mesmo texto aparece no topo da tela de combate e na tela "Escolha o Alvo". O Sem-Nome e os Chefes são nomeados. Nas tabelas, S1 a S3 são as Solo e G1 a G3 as Grupo.
- Nomes de Masmorra, Local, encontro e criatura vêm do código. Contrações conferidas: da Cripta, das Galerias, do Fosso, do Santuário, do Observatório, da Enfermaria, da Cisterna, da Pedreira, da Bastilha, do Arquivo, da Câmara.
- Sem números de jogo. Derrota final cita que as recompensas provisórias se perdem (regra atual). Conclusão não promete item específico.
- Abandono: no Grupo, a expedição dos demais continua; no Solo não existe "demais".

---

## 1. Cripta do Ocaso (`dungeon.tdo.cripta_ocaso`), Charneca da Fuligem

Tom: fuligem, cinza, luto, nomes apagados.

### 1.1 Entrada

| Variante | Texto |
|---|---|
| Solo | As portas de pedra da Cripta do Ocaso se fecham atrás de você. O ar tem gosto de fuligem velha. Nos nichos, os nomes foram raspados até restar só o luto. O corredor devolve apenas o som dos seus passos. Adiante, algo ainda revira a cinza. |
| Grupo | As portas de pedra da Cripta do Ocaso se fecham atrás do grupo. O ar tem gosto de fuligem velha. Nos nichos, os nomes foram raspados até restar só o luto. O corredor devolve apenas o som dos próprios passos. Adiante, algo ainda revira a cinza. |

### 1.2 Abertura dos encontros

| # | Encontro | Criaturas | Solo | Grupo |
|---|---|---|---|---|
| 1 | Vestíbulo Raspado | Profanador Calcinado | S1: Você pisa num vestíbulo raspado até a pedra nua. Um profanador calcinado revira o chão diante de você.<br>S2: Fuligem fresca cobre o vestíbulo, e uma ferramenta quebrada arranha a pedra. O profanador calcinado se vira para você.<br>S3: Só restam marcas de raspagem nas paredes. Um profanador calcinado cava onde nada sobrou e para ao sentir você. | G1: O grupo pisa num vestíbulo raspado até a pedra nua. Um profanador calcinado revira o chão diante deles.<br>G2: Fuligem fresca cobre o vestíbulo, e uma ferramenta quebrada arranha a pedra. O profanador calcinado se vira para o grupo.<br>G3: Só restam marcas de raspagem nas paredes. Um profanador calcinado cava onde nada sobrou e para ao sentir o grupo. |
| 2 | Ossário da Fuligem | Profanador Calcinado, Carniçal de Fuligem | S1: Ossos amontoados em nichos, cinza suspensa no ar. Um carniçal de fuligem rasteja até você, e um profanador cava logo atrás.<br>S2: O ossário cheira a terra remexida e cinza. O carniçal de fuligem arrasta as unhas na pedra, e o profanador calcinado ergue a ferramenta.<br>S3: Entre os nichos, a terra foi revirada de novo. Um carniçal de fuligem salta para você, e o profanador calcinado vem junto. | G1: Ossos amontoados em nichos, cinza suspensa no ar. Um carniçal de fuligem rasteja até o grupo, e um profanador cava logo atrás.<br>G2: O ossário cheira a terra remexida e cinza. O carniçal de fuligem arrasta as unhas na pedra, e o profanador calcinado ergue a ferramenta.<br>G3: Entre os nichos, a terra foi revirada de novo. Um carniçal de fuligem salta para o grupo, e o profanador calcinado vem junto. |
| 3 | Guardião das Lápides | Guardião das Lápides | S1: Lápides partidas fecham o corredor à sua frente. Uma delas se solta do chão e avança: o Guardião das Lápides.<br>S2: A pedra range, e uma lápide se levanta sem estar fincada. O Guardião das Lápides barra o seu caminho.<br>S3: O Guardião das Lápides ergue o peso da própria pedra e marcha na sua direção. | G1: Lápides partidas fecham o corredor à frente do grupo. Uma delas se solta do chão e avança: o Guardião das Lápides.<br>G2: A pedra range, e uma lápide se levanta sem estar fincada. O Guardião das Lápides barra o caminho do grupo.<br>G3: O Guardião das Lápides ergue o peso da própria pedra e marcha na direção do grupo. |
| 4 | Câmara dos Nomes | 2 Profanadores Calcinados, 3 Lápides sem Nome | S1: Três lápides lisas cercam a câmara, sem um nome gravado. Dois profanadores calcinados vêm até você por entre elas.<br>S2: Na Câmara dos Nomes, nenhuma pedra tem nome. Dois profanadores calcinados a defendem de você.<br>S3: Pedras lisas, cinza no chão, dois profanadores de guarda. Eles avançam como quem protege o que não sabe nomear. | G1: Três lápides lisas cercam a câmara, sem um nome gravado. Dois profanadores calcinados vêm até o grupo por entre elas.<br>G2: Na Câmara dos Nomes, nenhuma pedra tem nome. Dois profanadores calcinados a defendem do grupo.<br>G3: Pedras lisas, cinza no chão, dois profanadores de guarda. Eles avançam como quem protege o que não sabe nomear. |
| 5 | O Último Guardião | O Sem-Nome | S1: A última câmara guarda O Sem-Nome, junto à pedra mais funda. A cinza no chão está intacta, como se ninguém a pisasse há muito. Nada nele diz quem foi: nem nome, nem marca, nem sinal. Ele ergue a cabeça devagar, e o silêncio da câmara se fecha em volta de você. Então ele se vira, sem pressa e sem pergunta.<br>S2: O Sem-Nome espera em silêncio e cinza, de pé diante da pedra mais funda. As raspagens nas paredes terminam aos pés dele, como se tudo ali convergisse para esse ponto. Você entra, e nenhum som responde. Só a cinza se agita. Então ele se move, e o peso da câmara inteira se move com ele.<br>S3: Uma figura de pé diante da pedra mais funda: O Sem-Nome. O ar tem gosto de luto velho, e o chão guarda marcas de quem ficou parado ali por muito tempo. Nada o impede de ir até você, e nada o apressa. Cada passo dele levanta fuligem que demora a assentar. A câmara parece ter esperado só por isso.<br>S4: No fundo da Cripta, a pedra mais funda não tem nome gravado, e O Sem-Nome está de pé junto dela. A luz que chega até ali é pouca e cinzenta. Ele não faz gesto de ameaça nem de súplica: apenas nota a sua presença. Depois, com um arrastar lento de passos, vem ao encontro de você. O luto da câmara se move com ele. | G1: A última câmara guarda O Sem-Nome, junto à pedra mais funda. A cinza no chão está intacta, como se ninguém a pisasse há muito. Nada nele diz quem foi: nem nome, nem marca, nem sinal. Ele ergue a cabeça devagar, e o silêncio da câmara se fecha em volta do grupo. Então ele se vira, sem pressa e sem pergunta.<br>G2: O Sem-Nome espera em silêncio e cinza, de pé diante da pedra mais funda. As raspagens nas paredes terminam aos pés dele, como se tudo ali convergisse para esse ponto. O grupo entra, e nenhum som responde. Só a cinza se agita. Então ele se move, e o peso da câmara inteira se move com ele.<br>G3: Uma figura de pé diante da pedra mais funda: O Sem-Nome. O ar tem gosto de luto velho, e o chão guarda marcas de quem ficou parado ali por muito tempo. Nada o impede de ir até o grupo, e nada o apressa. Cada passo dele levanta fuligem que demora a assentar. A câmara parece ter esperado só por isso.<br>G4: No fundo da Cripta, a pedra mais funda não tem nome gravado, e O Sem-Nome está de pé junto dela. A luz que chega até ali é pouca e cinzenta. Ele não faz gesto de ameaça nem de súplica: apenas nota a presença do grupo. Depois, com um arrastar lento de passos, vem ao encontro do grupo. O luto da câmara se move com ele. |

### 1.3 Braseiro

| Variante | Texto |
|---|---|
| Solo | Um fogo baixo resiste entre as pedras. A fuligem ao redor não consegue apagá-lo. Por um instante, o luto da Cripta afrouxa. A cinza esquenta, e a respiração volta ao compasso. Aqui você pode descansar. |
| Grupo | Um fogo baixo resiste entre as pedras. A fuligem ao redor não consegue apagá-lo. Por um instante, o luto da Cripta afrouxa. A cinza esquenta, e a respiração volta ao compasso. Aqui o grupo pode descansar. |

### 1.4 Derrota com Braseiro ativo (a incursão continua)

| Variante | Texto |
|---|---|
| Solo 1 | Você cai, e a escuridão da Cripta se fecha por cima de você. Então o frio recua. Longe dali, o último Braseiro ainda arde, e o fogo chama de volta o que restou. A cinza se recompõe: o fôlego volta, as feridas se fecham, e você acorda junto às brasas. |
| Solo 2 | Você cai, e a cinza cobre os seus olhos. Não há dor, só o peso do luto. Então um estalo de brasa corta o escuro. O último Braseiro costura você de volta: fôlego, osso e pele. Você acorda ao lado do fogo, com o corpo refeito. |
| Solo 3 | O Ocaso toma você por inteiro, e a Cripta guarda silêncio. Mas o último Braseiro não esqueceu. Ele ergue você da fuligem, pedaço a pedaço, como quem devolve um nome. O calor traz o fôlego e fecha as feridas. A Cripta continua à espera. |
| Grupo 1 | O último do grupo cai, e a escuridão da Cripta se fecha por cima de todos. Então o frio recua. Longe dali, o último Braseiro ainda arde, e o fogo chama de volta o que restou. A cinza se recompõe: o fôlego volta, as feridas se fecham, e todos acordam junto às brasas. |
| Grupo 2 | O último do grupo cai, e a cinza cobre os olhos de todos. Não há dor, só o peso do luto. Então um estalo de brasa corta o escuro. O último Braseiro costura cada um de volta: fôlego, osso e pele. Todos acordam ao lado do fogo, com o corpo refeito. |
| Grupo 3 | O Ocaso toma o grupo por inteiro, e a Cripta guarda silêncio. Mas o último Braseiro não esqueceu. Ele ergue cada um da fuligem, pedaço a pedaço, como quem devolve um nome. O calor traz o fôlego e fecha as feridas. A Cripta continua à espera. |

### 1.5 Derrota final (sem Braseiro)

| Variante | Texto |
|---|---|
| Solo | Você cai, e o silêncio toma os corredores. Sem um Braseiro aceso, nenhum fogo vem chamar. As portas da Cripta permanecem fechadas atrás de você, e a fuligem cobre o que ficou. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você. |
| Grupo | O último do grupo cai, e o silêncio toma os corredores. Sem um Braseiro aceso, nenhum fogo vem chamar. As portas da Cripta permanecem fechadas atrás dos derrotados, e a fuligem cobre o que ficou. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um. |

### 1.6 Expiração

| Variante | Texto |
|---|---|
| Solo | A Cripta esperou, e o tempo dentro dela correu mais depressa que o seu. As pedras voltaram a se fechar sobre o caminho. A fuligem assentou nos degraus e apagou o rastro de quem passou. Dos passos que não chegaram ao fim, sobrou só o eco. |
| Grupo | A Cripta esperou, e o tempo dentro dela correu mais depressa que o do grupo. As pedras voltaram a se fechar sobre o caminho. A fuligem assentou nos degraus e apagou o rastro de quem passou. Dos passos que não chegaram ao fim, sobrou só o eco. |

### 1.7 Abandono

| Variante | Texto |
|---|---|
| Solo | Ainda dá para voltar. Mas a Cripta não espera por quem a deixa. A fuligem cobre os passos assim que eles se afastam. Se você sair agora, esta incursão se encerra. |
| Grupo | Ainda dá para voltar. Mas a Cripta não espera por quem a deixa. A fuligem cobre os passos assim que eles se afastam. Se você sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você. |

### 1.8 Conclusão

| Variante | Texto |
|---|---|
| Solo | A figura da última câmara silencia. A pressão que ocupava os corredores se desfaz aos poucos. A cinza assenta, e as pedras da Cripta voltam a pesar só o que pesa o tempo. Nenhum nome foi devolvido, mas o caminho ficou livre. Você atravessou o Ocaso e saiu. |
| Grupo | A figura da última câmara silencia. A pressão que ocupava os corredores se desfaz aos poucos. A cinza assenta, e as pedras da Cripta voltam a pesar só o que pesa o tempo. Nenhum nome foi devolvido, mas o caminho ficou livre. O grupo atravessou o Ocaso e saiu. |

---

## 2. Galerias do Vigia (`dungeon.tdo.galerias_vigia`), Ruínas do Vigia

Tom: protocolo, ordem, rotina. Nunca vontade nem ódio.

### 2.1 Entrada

| Variante | Texto |
|---|---|
| Solo | A porta das Galerias do Vigia se fecha atrás de você sem ruído. Abaixo das Ruínas, o ar é seco e parado. As lâmpadas estão apagadas, mas os corredores seguem alinhados, limpos de poeira. Algo ainda mantém tudo em ordem. Você avança dentro de uma rotina que não é sua. |
| Grupo | A porta das Galerias do Vigia se fecha atrás do grupo sem ruído. Abaixo das Ruínas, o ar é seco e parado. As lâmpadas estão apagadas, mas os corredores seguem alinhados, limpos de poeira. Algo ainda mantém tudo em ordem. O grupo avança dentro de uma rotina que não é sua. |

### 2.2 Abertura dos encontros

| # | Encontro | Criaturas | Solo | Grupo |
|---|---|---|---|---|
| 1 | Corredor de Guarda | Vigia Rachado | S1: O corredor segue reto, riscado de rachaduras. Um vigia rachado faz a ronda e vem na sua direção.<br>S2: Rachaduras antigas cortam a pedra. A ronda do vigia rachado cruza o seu caminho, no mesmo passo de sempre.<br>S3: A rotina do corredor não se interrompe. Um vigia rachado o percorre e para diante de você. | G1: O corredor segue reto, riscado de rachaduras. Um vigia rachado faz a ronda e vem na direção do grupo.<br>G2: Rachaduras antigas cortam a pedra. A ronda do vigia rachado cruza o caminho do grupo, no mesmo passo de sempre.<br>G3: A rotina do corredor não se interrompe. Um vigia rachado o percorre e para diante do grupo. |
| 2 | Junção dos Vigias | Vigia Rachado, Custódio Sem Rosto | S1: Dois caminhos se cruzam, e cada um tem o seu posto. Um vigia rachado e um custódio sem rosto fecham a junção diante de você.<br>S2: Na junção, a guarda se divide: o vigia rachado à frente, o custódio sem rosto ao lado. Nenhum dos dois cede passagem a você.<br>S3: Nenhum posto está vago. O vigia rachado e o custódio sem rosto seguem o protocolo, e você é a exceção. | G1: Dois caminhos se cruzam, e cada um tem o seu posto. Um vigia rachado e um custódio sem rosto fecham a junção diante do grupo.<br>G2: Na junção, a guarda se divide: o vigia rachado à frente, o custódio sem rosto ao lado. Nenhum dos dois cede passagem ao grupo.<br>G3: Nenhum posto está vago. O vigia rachado e o custódio sem rosto seguem o protocolo, e o grupo é a exceção. |
| 3 | Vigia Íntegro | Vigia Íntegro | S1: Este vigia não tem uma só rachadura. A guarda dele está inteira, e vem até você.<br>S2: Um vigia íntegro, sem falha na pedra. O protocolo corre nele sem atrito, e o passo é na sua direção.<br>S3: O vigia íntegro avança no compasso exato da ronda. Nada nele hesita diante de você. | G1: Este vigia não tem uma só rachadura. A guarda dele está inteira, e vem até o grupo.<br>G2: Um vigia íntegro, sem falha na pedra. O protocolo corre nele sem atrito, e o passo é na direção do grupo.<br>G3: O vigia íntegro avança no compasso exato da ronda. Nada nele hesita diante do grupo. |
| 4 | Câmara dos Condutores | Preceptor Rachado, 2 Condutores de Guarda | S1: Os condutores de guarda mantêm a câmara em funcionamento. Entre eles, um preceptor rachado tenta restabelecer a ordem, e você a perturba.<br>S2: A câmara trabalha em silêncio, mantida pelos condutores de guarda. O preceptor rachado se volta para você e tenta restabelecer a ordem.<br>S3: Condutores alinhados nas paredes sustentam a câmara. Um preceptor rachado avança para restabelecer a ordem que você quebrou. | G1: Os condutores de guarda mantêm a câmara em funcionamento. Entre eles, um preceptor rachado tenta restabelecer a ordem, e o grupo a perturba.<br>G2: A câmara trabalha em silêncio, mantida pelos condutores de guarda. O preceptor rachado se volta para o grupo e tenta restabelecer a ordem.<br>G3: Condutores alinhados nas paredes sustentam a câmara. Um preceptor rachado avança para restabelecer a ordem que o grupo quebrou. |
| 5 | Custódio do Primeiro Selo | Custódio do Primeiro Selo (e fragmentos de guarda do selo) | S1: O Primeiro Selo está logo adiante, e o corredor se alinha até ele como num desenho antigo. Fragmentos de guarda cercam a pedra em formação exata. O Custódio do Primeiro Selo segue o protocolo que lhe resta. Não há raiva no que ele faz, só rotina, e a rotina agora inclui você. Ele avança para fechar a passagem.<br>S2: Fragmentos de guarda cercam o selo, cada um no posto marcado no chão. O Custódio do Primeiro Selo mantém o seu, como manteve em todos os ciclos anteriores. Ele não pergunta quem você é, porque o protocolo não prevê a pergunta. Algo estala nas juntas dele, e a guarda inteira se ajusta ao mesmo tempo. A ordem antiga se fecha sobre você.<br>S3: Ordem antiga, último posto. O Custódio do Primeiro Selo se move para barrar você, num gesto repetido mil vezes sem testemunha. As lâmpadas seguem apagadas, e mesmo assim tudo está no lugar. Os fragmentos ao redor giram em silêncio, conferindo posições. Nada ali sente, tudo ali cumpre. E o cumprimento agora aponta para você.<br>S4: No fim das Galerias, o Primeiro Selo repousa sob uma luz que não vem de lugar nenhum. O Custódio do Primeiro Selo o guarda como a rotina manda, de passo medido e braços alinhados. Os fragmentos de guarda se erguem do chão ao redor dele, um a um. Você é uma irregularidade, e a rotina tem resposta para irregularidades. Ele vem aplicá-la. | G1: O Primeiro Selo está logo adiante, e o corredor se alinha até ele como num desenho antigo. Fragmentos de guarda cercam a pedra em formação exata. O Custódio do Primeiro Selo segue o protocolo que lhe resta. Não há raiva no que ele faz, só rotina, e a rotina agora inclui o grupo. Ele avança para fechar a passagem.<br>G2: Fragmentos de guarda cercam o selo, cada um no posto marcado no chão. O Custódio do Primeiro Selo mantém o seu, como manteve em todos os ciclos anteriores. Ele não pergunta quem vocês são, porque o protocolo não prevê a pergunta. Algo estala nas juntas dele, e a guarda inteira se ajusta ao mesmo tempo. A ordem antiga se fecha sobre o grupo.<br>G3: Ordem antiga, último posto. O Custódio do Primeiro Selo se move para barrar o grupo, num gesto repetido mil vezes sem testemunha. As lâmpadas seguem apagadas, e mesmo assim tudo está no lugar. Os fragmentos ao redor giram em silêncio, conferindo posições. Nada ali sente, tudo ali cumpre. E o cumprimento agora aponta para o grupo.<br>G4: No fim das Galerias, o Primeiro Selo repousa sob uma luz que não vem de lugar nenhum. O Custódio do Primeiro Selo o guarda como a rotina manda, de passo medido e braços alinhados. Os fragmentos de guarda se erguem do chão ao redor dele, um a um. O grupo é uma irregularidade, e a rotina tem resposta para irregularidades. Ele vem aplicá-la. |

### 2.3 Braseiro

| Variante | Texto |
|---|---|
| Solo | Um fogo pequeno arde onde a pedra fria dá lugar a um canto seco. Nenhuma ronda chega até aqui. O protocolo das Galerias parece não prever essa chama. A luz é irregular, e por isso mesmo viva. Aqui você pode descansar. |
| Grupo | Um fogo pequeno arde onde a pedra fria dá lugar a um canto seco. Nenhuma ronda chega até aqui. O protocolo das Galerias parece não prever essa chama. A luz é irregular, e por isso mesmo viva. Aqui o grupo pode descansar. |

### 2.4 Derrota com Braseiro ativo

| Variante | Texto |
|---|---|
| Solo 1 | Você cai, e a guarda segue em frente, sem pressa e sem pausa. A pedra fria é a última coisa que você sente. Então uma luz irregular atravessa a ordem dos corredores. O último Braseiro traz você de volta: o fôlego retorna, e as feridas se fecham ao calor do fogo. |
| Solo 2 | Você cai, e o protocolo registra a queda como mais um posto vazio. Nada nas Galerias se abala. Mas o último Braseiro arde fora da regra, e é a ele que você volta. A chama recompõe o que a pedra quebrou, e você acorda de fôlego refeito. |
| Solo 3 | Você cai, e a ronda passa por cima do seu silêncio. Longe da ordem, o último Braseiro guarda uma brasa para você. Ela puxa você da pedra fria, devagar, e devolve o calor ao corpo. As feridas se fecham, e as Galerias seguem como estavam. |
| Grupo 1 | O último do grupo cai, e a guarda segue em frente, sem pressa e sem pausa. A pedra fria é a última coisa que todos sentem. Então uma luz irregular atravessa a ordem dos corredores. O último Braseiro traz todos de volta: o fôlego retorna, e as feridas se fecham ao calor do fogo. |
| Grupo 2 | O último do grupo cai, e o protocolo registra a queda como mais um posto vazio. Nada nas Galerias se abala. Mas o último Braseiro arde fora da regra, e é a ele que todos voltam. A chama recompõe o que a pedra quebrou, e todos acordam de fôlego refeito. |
| Grupo 3 | O grupo tomba, e a ronda passa por cima do silêncio. Longe da ordem, o último Braseiro guarda uma brasa para cada um. Ela puxa todos da pedra fria, devagar, e devolve o calor ao corpo. As feridas se fecham, e as Galerias seguem como estavam. |

### 2.5 Derrota final (sem Braseiro)

| Variante | Texto |
|---|---|
| Solo | Você cai, e a guarda retoma a ronda como se nada tivesse passado. Sem um Braseiro aceso, não há retorno. As Galerias se fecham atrás de você, no mesmo compasso de sempre. As recompensas provisórias da incursão foram perdidas. O que você viu aqui fica com você. |
| Grupo | O último do grupo cai, e a guarda retoma a ronda como se nada tivesse passado. Sem um Braseiro aceso, não há retorno. As Galerias se fecham atrás dos derrotados, no mesmo compasso de sempre. As recompensas provisórias da incursão foram perdidas. O que foi visto aqui fica com cada um. |

### 2.6 Expiração

| Variante | Texto |
|---|---|
| Solo | As Galerias não esperam, e o protocolo seguiu sem ninguém para cumpri-lo diante dele. As passagens se fecharam, uma a uma. A poeira voltou aos corredores na ordem em que saiu. Não restou sinal de que você esteve ali. |
| Grupo | As Galerias não esperam, e o protocolo seguiu sem ninguém para cumpri-lo diante dele. As passagens se fecharam, uma a uma. A poeira voltou aos corredores na ordem em que saiu. Não restou sinal de que o grupo esteve ali. |

### 2.7 Abandono

| Variante | Texto |
|---|---|
| Solo | Ainda dá para voltar. Mas as Galerias não guardam lugar para quem sai. O posto de quem parte é fechado, e a ronda segue. Se você deixá-las agora, esta incursão se encerra. |
| Grupo | Ainda dá para voltar. Mas as Galerias não guardam lugar para quem sai. O posto de quem parte é fechado, e a ronda segue. Se você deixá-las agora, a sua incursão se encerra, e a expedição dos demais continua sem você. |

### 2.8 Conclusão

| Variante | Texto |
|---|---|
| Solo | O Custódio do Primeiro Selo para. Pela primeira vez, a ronda não recomeça. A pressão da ordem antiga cede nos corredores, e as Galerias voltam ao silêncio. Nenhuma voz ordena que você fique. Você saiu delas com o que veio buscar. |
| Grupo | O Custódio do Primeiro Selo para. Pela primeira vez, a ronda não recomeça. A pressão da ordem antiga cede nos corredores, e as Galerias voltam ao silêncio. Nenhuma voz ordena que o grupo fique. O grupo saiu delas com o que veio buscar. |

---

## 3. Fosso das Raízes (`dungeon.vde.fosso_raizes`), Vales dos Enforcados. Texto inventado.

Local de entrada: Mata Suspensa. Tom: cordas, nós, raízes sobre o vazio, queda e sustentação. Marcas de passagem como linguagem prática (Bíblia), sem magia.

### 3.1 Entrada

| Variante | Texto |
|---|---|
| Solo | A passarela range sob os seus pés, e o Fosso das Raízes se abre abaixo da Mata Suspensa. Raízes cruzam o vazio como cordas esticadas. Em cada nó amarrado, alguém deixou uma marca de passagem. Lá embaixo, a escuridão não mostra fundo. Você segue pelo único caminho que ainda sustenta peso. |
| Grupo | A passarela range sob os pés do grupo, e o Fosso das Raízes se abre abaixo da Mata Suspensa. Raízes cruzam o vazio como cordas esticadas. Em cada nó amarrado, alguém deixou uma marca de passagem. Lá embaixo, a escuridão não mostra fundo. O grupo segue pelo único caminho que ainda sustenta peso. |

### 3.2 Abertura dos encontros

| # | Encontro | Criaturas | Solo | Grupo |
|---|---|---|---|---|
| 1 | Passagem Pendente | Aranha de Cipó | S1: A passagem pende de fios e cipós. Uma aranha de cipó desce por eles até você.<br>S2: Um fio vibra sob os seus pés. A aranha de cipó já sabe que você chegou.<br>S3: Cipós cruzam o caminho como uma teia aberta. A aranha de cipó se move por eles em sua direção. | G1: A passagem pende de fios e cipós. Uma aranha de cipó desce por eles até o grupo.<br>G2: Um fio vibra sob os pés do grupo. A aranha de cipó já sabe que ele chegou.<br>G3: Cipós cruzam o caminho como uma teia aberta. A aranha de cipó se move por eles em direção ao grupo. |
| 2 | Emaranhado Inferior | Aranha de Cipó, Peregrino Enredado | S1: No emaranhado, as raízes seguram um peregrino enredado. Uma aranha de cipó cuida do que prendeu e avança sobre você.<br>S2: Raiz sobre raiz, e um peregrino enredado no meio. A aranha de cipó se aproxima de você.<br>S3: O emaranhado aperta de todos os lados. Um peregrino enredado e uma aranha de cipó fecham a passagem diante de você. | G1: No emaranhado, as raízes seguram um peregrino enredado. Uma aranha de cipó cuida do que prendeu e avança sobre o grupo.<br>G2: Raiz sobre raiz, e um peregrino enredado no meio. A aranha de cipó se aproxima do grupo.<br>G3: O emaranhado aperta de todos os lados. Um peregrino enredado e uma aranha de cipó fecham a passagem diante do grupo. |
| 3 | Tecelã do Fosso | Tecelã do Fosso | S1: Fios grossos descem do alto. A Tecelã do Fosso trabalha a trama e puxa você para ela.<br>S2: O ar do fosso é feito de fio. A Tecelã do Fosso espera no centro da trama, e você está nela.<br>S3: Cada corda do vão responde a um toque seu. A Tecelã do Fosso puxa o fio. | G1: Fios grossos descem do alto. A Tecelã do Fosso trabalha a trama e puxa o grupo para ela.<br>G2: O ar do fosso é feito de fio. A Tecelã do Fosso espera no centro da trama, e o grupo está nela.<br>G3: Cada corda do vão responde a um toque do grupo. A Tecelã do Fosso puxa o fio. |
| 4 | Coração do Emaranhado | Casca Errante, 3 Nós Pulsantes | S1: Três nós de raiz pulsam em volta da câmara. Uma casca errante se desloca entre eles, rumo a você.<br>S2: O emaranhado bate como um pulso lento. A casca errante guarda os nós pulsantes e fecha o caminho diante de você.<br>S3: Nós de raiz latejam na penumbra. A casca errante caminha sobre o que eles sustentam, e vem até você. | G1: Três nós de raiz pulsam em volta da câmara. Uma casca errante se desloca entre eles, rumo ao grupo.<br>G2: O emaranhado bate como um pulso lento. A casca errante guarda os nós pulsantes e fecha o caminho diante do grupo.<br>G3: Nós de raiz latejam na penumbra. A casca errante caminha sobre o que eles sustentam, e vem até o grupo. |
| 5 | O Que Pende | O Que Pende (e Raízes de Sustentação) | S1: Do alto, O Que Pende desce sobre o vão, devagar, sustentado por cordas de raiz que rangem no escuro. O ar sobe do fundo, úmido e frio. As raízes que o seguram se estendem pela passarela como braços sem pressa. Você sente o chão tremer a cada nó que se solta. Ele pende a poucos passos, e o vão inteiro se inclina para você.<br>S2: O fundo do Fosso é feito de cordas, e O Que Pende balança no meio delas como um peso esquecido. Cada raiz que o sustenta vibra, e a vibração corre pela passarela até os seus pés. Embaixo dele não há chão, só a escuridão que não mostra fundo. Ele gira devagar e encontra você ao alcance. As raízes começam a se esticar.<br>S3: A última passarela termina no vão, e O Que Pende o ocupa por inteiro. Folhas secas caem do corpo dele e demoram a sumir lá embaixo. As raízes de sustentação se enrolam nas vigas, testando a firmeza de cada uma. Ele se volta para você com o balanço lento de quem nunca precisou de chão firme. O vão fica estreito de repente.<br>S4: Algo enorme pende do teto do Fosso, preso por raízes grossas como mastros. O Que Pende não tem pressa, porque nada o puxa para baixo e nada o faz subir. As marcas de passagem deixadas nos nós antigos terminam aqui, aos pés dele. Você pisa onde ninguém voltou para anotar. As raízes se soltam do alto e descem em direção a você. | G1: Do alto, O Que Pende desce sobre o vão, devagar, sustentado por cordas de raiz que rangem no escuro. O ar sobe do fundo, úmido e frio. As raízes que o seguram se estendem pela passarela como braços sem pressa. O grupo sente o chão tremer a cada nó que se solta. Ele pende a poucos passos, e o vão inteiro se inclina para o grupo.<br>G2: O fundo do Fosso é feito de cordas, e O Que Pende balança no meio delas como um peso esquecido. Cada raiz que o sustenta vibra, e a vibração corre pela passarela até os pés do grupo. Embaixo dele não há chão, só a escuridão que não mostra fundo. Ele gira devagar e encontra o grupo ao alcance. As raízes começam a se esticar.<br>G3: A última passarela termina no vão, e O Que Pende o ocupa por inteiro. Folhas secas caem do corpo dele e demoram a sumir lá embaixo. As raízes de sustentação se enrolam nas vigas, testando a firmeza de cada uma. Ele se volta para o grupo com o balanço lento de quem nunca precisou de chão firme. O vão fica estreito de repente.<br>G4: Algo enorme pende do teto do Fosso, preso por raízes grossas como mastros. O Que Pende não tem pressa, porque nada o puxa para baixo e nada o faz subir. As marcas de passagem deixadas nos nós antigos terminam aqui, aos pés dele. O grupo pisa onde ninguém voltou para anotar. As raízes se soltam do alto e descem em direção ao grupo. |

### 3.3 Braseiro

| Variante | Texto |
|---|---|
| Solo | Um fogo pequeno arde num nó de raízes secas. A brasa não alcança o fundo do Fosso, mas segura a escuridão à distância. As cordas ao redor param de balançar. Por um momento, nada puxa para baixo. Aqui você pode descansar. |
| Grupo | Um fogo pequeno arde num nó de raízes secas. A brasa não alcança o fundo do Fosso, mas segura a escuridão à distância. As cordas ao redor param de balançar. Por um momento, nada puxa para baixo. Aqui o grupo pode descansar. |

### 3.4 Derrota com Braseiro ativo

| Variante | Texto |
|---|---|
| Solo 1 | Você cai, e o Fosso recebe você sem fazer ruído. A queda é longa, até que uma corda se estica e segura. Acima, o último Braseiro ainda arde, e o fogo puxa você de volta, nó a nó. O fôlego retorna, as feridas se fecham, e você abre os olhos junto às brasas. |
| Solo 2 | Você escorrega da passarela, e o vazio é largo e frio. Nenhuma raiz o alcança, até que uma brasa clareia lá no alto. O último Braseiro lança um fio de calor e iça você pela escuridão. Quando o chão volta, o corpo está refeito. |
| Solo 3 | Você cai, e as raízes do Fosso se fecham sobre o seu silêncio. Mas um nó ainda guarda fogo, e o último Braseiro o chama. Ele desata você da escuridão, laço por laço, e o fôlego volta com o calor. As feridas se fecham, e o Fosso espera. |
| Grupo 1 | O último do grupo cai, e o Fosso recebe todos sem fazer ruído. A queda é longa, até que uma corda se estica e segura. Acima, o último Braseiro ainda arde, e o fogo puxa todos de volta, nó a nó. O fôlego retorna, as feridas se fecham, e os olhos se abrem junto às brasas. |
| Grupo 2 | O grupo escorrega da passarela, e o vazio é largo e frio. Nenhuma raiz o alcança, até que uma brasa clareia lá no alto. O último Braseiro lança um fio de calor e iça todos pela escuridão. Quando o chão volta, os corpos estão refeitos. |
| Grupo 3 | O último do grupo cai, e as raízes do Fosso se fecham sobre o silêncio. Mas um nó ainda guarda fogo, e o último Braseiro o chama. Ele desata cada um da escuridão, laço por laço, e o fôlego volta com o calor. As feridas se fecham, e o Fosso espera. |

### 3.5 Derrota final (sem Braseiro)

| Variante | Texto |
|---|---|
| Solo | Você cai, e nenhuma corda se estica para segurar. Sem um Braseiro aceso, o Fosso não devolve o que recebe. A passarela se refaz sobre o vazio, como se ninguém a tivesse pisado. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você. |
| Grupo | O último do grupo cai, e nenhuma corda se estica para segurar. Sem um Braseiro aceso, o Fosso não devolve o que recebe. A passarela se refaz sobre o vazio, como se ninguém a tivesse pisado. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um. |

### 3.6 Expiração

| Variante | Texto |
|---|---|
| Solo | O Fosso esperou, e as raízes não esperam ninguém. Os nós se apertaram sobre o caminho, um depois do outro. A passarela voltou a ser só raiz e vazio. A marca da sua passagem ficou no último nó, e mais nada. |
| Grupo | O Fosso esperou, e as raízes não esperam ninguém. Os nós se apertaram sobre o caminho, um depois do outro. A passarela voltou a ser só raiz e vazio. A marca da passagem do grupo ficou no último nó, e mais nada. |

### 3.7 Abandono

| Variante | Texto |
|---|---|
| Solo | Ainda dá para subir. Mas o Fosso não segura a corda de quem se solta. Cada nó que você deixa para trás se aperta de novo. Se sair agora, esta incursão se encerra. |
| Grupo | Ainda dá para subir. Mas o Fosso não segura a corda de quem se solta. Cada nó que você deixa para trás se aperta de novo. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você. |

### 3.8 Conclusão

| Variante | Texto |
|---|---|
| Solo | O Que Pende afrouxa e cede. As cordas do Fosso perdem a tensão, uma a uma, e se calam. O vão volta a ser só altura e escuro. A Mata Suspensa respira acima, e as passarelas seguram de novo. Você subiu do Fosso com o que veio buscar. |
| Grupo | O Que Pende afrouxa e cede. As cordas do Fosso perdem a tensão, uma a uma, e se calam. O vão volta a ser só altura e escuro. A Mata Suspensa respira acima, e as passarelas seguram de novo. O grupo subiu do Fosso com o que veio buscar. |

---

## 4. Santuário do Nó Antigo (`dungeon.vde.santuario_no_antigo`), Vales dos Enforcados. Texto inventado.

Local de entrada: Claustro das Raízes. Tom: pedra asteriana e raiz disputando o mesmo volume. "Santuário" é nome moderno; nada de fé nem culto.

### 4.1 Entrada

| Variante | Texto |
|---|---|
| Solo | Você desce pelo Claustro das Raízes até o Santuário do Nó Antigo. O nome é moderno, e a estrutura é bem mais velha. Pedra lavrada e raiz viva dividem o mesmo espaço, e nenhuma das duas cede. As raízes passam por dentro das paredes como se sempre tivessem estado ali. Algo ainda protege o que elas apertam. |
| Grupo | O grupo desce pelo Claustro das Raízes até o Santuário do Nó Antigo. O nome é moderno, e a estrutura é bem mais velha. Pedra lavrada e raiz viva dividem o mesmo espaço, e nenhuma das duas cede. As raízes passam por dentro das paredes como se sempre tivessem estado ali. Algo ainda protege o que elas apertam. |

### 4.2 Abertura dos encontros

| # | Encontro | Criaturas | Solo | Grupo |
|---|---|---|---|---|
| 1 | Galeria Estrangulada | Vigia Enraizado | S1: A galeria está estrangulada por raízes. Um vigia enraizado ainda ocupa o posto e se volta para você.<br>S2: Pedra e raiz apertam o corredor. O vigia enraizado não se afasta, e barra o seu caminho.<br>S3: Raízes cobrem a ronda do vigia enraizado, mas o passo dele continua o mesmo, rumo a você. | G1: A galeria está estrangulada por raízes. Um vigia enraizado ainda ocupa o posto e se volta para o grupo.<br>G2: Pedra e raiz apertam o corredor. O vigia enraizado não se afasta, e barra o caminho do grupo.<br>G3: Raízes cobrem a ronda do vigia enraizado, mas o passo dele continua o mesmo, rumo ao grupo. |
| 2 | Câmara Invadida | Vigia Enraizado, Casca Errante | S1: As raízes invadiram a câmara. Um vigia enraizado guarda o que resta, e uma casca errante vem até você.<br>S2: Na câmara invadida, a pedra perde espaço. O vigia enraizado e a casca errante se movem juntos contra você.<br>S3: A raiz entrou onde nem a porta deixava. Um vigia enraizado e uma casca errante fecham o seu caminho. | G1: As raízes invadiram a câmara. Um vigia enraizado guarda o que resta, e uma casca errante vem até o grupo.<br>G2: Na câmara invadida, a pedra perde espaço. O vigia enraizado e a casca errante se movem juntos contra o grupo.<br>G3: A raiz entrou onde nem a porta deixava. Um vigia enraizado e uma casca errante fecham o caminho do grupo. |
| 3 | Custódio Enredado | Custódio Enredado | S1: Um custódio enredado se ergue entre as raízes. Elas o prendem e o sustentam ao mesmo tempo, e ele avança para você.<br>S2: O Custódio Enredado mantém o posto, preso numa trama de raiz e pedra. Você entra no alcance dele.<br>S3: Raízes cruzam o corpo do custódio enredado. Ele vem mesmo assim, na sua direção. | G1: Um custódio enredado se ergue entre as raízes. Elas o prendem e o sustentam ao mesmo tempo, e ele avança para o grupo.<br>G2: O Custódio Enredado mantém o posto, preso numa trama de raiz e pedra. O grupo entra no alcance dele.<br>G3: Raízes cruzam o corpo do custódio enredado. Ele vem mesmo assim, na direção do grupo. |
| 4 | Câmara das Quatro Raízes | Prelado Enraizado, 4 Raízes de Contenção | S1: Quatro raízes grossas cruzam a câmara. O Prelado Enraizado ocupa o centro delas e se volta para você.<br>S2: A câmara é sustentada por quatro raízes. O prelado enraizado se move entre elas até você.<br>S3: As raízes de contenção seguram o teto. O prelado enraizado avança por baixo delas, rumo a você. | G1: Quatro raízes grossas cruzam a câmara. O Prelado Enraizado ocupa o centro delas e se volta para o grupo.<br>G2: A câmara é sustentada por quatro raízes. O prelado enraizado se move entre elas até o grupo.<br>G3: As raízes de contenção seguram o teto. O prelado enraizado avança por baixo delas, rumo ao grupo. |
| 5 | Guardião do Nó Antigo | Guardião do Nó Antigo (e Selos Radiculares) | S1: No ponto mais fundo, as raízes se juntam num nó tão grosso que a câmara parece ter crescido em torno dele. Pedra lavrada e madeira viva se espremem sem ceder uma à outra. O Guardião do Nó Antigo protege o que o nó prende, como sempre fez. Selos de raiz brilham fraco no chão ao redor dele. Ele se desloca e vem até você, pisando devagar sobre as raízes.<br>S2: O Nó Antigo pesa sobre a última câmara, e cada raiz que entra nele parece vir de um lugar diferente. O ar tem cheiro de seiva velha e de pedra molhada. O Guardião do Nó Antigo se desprende do nó com um estalo seco de madeira. Os selos radiculares no chão se acendem, um por um. Ele se desloca para barrar você, e a câmara aperta.<br>S3: Selos de raiz marcam o chão em círculos que ninguém desenhou. O Guardião do Nó Antigo espera sobre eles, imóvel, com a casca marcada por anos sem conta. Você pisa no limite do primeiro selo, e a madeira estala em resposta. Fios de raiz se levantam da pedra, atentos. A espera dele acaba onde começa o passo de você.<br>S4: A última câmara do Santuário é um só nó: raízes, pedra e sombra enroscadas. O Guardião do Nó Antigo é feito desse mesmo emaranhado e não se distingue dele até se mexer. Quando se mexe, o chão inteiro acompanha. Ele protege o que o nó guarda, sem que ninguém saiba mais o quê. Agora o peso lento dele recai sobre você. | G1: No ponto mais fundo, as raízes se juntam num nó tão grosso que a câmara parece ter crescido em torno dele. Pedra lavrada e madeira viva se espremem sem ceder uma à outra. O Guardião do Nó Antigo protege o que o nó prende, como sempre fez. Selos de raiz brilham fraco no chão ao redor dele. Ele se desloca e vem até o grupo, pisando devagar sobre as raízes.<br>G2: O Nó Antigo pesa sobre a última câmara, e cada raiz que entra nele parece vir de um lugar diferente. O ar tem cheiro de seiva velha e de pedra molhada. O Guardião do Nó Antigo se desprende do nó com um estalo seco de madeira. Os selos radiculares no chão se acendem, um por um. Ele se desloca para barrar o grupo, e a câmara aperta.<br>G3: Selos de raiz marcam o chão em círculos que ninguém desenhou. O Guardião do Nó Antigo espera sobre eles, imóvel, com a casca marcada por anos sem conta. O grupo pisa no limite do primeiro selo, e a madeira estala em resposta. Fios de raiz se levantam da pedra, atentos. A espera dele acaba onde começa o passo do grupo.<br>G4: A última câmara do Santuário é um só nó: raízes, pedra e sombra enroscadas. O Guardião do Nó Antigo é feito desse mesmo emaranhado e não se distingue dele até se mexer. Quando se mexe, o chão inteiro acompanha. Ele protege o que o nó guarda, sem que ninguém saiba mais o quê. Agora o peso lento dele recai sobre o grupo. |

### 4.3 Braseiro

| Variante | Texto |
|---|---|
| Solo | Um fogo baixo arde entre duas raízes grossas. A pedra velha guarda o calor sem pedir nada em troca. O Nó Antigo continua adiante, mas aqui o ar é só ar. Raiz e brasa ficam lado a lado em silêncio. Aqui você pode descansar. |
| Grupo | Um fogo baixo arde entre duas raízes grossas. A pedra velha guarda o calor sem pedir nada em troca. O Nó Antigo continua adiante, mas aqui o ar é só ar. Raiz e brasa ficam lado a lado em silêncio. Aqui o grupo pode descansar. |

### 4.4 Derrota com Braseiro ativo

| Variante | Texto |
|---|---|
| Solo 1 | Você cai, e as raízes se fecham sobre você como mãos de madeira. Por um tempo, só há pressão e escuro. Então o calor chega, de longe, de um fogo que nunca se apagou. O último Braseiro puxa você de volta pela terra: o fôlego retorna, as feridas se fecham, e você desperta ao lado das brasas. |
| Solo 2 | Você cai, e a pedra do Santuário esfria sob o seu peso. As raízes seguram você, mas não apertam. Então uma brasa distante afrouxa cada fio. O último Braseiro desenterra você do escuro, e o corpo volta ao calor, refeito. |
| Solo 3 | Você cai, e o Nó Antigo guarda você em silêncio. O tempo ali é de raiz, lento e sem pressa. Mas o último Braseiro tem um tempo mais curto, e é esse que vence. O fogo traz você à superfície, com o fôlego de volta e as feridas fechadas. |
| Grupo 1 | O último do grupo cai, e as raízes se fecham sobre todos como mãos de madeira. Por um tempo, só há pressão e escuro. Então o calor chega, de longe, de um fogo que nunca se apagou. O último Braseiro puxa todos de volta pela terra: o fôlego retorna, as feridas se fecham, e todos despertam ao lado das brasas. |
| Grupo 2 | O último do grupo cai, e a pedra do Santuário esfria sob o peso de todos. As raízes seguram, mas não apertam. Então uma brasa distante afrouxa cada fio. O último Braseiro desenterra o grupo do escuro, e os corpos voltam ao calor, refeitos. |
| Grupo 3 | O grupo cai, e o Nó Antigo o guarda em silêncio. O tempo ali é de raiz, lento e sem pressa. Mas o último Braseiro tem um tempo mais curto, e é esse que vence. O fogo traz todos à superfície, com o fôlego de volta e as feridas fechadas. |

### 4.5 Derrota final (sem Braseiro)

| Variante | Texto |
|---|---|
| Solo | Você cai, e as raízes se fecham sobre o corredor. Sem um Braseiro aceso, nenhum calor chega até você. O Santuário volta ao seu peso, pedra e raiz, sem testemunhas. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você. |
| Grupo | O último do grupo cai, e as raízes se fecham sobre o corredor. Sem um Braseiro aceso, nenhum calor chega até eles. O Santuário volta ao seu peso, pedra e raiz, sem testemunhas. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um. |

### 4.6 Expiração

| Variante | Texto |
|---|---|
| Solo | O Santuário esperou, e as raízes cresceram no tempo que você deixou. As galerias se apertaram sobre o caminho. A pedra e a raiz fecharam o espaço de novo, sem pressa. Da sua passagem, restou apenas uma marca no chão úmido. |
| Grupo | O Santuário esperou, e as raízes cresceram no tempo que o grupo deixou. As galerias se apertaram sobre o caminho. A pedra e a raiz fecharam o espaço de novo, sem pressa. Da passagem do grupo, restou apenas uma marca no chão úmido. |

### 4.7 Abandono

| Variante | Texto |
|---|---|
| Solo | Ainda dá para voltar ao Claustro. Mas as raízes fecham atrás de quem parte. O caminho que você abriu aqui não fica aberto. Se sair agora, esta incursão se encerra. |
| Grupo | Ainda dá para voltar ao Claustro. Mas as raízes fecham atrás de quem parte. O caminho que você abriu aqui não fica aberto. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você. |

### 4.8 Conclusão

| Variante | Texto |
|---|---|
| Solo | O Guardião do Nó Antigo cede, e o nó se afrouxa. As raízes recuam um palmo da pedra, devagar. O Santuário respira pela primeira vez em muito tempo. A estrutura segue de pé, sem dono. Você deixou o Nó Antigo com o que veio buscar. |
| Grupo | O Guardião do Nó Antigo cede, e o nó se afrouxa. As raízes recuam um palmo da pedra, devagar. O Santuário respira pela primeira vez em muito tempo. A estrutura segue de pé, sem dono. O grupo deixou o Nó Antigo com o que veio buscar. |

---

## 5. Galerias do Meridiano (`dungeon.nareth.galerias_meridiano`), Planícies de Nareth. Texto inventado.

Local de entrada: Canais Secos. Tom: distribuição, manutenção, circuito. Tudo retorna fisicamente ao mesmo eixo; sem loop consciente.

### 5.1 Entrada

| Variante | Texto |
|---|---|
| Solo | Dos Canais Secos, uma comporta antiga leva você às Galerias do Meridiano. Abaixo da planície, tubos e trilhos correm em linhas retas demais. São redes de distribuição e manutenção, ainda no lugar. Os corredores se curvam e voltam ao ponto de onde saíram. Você entra num circuito que sempre fecha. |
| Grupo | Dos Canais Secos, uma comporta antiga leva o grupo às Galerias do Meridiano. Abaixo da planície, tubos e trilhos correm em linhas retas demais. São redes de distribuição e manutenção, ainda no lugar. Os corredores se curvam e voltam ao ponto de onde saíram. O grupo entra num circuito que sempre fecha. |

### 5.2 Abertura dos encontros

| # | Encontro | Criaturas | Solo | Grupo |
|---|---|---|---|---|
| 1 | Corredor de Serviço | Escaravelho de Canal | S1: O corredor de serviço é estreito e seco. Um escaravelho de canal se arrasta pelo trilho até você.<br>S2: Algo raspa a calha de manutenção. O escaravelho de canal bloqueia o corredor diante de você.<br>S3: Pó de canal no chão do serviço. O escaravelho de canal segue o trilho de sempre, e ele passa por você. | G1: O corredor de serviço é estreito e seco. Um escaravelho de canal se arrasta pelo trilho até o grupo.<br>G2: Algo raspa a calha de manutenção. O escaravelho de canal bloqueia o corredor diante do grupo.<br>G3: Pó de canal no chão do serviço. O escaravelho de canal segue o trilho de sempre, e ele passa pelo grupo. |
| 2 | Junção Circular | Errante das Valas, Escaravelho de Canal | S1: A junção circular reúne todos os caminhos. Um errante das valas e um escaravelho de canal guardam a volta, e você a cruza.<br>S2: Quem entra na junção tende a sair onde entrou. O errante das valas e o escaravelho de canal esperam por você.<br>S3: Os trilhos se cruzam em círculo. Um errante das valas se aproxima de você, e um escaravelho de canal o acompanha. | G1: A junção circular reúne todos os caminhos. Um errante das valas e um escaravelho de canal guardam a volta, e o grupo a cruza.<br>G2: Quem entra na junção tende a sair onde entrou. O errante das valas e o escaravelho de canal esperam pelo grupo.<br>G3: Os trilhos se cruzam em círculo. Um errante das valas se aproxima do grupo, e um escaravelho de canal o acompanha. |
| 3 | Escavador do Eixo | Escavador do Eixo | S1: Uma broca antiga rasga o piso. O Escavador do Eixo trabalha sem parar, e vira a broca para você.<br>S2: O Escavador do Eixo abre um novo canal na pedra. Ninguém pediu esse corte, e ele chega até você.<br>S3: A galeria treme ao ritmo do escavador do eixo. A broca gira e aponta para você. | G1: Uma broca antiga rasga o piso. O Escavador do Eixo trabalha sem parar, e vira a broca para o grupo.<br>G2: O Escavador do Eixo abre um novo canal na pedra. Ninguém pediu esse corte, e ele chega até o grupo.<br>G3: A galeria treme ao ritmo do escavador do eixo. A broca gira e aponta para o grupo. |
| 4 | Circuito Marcado | Casco Invertido, 3 Balizas de Serviço | S1: Três balizas de serviço marcam o circuito. Um casco invertido anda em volta delas e se volta para você.<br>S2: O circuito está marcado, ponto a ponto. O casco invertido segue as balizas de serviço até o seu lado.<br>S3: As balizas piscam em ordem. O casco invertido caminha ao contrário do trilho, contra você. | G1: Três balizas de serviço marcam o circuito. Um casco invertido anda em volta delas e se volta para o grupo.<br>G2: O circuito está marcado, ponto a ponto. O casco invertido segue as balizas de serviço até o lado do grupo.<br>G3: As balizas piscam em ordem. O casco invertido caminha ao contrário do trilho, contra o grupo. |
| 5 | O Que Retorna | O Que Retorna (e Marcos de Retorno) | S1: Os circuitos terminam onde começam, e a última junção reúne todos eles num só ponto. Marcos de retorno gastos cercam o lugar, polidos por rotas que sempre voltam. O Que Retorna ocupa esse ponto como se nunca o tivesse deixado. Os canais ao redor vibram em ritmo de máquina antiga. Ele se move, e o caminho dele termina em você.<br>S2: Marcos de retorno cercam a última junção, cada um marcado com a mesma volta repetida. O Que Retorna volta ao mesmo lugar, e você está nele. O ar cheira a metal frio e a óleo parado. Os trilhos sob os seus pés guincham ao serem tocados. Cada passo dele reaparece onde o anterior terminou, sempre mais perto.<br>S3: O corredor fecha o círculo, e O Que Retorna já está de volta, diante de você. Tubos e trilhos correm em linhas retas demais, e todas elas vêm dar ali. Nada na sala parece ter começado ou terminado. Há só o ponto onde tudo se encontra e o que o ocupa. Ele avança, e o círculo se estreita.<br>S4: Na junção final, as redes de distribuição se cruzam e se devolvem. O Que Retorna fica no centro desse cruzamento, de volta ao ponto de partida mais uma vez. A comporta atrás de você se fecha com o mesmo ruído de quando abriu. Os marcos de retorno acendem em sequência, um após o outro. Quando o último acende, ele vai até você. | G1: Os circuitos terminam onde começam, e a última junção reúne todos eles num só ponto. Marcos de retorno gastos cercam o lugar, polidos por rotas que sempre voltam. O Que Retorna ocupa esse ponto como se nunca o tivesse deixado. Os canais ao redor vibram em ritmo de máquina antiga. Ele se move, e o caminho dele termina em o grupo.<br>G2: Marcos de retorno cercam a última junção, cada um marcado com a mesma volta repetida. O Que Retorna volta ao mesmo lugar, e o grupo está nele. O ar cheira a metal frio e a óleo parado. Os trilhos sob os pés do grupo guincham ao serem tocados. Cada passo dele reaparece onde o anterior terminou, sempre mais perto.<br>G3: O corredor fecha o círculo, e O Que Retorna já está de volta, diante do grupo. Tubos e trilhos correm em linhas retas demais, e todas elas vêm dar ali. Nada na sala parece ter começado ou terminado. Há só o ponto onde tudo se encontra e o que o ocupa. Ele avança, e o círculo se estreita.<br>G4: Na junção final, as redes de distribuição se cruzam e se devolvem. O Que Retorna fica no centro desse cruzamento, de volta ao ponto de partida mais uma vez. A comporta atrás do grupo se fecha com o mesmo ruído de quando abriu. Os marcos de retorno acendem em sequência, um após o outro. Quando o último acende, ele vai até o grupo. |

### 5.3 Braseiro

| Variante | Texto |
|---|---|
| Solo | Um fogo baixo arde na junção, no ponto em que os trilhos se encontram. Nenhuma ronda de manutenção passa por aqui agora. O ruído dos tubos se afasta, e o ar fica parado. Por um instante, o circuito não pede nada. Aqui você pode descansar. |
| Grupo | Um fogo baixo arde na junção, no ponto em que os trilhos se encontram. Nenhuma ronda de manutenção passa por aqui agora. O ruído dos tubos se afasta, e o ar fica parado. Por um instante, o circuito não pede nada. Aqui o grupo pode descansar. |

### 5.4 Derrota com Braseiro ativo

| Variante | Texto |
|---|---|
| Solo 1 | Você cai, e as Galerias seguem o circuito sem você. Os tubos zumbem num ritmo igual, e a volta mais longa leva você. O trilho se curva e devolve o que carregou: você chega ao último Braseiro, onde o fogo ainda arde. O fôlego retorna, as feridas se fecham, e você acorda ao calor da junção. |
| Solo 2 | Você cai, e o circuito conta mais uma volta. A pedra gira, o escuro gira, e nenhum ponto é fixo. Só o último Braseiro permanece no mesmo lugar. O fogo chama, e o trilho traz você de volta a ele, com o corpo refeito. |
| Solo 3 | Você cai, e uma comporta se fecha atrás do seu silêncio. A água seca, os tubos calam. Então o último Braseiro acende o canal de volta. O calor corre pelo trilho, encontra você e devolve o fôlego. As feridas se fecham no ponto de onde tudo parte. |
| Grupo 1 | O último do grupo cai, e as Galerias seguem o circuito sem eles. Os tubos zumbem num ritmo igual, e a volta mais longa leva todos. O trilho se curva e devolve o que carregou: o grupo chega ao último Braseiro, onde o fogo ainda arde. O fôlego retorna, as feridas se fecham, e todos acordam ao calor da junção. |
| Grupo 2 | O último do grupo cai, e o circuito conta mais uma volta. A pedra gira, o escuro gira, e nenhum ponto é fixo. Só o último Braseiro permanece no mesmo lugar. O fogo chama, e o trilho traz todos de volta a ele, com os corpos refeitos. |
| Grupo 3 | O grupo cai, e uma comporta se fecha atrás do silêncio. A água seca, os tubos calam. Então o último Braseiro acende o canal de volta. O calor corre pelo trilho, encontra cada um e devolve o fôlego. As feridas se fecham no ponto de onde tudo parte. |

### 5.5 Derrota final (sem Braseiro)

| Variante | Texto |
|---|---|
| Solo | Você cai, e os trilhos continuam sem desvio. Sem um Braseiro aceso, o circuito não tem para onde devolver você. As comportas se fecham atrás, uma depois da outra. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você. |
| Grupo | O último do grupo cai, e os trilhos continuam sem desvio. Sem um Braseiro aceso, o circuito não tem para onde devolver ninguém. As comportas se fecham atrás dos derrotados, uma depois da outra. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um. |

### 5.6 Expiração

| Variante | Texto |
|---|---|
| Solo | As Galerias esperaram, e o circuito completou mais uma volta sem você. Os trilhos voltaram ao ponto de partida. A comporta se fechou sobre o corredor de serviço. Do seu caminho, restou apenas poeira na calha. |
| Grupo | As Galerias esperaram, e o circuito completou mais uma volta sem o grupo. Os trilhos voltaram ao ponto de partida. A comporta se fechou sobre o corredor de serviço. Do caminho do grupo, restou apenas poeira na calha. |

### 5.7 Abandono

| Variante | Texto |
|---|---|
| Solo | Ainda dá para voltar. Mas as Galerias fecham o circuito sem esperar por quem sai. O trilho segue, igual, depois que você parte. Se sair agora, esta incursão se encerra. |
| Grupo | Ainda dá para voltar. Mas as Galerias fecham o circuito sem esperar por quem sai. O trilho segue, igual, depois que você parte. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você. |

### 5.8 Conclusão

| Variante | Texto |
|---|---|
| Solo | O Que Retorna não volta mais. O último circuito se desfaz, e os trilhos perdem o rumo. As Galerias do Meridiano ficam em silêncio, sem a volta de sempre. A comporta se abre para a luz seca de Nareth. Você saiu delas com o que veio buscar. |
| Grupo | O Que Retorna não volta mais. O último circuito se desfaz, e os trilhos perdem o rumo. As Galerias do Meridiano ficam em silêncio, sem a volta de sempre. A comporta se abre para a luz seca de Nareth. O grupo saiu delas com o que veio buscar. |

---

## 6. Observatório Afundado (`dungeon.nareth.observatorio_afundado`), Planícies de Nareth. Texto inventado.

Local de entrada: Observatório do Eixo. Tom: prumo, medida, inclinação, comparação. Não é astronômico (Bíblia).

### 6.1 Entrada

| Variante | Texto |
|---|---|
| Solo | Do Observatório do Eixo, uma escada inclinada leva você ao Observatório Afundado. O setor inferior ficou soterrado e torto, como se a pedra tivesse perdido o prumo. Aqui se mediam e se comparavam referências, e as marcas ainda estão nas paredes. Nenhuma concorda com a outra. Você desce medindo cada passo. |
| Grupo | Do Observatório do Eixo, uma escada inclinada leva o grupo ao Observatório Afundado. O setor inferior ficou soterrado e torto, como se a pedra tivesse perdido o prumo. Aqui se mediam e se comparavam referências, e as marcas ainda estão nas paredes. Nenhuma concorda com a outra. O grupo desce medindo cada passo. |

### 6.2 Abertura dos encontros

| # | Encontro | Criaturas | Solo | Grupo |
|---|---|---|---|---|
| 1 | Câmara Inclinada | Vigia do Meridiano | S1: A câmara é inclinada, e o chão escorrega para um lado. Um vigia do Meridiano mantém o prumo e avança sobre você.<br>S2: Linhas de medida cortam a parede torta. O vigia do Meridiano não perde a vertical, e mede você.<br>S3: O piso desliza para o fundo, e o vigia do Meridiano segue de pé no eixo, vindo até você. | G1: A câmara é inclinada, e o chão escorrega para um lado. Um vigia do Meridiano mantém o prumo e avança sobre o grupo.<br>G2: Linhas de medida cortam a parede torta. O vigia do Meridiano não perde a vertical, e mede o grupo.<br>G3: O piso desliza para o fundo, e o vigia do Meridiano segue de pé no eixo, vindo até o grupo. |
| 2 | Poço de Alinhamento | Vigia do Meridiano, Casco Invertido | S1: O poço de alinhamento dá voltas em si. Um vigia do Meridiano e um casco invertido o guardam contra você.<br>S2: Aqui as medidas eram comparadas. O vigia do Meridiano e o casco invertido comparam você com a referência.<br>S3: Duas referências em conflito. O vigia do Meridiano segue o prumo, o casco invertido anda ao contrário, e ambos vêm até você. | G1: O poço de alinhamento dá voltas em si. Um vigia do Meridiano e um casco invertido o guardam contra o grupo.<br>G2: Aqui as medidas eram comparadas. O vigia do Meridiano e o casco invertido comparam o grupo com a referência.<br>G3: Duas referências em conflito. O vigia do Meridiano segue o prumo, o casco invertido anda ao contrário, e ambos vêm até o grupo. |
| 3 | Custódio do Meridiano | Custódio do Meridiano | S1: Um custódio do Meridiano ocupa o centro da sala, imóvel e exato, até que você entra.<br>S2: O Custódio do Meridiano guarda a medida certa. Ele não admite o desvio que você é.<br>S3: A sala inclina, mas o custódio do Meridiano permanece reto, e avança para você. | G1: Um custódio do Meridiano ocupa o centro da sala, imóvel e exato, até que o grupo entra.<br>G2: O Custódio do Meridiano guarda a medida certa. Ele não admite o desvio que o grupo é.<br>G3: A sala inclina, mas o custódio do Meridiano permanece reto, e avança para o grupo. |
| 4 | Sala de Recalibração | Preceptor do Eixo, 4 Balizas de Calibração | S1: Quatro balizas de calibração piscam na sala. O Preceptor do Eixo corre de uma a outra para corrigir você.<br>S2: A sala de recalibração tenta fechar a conta. O preceptor do eixo corrige as balizas e se volta para você.<br>S3: Balizas de calibração marcam a sala. O preceptor do eixo mede de novo, e você não confere. | G1: Quatro balizas de calibração piscam na sala. O Preceptor do Eixo corre de uma a outra para corrigir o grupo.<br>G2: A sala de recalibração tenta fechar a conta. O preceptor do eixo corrige as balizas e se volta para o grupo.<br>G3: Balizas de calibração marcam a sala. O preceptor do eixo mede de novo, e o grupo não confere. |
| 5 | Guardião da Referência | Guardião da Referência (e Eixos de Calibração) | S1: A última referência está logo adiante, gravada na pedra e tão limpa que parece nova. Eixos de calibração cruzam a sala em linhas finas de luz fria. O Guardião da Referência a mantém inalterada, como mantém desde que ninguém mais veio conferir. Tudo o que difere dela é desvio, e você é diferença. Ele se volta para corrigir você.<br>S2: Eixos de calibração cruzam a sala, e todos partem do ponto zero. O Guardião da Referência fica nesse ponto, medido e imóvel. Nenhuma marca nas paredes concorda com a outra, mas ele concorda consigo mesmo, e isso basta. Você entra como erro de leitura. Ele avança para apagá-lo.<br>S3: Tudo ali é comparado a ele. O Guardião da Referência não admite erro, e a sala inteira foi ajustada ao tamanho dele. Réguas de pedra tortas pelo soterramento ainda apontam na mesma direção. A pedra range com o prumo perdido, mas ele permanece reto. Avança sobre você para refazer a medida.<br>S4: No ponto mais fundo do Observatório, a referência única repousa sob uma luz fina e fria. O Guardião da Referência está de pé ao lado dela e a mantém inalterada. Há eixos gravados no chão, e todos terminam nos pés dele. A pedra torta faz parecer que a sala inteira se inclina para você. Ele acompanha a inclinação, e vem. | G1: A última referência está logo adiante, gravada na pedra e tão limpa que parece nova. Eixos de calibração cruzam a sala em linhas finas de luz fria. O Guardião da Referência a mantém inalterada, como mantém desde que ninguém mais veio conferir. Tudo o que difere dela é desvio, e o grupo é diferença. Ele se volta para corrigir o grupo.<br>G2: Eixos de calibração cruzam a sala, e todos partem do ponto zero. O Guardião da Referência fica nesse ponto, medido e imóvel. Nenhuma marca nas paredes concorda com a outra, mas ele concorda consigo mesmo, e isso basta. O grupo entra como erro de leitura. Ele avança para apagá-lo.<br>G3: Tudo ali é comparado a ele. O Guardião da Referência não admite erro, e a sala inteira foi ajustada ao tamanho dele. Réguas de pedra tortas pelo soterramento ainda apontam na mesma direção. A pedra range com o prumo perdido, mas ele permanece reto. Avança sobre o grupo para refazer a medida.<br>G4: No ponto mais fundo do Observatório, a referência única repousa sob uma luz fina e fria. O Guardião da Referência está de pé ao lado dela e a mantém inalterada. Há eixos gravados no chão, e todos terminam nos pés dele. A pedra torta faz parecer que a sala inteira se inclina para o grupo. Ele acompanha a inclinação, e vem. |

### 6.3 Braseiro

| Variante | Texto |
|---|---|
| Solo | Um fogo baixo arde num canto que ainda está no prumo. A luz da brasa não se compara com nenhuma outra, e por isso conforta. As linhas de medida ao redor perdem o contraste. Por um instante, nada precisa estar certo. Aqui você pode descansar. |
| Grupo | Um fogo baixo arde num canto que ainda está no prumo. A luz da brasa não se compara com nenhuma outra, e por isso conforta. As linhas de medida ao redor perdem o contraste. Por um instante, nada precisa estar certo. Aqui o grupo pode descansar. |

### 6.4 Derrota com Braseiro ativo

| Variante | Texto |
|---|---|
| Solo 1 | Você cai, e o Observatório inclina um pouco mais, como se também tivesse perdido a medida. Nenhuma linha reconhece onde você está. Então o último Braseiro projeta um ponto fixo, e o fogo recompõe a referência. O fôlego retorna, as feridas se fecham, e você volta ao prumo ao lado das brasas. |
| Solo 2 | Você cai, e o chão torto cede, e cede, até não haver mais chão. Tudo é desvio e escuro. Então uma brasa fixa se acende, e o último Braseiro devolve a você uma medida: aqui, de pé, inteiro em fôlego. As feridas se fecham ao calor. |
| Solo 3 | Você cai, e o Observatório o perde de vista, sem registro nem comparação. Longe da inclinação, o último Braseiro mantém o prumo. Ele chama, e a linha reta do calor traz você de volta. O corpo se refaz no ponto zero do fogo. |
| Grupo 1 | O último do grupo cai, e o Observatório inclina um pouco mais, como se também tivesse perdido a medida. Nenhuma linha reconhece onde todos estão. Então o último Braseiro projeta um ponto fixo, e o fogo recompõe a referência. O fôlego retorna, as feridas se fecham, e todos voltam ao prumo ao lado das brasas. |
| Grupo 2 | O último do grupo cai, e o chão torto cede, e cede, até não haver mais chão. Tudo é desvio e escuro. Então uma brasa fixa se acende, e o último Braseiro devolve ao grupo uma medida: aqui, de pé, com o fôlego refeito. As feridas se fecham ao calor. |
| Grupo 3 | O grupo cai, e o Observatório perde todos de vista, sem registro nem comparação. Longe da inclinação, o último Braseiro mantém o prumo. Ele chama, e a linha reta do calor traz cada um de volta. Os corpos se refazem no ponto zero do fogo. |

### 6.5 Derrota final (sem Braseiro)

| Variante | Texto |
|---|---|
| Solo | Você cai, e o Observatório não registra nada. Sem um Braseiro aceso, não há ponto fixo para onde voltar. A inclinação se fecha sobre o corredor, e a escada some da medida. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você. |
| Grupo | O último do grupo cai, e o Observatório não registra nada. Sem um Braseiro aceso, não há ponto fixo para onde voltar. A inclinação se fecha sobre o corredor, e a escada some da medida. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um. |

### 6.6 Expiração

| Variante | Texto |
|---|---|
| Solo | O Observatório esperou, e a medida se perdeu de novo. As linhas voltaram a discordar, e a escada tombou um pouco mais. O solo cobriu a descida que você abriu. A sua passagem não deixou registro em nenhuma referência. |
| Grupo | O Observatório esperou, e a medida se perdeu de novo. As linhas voltaram a discordar, e a escada tombou um pouco mais. O solo cobriu a descida que o grupo abriu. A passagem do grupo não deixou registro em nenhuma referência. |

### 6.7 Abandono

| Variante | Texto |
|---|---|
| Solo | Ainda dá para subir. Mas o Observatório não guarda a medida de quem sai. A escada inclina de novo assim que você a deixa. Se sair agora, esta incursão se encerra. |
| Grupo | Ainda dá para subir. Mas o Observatório não guarda a medida de quem sai. A escada inclina de novo assim que você a deixa. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você. |

### 6.8 Conclusão

| Variante | Texto |
|---|---|
| Solo | O Guardião da Referência perde o ponto zero. As linhas de medida se soltam das paredes, uma a uma. O Observatório Afundado deixa de comparar e se cala, torto e imóvel. A escada, enfim, sobe em linha reta. Você saiu dele com o que veio buscar. |
| Grupo | O Guardião da Referência perde o ponto zero. As linhas de medida se soltam das paredes, uma a uma. O Observatório Afundado deixa de comparar e se cala, torto e imóvel. A escada, enfim, sobe em linha reta. O grupo saiu dele com o que veio buscar. |

---

## 7. Enfermaria Afundada (`dungeon.varzeas.enfermaria_afundada`), Várzeas Carmesins. Texto inventado.

Local de entrada: Brejos do Pulso. Tom: triagem, cuidado, água na altura do tornozelo, manutenção clínica que não sabe encerrar. O Persistente não é pessoa.

### 7.1 Entrada

| Variante | Texto |
|---|---|
| Solo | Dos Brejos do Pulso, uma porta baixa leva você à Enfermaria Afundada. A água cobre o chão até o tornozelo, e leitos de pedra emergem dela, alinhados. Aqui se separava quem podia esperar de quem não podia. A triagem ainda marca as paredes. Nenhuma alta foi dada a ninguém. |
| Grupo | Dos Brejos do Pulso, uma porta baixa leva o grupo à Enfermaria Afundada. A água cobre o chão até o tornozelo, e leitos de pedra emergem dela, alinhados. Aqui se separava quem podia esperar de quem não podia. A triagem ainda marca as paredes. Nenhuma alta foi dada a ninguém. |

### 7.2 Abertura dos encontros

| # | Encontro | Criaturas | Solo | Grupo |
|---|---|---|---|---|
| 1 | Triagem Submersa | Transfundido | S1: A triagem está debaixo d'água. Um transfundido se arrasta entre os leitos e chega até você.<br>S2: Nas marcas de triagem, a água vira lama. Um transfundido responde a você como a um chamado.<br>S3: A fila de leitos nunca esvaziou. Um transfundido ainda espera atendimento, e você é o próximo. | G1: A triagem está debaixo d'água. Um transfundido se arrasta entre os leitos e chega até o grupo.<br>G2: Nas marcas de triagem, a água vira lama. Um transfundido responde ao grupo como a um chamado.<br>G3: A fila de leitos nunca esvaziou. Um transfundido ainda espera atendimento, e o grupo é o próximo. |
| 2 | Ala de Retenção | Transfundido | S1: Na ala de retenção, nenhum leito foi liberado. Um transfundido retido vem pela água até você.<br>S2: A ala guarda quem não pôde sair. Um transfundido cruza a água e barra a sua saída.<br>S3: Pulseiras de pedra pendem dos leitos. O transfundido ainda cumpre o procedimento, e você entra nele. | G1: Na ala de retenção, nenhum leito foi liberado. Um transfundido retido vem pela água até o grupo.<br>G2: A ala guarda quem não pôde sair. Um transfundido cruza a água e barra a saída do grupo.<br>G3: Pulseiras de pedra pendem dos leitos. O transfundido ainda cumpre o procedimento, e o grupo entra nele. |
| 3 | Curador Vazio | Curador Vazio | S1: Um curador vazio ronda a sala, atento ao que falta. Ele estende as mãos para você.<br>S2: O Curador Vazio estende as mãos sobre um leito sem ninguém, e depois sobre você.<br>S3: A sala tem remédio, mas não tem doente. O curador vazio cuida de você do mesmo jeito. | G1: Um curador vazio ronda a sala, atento ao que falta. Ele estende as mãos para o grupo.<br>G2: O Curador Vazio estende as mãos sobre um leito sem ninguém, e depois sobre o grupo.<br>G3: A sala tem remédio, mas não tem doente. O curador vazio cuida do grupo do mesmo jeito. |
| 4 | Sala de Persistência | Transfundido, Enxerto de Horto | S1: Na sala de persistência, o cuidado não tem fim. Um transfundido e um enxerto de horto se erguem diante de você.<br>S2: Uma planta enxertada cresce no leito. O enxerto de horto e o transfundido avançam juntos sobre você.<br>S3: A cura aqui nunca encerrou. O transfundido e o enxerto de horto seguem o procedimento até você. | G1: Na sala de persistência, o cuidado não tem fim. Um transfundido e um enxerto de horto se erguem diante do grupo.<br>G2: Uma planta enxertada cresce no leito. O enxerto de horto e o transfundido avançam juntos sobre o grupo.<br>G3: A cura aqui nunca encerrou. O transfundido e o enxerto de horto seguem o procedimento até o grupo. |
| 5 | O Persistente | O Persistente | S1: No último leito, O Persistente mantém o tratamento. A água parada cobre o chão até o tornozelo, e instrumentos enferrujados pendem de ganchos em fila. Ninguém lhe disse que acabou. Ele repete os gestos de cuidado com a mesma precisão de sempre, sem olhar o que cuida. Então você entra no seu alcance, e ele se volta.<br>S2: A última sala está cheia de água parada, e os leitos de pedra continuam alinhados, esperando ocupantes. O Persistente continua a cuidar do que resta. O cuidado dele não distingue ferida de saúde, só pendência de alta. Você é o que resta. Ele ergue as mãos, e o tratamento recomeça.<br>S3: O Persistente não dá alta. A triagem ainda marca as paredes, e a água, num movimento lento, leva ecos de passos antigos. Ele não se cansa, não hesita e não espera ordens. Só segue, de leito em leito, até que o último esteja atendido. Por falta de outro, ele vem até você.<br>S4: Um leito vazio está pronto no centro da sala, com lençóis que o tempo não apodreceu por inteiro. O Persistente se ocupa dele como se alguém tivesse acabado de chegar. A água na altura do tornozelo guarda o reflexo dos gestos lentos dele. Quando você entra, ele interrompe o ritual e inclina a cabeça. O cuidado agora tem um novo paciente. | G1: No último leito, O Persistente mantém o tratamento. A água parada cobre o chão até o tornozelo, e instrumentos enferrujados pendem de ganchos em fila. Ninguém lhe disse que acabou. Ele repete os gestos de cuidado com a mesma precisão de sempre, sem olhar o que cuida. Então o grupo entra no seu alcance, e ele se volta.<br>G2: A última sala está cheia de água parada, e os leitos de pedra continuam alinhados, esperando ocupantes. O Persistente continua a cuidar do que resta. O cuidado dele não distingue ferida de saúde, só pendência de alta. O grupo é o que resta. Ele ergue as mãos, e o tratamento recomeça.<br>G3: O Persistente não dá alta. A triagem ainda marca as paredes, e a água, num movimento lento, leva ecos de passos antigos. Ele não se cansa, não hesita e não espera ordens. Só segue, de leito em leito, até que o último esteja atendido. Por falta de outro, ele vem até o grupo.<br>G4: Um leito vazio está pronto no centro da sala, com lençóis que o tempo não apodreceu por inteiro. O Persistente se ocupa dele como se alguém tivesse acabado de chegar. A água na altura do tornozelo guarda o reflexo dos gestos lentos dele. Quando o grupo entra, ele interrompe o ritual e inclina a cabeça. O cuidado agora tem novos pacientes. |

### 7.3 Braseiro

| Variante | Texto |
|---|---|
| Solo | Um fogo baixo arde sobre um leito seco. A água fica de fora, junto à parede. O cheiro de remédio antigo se mistura à fumaça. Por um instante, a Enfermaria deixa de cuidar de você e apenas acolhe. Aqui você pode descansar. |
| Grupo | Um fogo baixo arde sobre um leito seco. A água fica de fora, junto à parede. O cheiro de remédio antigo se mistura à fumaça. Por um instante, a Enfermaria deixa de cuidar do grupo e apenas acolhe. Aqui o grupo pode descansar. |

### 7.4 Derrota com Braseiro ativo

| Variante | Texto |
|---|---|
| Solo 1 | Você cai, e a água da Enfermaria sobe devagar, como num procedimento de rotina. Tudo fica quieto e frio. Então o último Braseiro chama: um leito seco, um fogo aceso, uma alta que ninguém assina. O fôlego retorna, as feridas se fecham, e você acorda ao calor, curado da queda. |
| Solo 2 | Você cai, e a Enfermaria o registra como mais um caso em aberto. A água fria cobre o seu rosto, sem pressa. Mas o último Braseiro prepara um leito seco, e é para lá que você é levado. O corpo se refaz, e a respiração volta, sem receita. |
| Solo 3 | Você cai, e a triagem não sabe em que fila colocar você. Por um tempo, só há água e silêncio. Então o último Braseiro dá o diagnóstico mais simples: calor. Ele ergue você da água, e as feridas se fecham sob as brasas. |
| Grupo 1 | O último do grupo cai, e a água da Enfermaria sobe devagar, como num procedimento de rotina. Tudo fica quieto e frio. Então o último Braseiro chama: um leito seco, um fogo aceso, uma alta que ninguém assina. O fôlego retorna, as feridas se fecham, e todos acordam ao calor, curados da queda. |
| Grupo 2 | O último do grupo cai, e a Enfermaria registra todos como mais um caso em aberto. A água fria cobre os rostos, sem pressa. Mas o último Braseiro prepara leitos secos, e é para lá que todos são levados. Os corpos se refazem, e a respiração volta, sem receita. |
| Grupo 3 | O grupo cai, e a triagem não sabe em que fila colocar ninguém. Por um tempo, só há água e silêncio. Então o último Braseiro dá o diagnóstico mais simples: calor. Ele ergue todos da água, e as feridas se fecham sob as brasas. |

### 7.5 Derrota final (sem Braseiro)

| Variante | Texto |
|---|---|
| Solo | Você cai, e a Enfermaria registra a queda como mais um caso sem alta. Sem um Braseiro aceso, nenhum leito seco espera por você. A água sobe sobre o corredor e apaga as marcas dos seus passos. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você. |
| Grupo | O último do grupo cai, e a Enfermaria registra a queda como mais um caso sem alta. Sem um Braseiro aceso, nenhum leito seco espera por ninguém. A água sobe sobre o corredor e apaga as marcas dos passos. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um. |

### 7.6 Expiração

| Variante | Texto |
|---|---|
| Solo | A Enfermaria esperou, e a água subiu no tempo em que você não voltou. Os leitos afundaram um pouco mais. A porta baixa se fechou sobre o corredor. Do seu atendimento, restou só uma marca de triagem. |
| Grupo | A Enfermaria esperou, e a água subiu no tempo em que o grupo não voltou. Os leitos afundaram um pouco mais. A porta baixa se fechou sobre o corredor. Do atendimento do grupo, restou só uma marca de triagem. |

### 7.7 Abandono

| Variante | Texto |
|---|---|
| Solo | Ainda dá para sair. Mas a Enfermaria não dá alta a quem parte antes da hora. A água fecha a porta, devagar, atrás de você. Se sair agora, esta incursão se encerra. |
| Grupo | Ainda dá para sair. Mas a Enfermaria não dá alta a quem parte antes da hora. A água fecha a porta, devagar, atrás de você. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você. |

### 7.8 Conclusão

| Variante | Texto |
|---|---|
| Solo | O Persistente interrompe o tratamento. A água fica parada, pela primeira vez sem ser mexida. A Enfermaria Afundada enfim encerra um procedimento que não sabia encerrar. A porta baixa se abre sobre os Brejos do Pulso. Você saiu dela com o que veio buscar. |
| Grupo | O Persistente interrompe o tratamento. A água fica parada, pela primeira vez sem ser mexida. A Enfermaria Afundada enfim encerra um procedimento que não sabia encerrar. A porta baixa se abre sobre os Brejos do Pulso. O grupo saiu dela com o que veio buscar. |

---

## 8. Cisterna de Transferência (`dungeon.varzeas.cisterna_transferencia`), Várzeas Carmesins. Texto inventado.

Local de entrada: Galerias de Transferência. Tom: pressão, fluxo, válvulas, bombeamento. O Coração é um nó biotécnico, nunca um coração literal.

### 8.1 Entrada

| Variante | Texto |
|---|---|
| Solo | Das Galerias de Transferência, um duto largo leva você à Cisterna de Transferência. Tanques e canais correm por todos os lados, cheios de um líquido rubro e parado. Aqui se armazenava, bombeava e redistribuía o que a Região precisava. As bombas ainda estalam dentro das paredes. Você entra num sistema que nunca foi desligado. |
| Grupo | Das Galerias de Transferência, um duto largo leva o grupo à Cisterna de Transferência. Tanques e canais correm por todos os lados, cheios de um líquido rubro e parado. Aqui se armazenava, bombeava e redistribuía o que a Região precisava. As bombas ainda estalam dentro das paredes. O grupo entra num sistema que nunca foi desligado. |

### 8.2 Abertura dos encontros

| # | Encontro | Criaturas | Solo | Grupo |
|---|---|---|---|---|
| 1 | Linha de Alimentação | Vigia Hemaris | S1: A linha de alimentação segue em frente, e um vigia Hemaris percorre o duto até você.<br>S2: O duto vibra com a passagem do fluxo. O vigia Hemaris confere cada válvula e para em você.<br>S3: Válvulas se abrem em sequência. O vigia Hemaris não deixa o fluxo parar, nem você passar. | G1: A linha de alimentação segue em frente, e um vigia Hemaris percorre o duto até o grupo.<br>G2: O duto vibra com a passagem do fluxo. O vigia Hemaris confere cada válvula e para no grupo.<br>G3: Válvulas se abrem em sequência. O vigia Hemaris não deixa o fluxo parar, nem o grupo passar. |
| 2 | Condutor Rubro | Condutor Rubro | S1: Um condutor rubro dirige o fluxo de um canal ao outro, e desvia a pressão para você.<br>S2: O Condutor Rubro ocupa o cruzamento dos dutos. Nada passa sem ele, e você também não.<br>S3: O canal pulsa, e o condutor rubro marca o compasso em sua direção. | G1: Um condutor rubro dirige o fluxo de um canal ao outro, e desvia a pressão para o grupo.<br>G2: O Condutor Rubro ocupa o cruzamento dos dutos. Nada passa sem ele, e o grupo também não.<br>G3: O canal pulsa, e o condutor rubro marca o compasso em direção ao grupo. |
| 3 | Câmara de Contenção | Vigia Hemaris | S1: A câmara de contenção está selada por dentro. Um vigia Hemaris a mantém pressurizada contra você.<br>S2: O vigia Hemaris guarda a câmara onde o fluxo se acumula, e você a perturba.<br>S3: Paredes grossas e líquido parado. O vigia Hemaris retoma a ronda e vem até você. | G1: A câmara de contenção está selada por dentro. Um vigia Hemaris a mantém pressurizada contra o grupo.<br>G2: O vigia Hemaris guarda a câmara onde o fluxo se acumula, e o grupo a perturba.<br>G3: Paredes grossas e líquido parado. O vigia Hemaris retoma a ronda e vem até o grupo. |
| 4 | Executor de Hemaris | Executor de Hemaris | S1: O Executor de Hemaris cumpre a ordem de esvaziar o duto. Ninguém sabe quem a deu, e ele a estende a você.<br>S2: Um executor de Hemaris avança pelo canal. A ordem dele não termina, e agora inclui você.<br>S3: O canal se esvazia à frente do executor de Hemaris, e a pressão vem atrás, em você. | G1: O Executor de Hemaris cumpre a ordem de esvaziar o duto. Ninguém sabe quem a deu, e ele a estende ao grupo.<br>G2: Um executor de Hemaris avança pelo canal. A ordem dele não termina, e agora inclui o grupo.<br>G3: O canal se esvazia à frente do executor de Hemaris, e a pressão vem atrás, no grupo. |
| 5 | Coração de Transferência | Coração de Transferência | S1: No fim dos dutos, o Coração de Transferência recebe e devolve tudo o que passa. Não bate: bombeia, num ritmo de máquina que sacode as paredes. Tanques e canais convergem nele, cheios de um líquido rubro, parado e vivo ao mesmo tempo. O estalo das bombas sobe pelo chão até os seus ossos. A pressão muda de direção, e puxa você.<br>S2: Os canais convergem num único nó, e o nó pulsa. O Coração de Transferência mantém a pressão sobre você, como mantém sobre tudo o que entra na câmara. Um líquido rubro sobe e desce pelos dutos, em ciclos que ninguém interrompe. O ar vibra a cada bombada. Aqui, tudo é carga.<br>S3: A última câmara pulsa em ritmo de máquina. O Coração de Transferência não para, e você é carga a ser movida. Tubos grossos se contraem e relaxam nas paredes, passando de um tanque a outro o que não tem dono. Gotas rubras escorrem do teto e caem sempre no mesmo intervalo. A sucção começa, e a câmara inteira se inclina na direção dele.<br>S4: Ao fim da Cisterna, uma massa de dutos entrelaçados bate contra as paredes num compasso lento. O Coração de Transferência é o ponto onde tudo se armazena e se redistribui. Nada nele pergunta o que passa, só se passa. As bombas ocultas estalam como juntas velhas. Você está no caminho do fluxo, e o fluxo leva você. | G1: No fim dos dutos, o Coração de Transferência recebe e devolve tudo o que passa. Não bate: bombeia, num ritmo de máquina que sacode as paredes. Tanques e canais convergem nele, cheios de um líquido rubro, parado e vivo ao mesmo tempo. O estalo das bombas sobe pelo chão até os ossos de todos. A pressão muda de direção, e puxa o grupo.<br>G2: Os canais convergem num único nó, e o nó pulsa. O Coração de Transferência mantém a pressão sobre o grupo, como mantém sobre tudo o que entra na câmara. Um líquido rubro sobe e desce pelos dutos, em ciclos que ninguém interrompe. O ar vibra a cada bombada. Aqui, tudo é carga.<br>G3: A última câmara pulsa em ritmo de máquina. O Coração de Transferência não para, e o grupo é carga a ser movida. Tubos grossos se contraem e relaxam nas paredes, passando de um tanque a outro o que não tem dono. Gotas rubras escorrem do teto e caem sempre no mesmo intervalo. A sucção começa, e a câmara inteira se inclina na direção dele.<br>G4: Ao fim da Cisterna, uma massa de dutos entrelaçados bate contra as paredes num compasso lento. O Coração de Transferência é o ponto onde tudo se armazena e se redistribui. Nada nele pergunta o que passa, só se passa. As bombas ocultas estalam como juntas velhas. O grupo está no caminho do fluxo, e o fluxo leva o grupo. |

### 8.3 Braseiro

| Variante | Texto |
|---|---|
| Solo | Um fogo baixo arde ao lado de um tanque vazio. O líquido rubro recua das paredes, e o zumbido das bombas diminui. A pressão nos canais afrouxa por um instante. O calor da brasa é o único fluxo que não pede nada. Aqui você pode descansar. |
| Grupo | Um fogo baixo arde ao lado de um tanque vazio. O líquido rubro recua das paredes, e o zumbido das bombas diminui. A pressão nos canais afrouxa por um instante. O calor da brasa é o único fluxo que não pede nada. Aqui o grupo pode descansar. |

### 8.4 Derrota com Braseiro ativo

| Variante | Texto |
|---|---|
| Solo 1 | Você cai, e a Cisterna leva você pelo canal, como mais uma coisa a redistribuir. A correnteza é lenta e quente, e o escuro não tem margem. Então o fluxo se desvia, e uma válvula se abre para o último Braseiro. O fôlego retorna, as feridas se fecham, e você é devolvido ao fogo, recuperado. |
| Solo 2 | Você cai, e a pressão da Cisterna fecha sobre você sem violência. Tudo é corrente e peso. Então uma válvula cede, e o último Braseiro puxa o fluxo para si. O calor devolve o ritmo ao seu pulso e o fôlego volta ao corpo. |
| Solo 3 | Você cai, e o líquido rubro cobre o seu silêncio. A Cisterna conta você como carga, mas o último Braseiro reclama de volta o que é dele. O canal obedece e entrega você à brasa. As feridas se fecham, e o corpo se recompõe. |
| Grupo 1 | O último do grupo cai, e a Cisterna leva todos pelo canal, como mais uma coisa a redistribuir. A correnteza é lenta e quente, e o escuro não tem margem. Então o fluxo se desvia, e uma válvula se abre para o último Braseiro. O fôlego retorna, as feridas se fecham, e todos são devolvidos ao fogo, recuperados. |
| Grupo 2 | O último do grupo cai, e a pressão da Cisterna fecha sobre todos sem violência. Tudo é corrente e peso. Então uma válvula cede, e o último Braseiro puxa o fluxo para si. O calor devolve o ritmo aos pulsos e o fôlego volta aos corpos. |
| Grupo 3 | O grupo cai, e o líquido rubro cobre o silêncio. A Cisterna conta todos como carga, mas o último Braseiro reclama de volta o que é dele. O canal obedece e entrega o grupo à brasa. As feridas se fecham, e os corpos se recompõem. |

### 8.5 Derrota final (sem Braseiro)

| Variante | Texto |
|---|---|
| Solo | Você cai, e a Cisterna fecha a válvula atrás de você. Sem um Braseiro aceso, nenhum canal devolve o que levou. O líquido rubro sobe e cobre o duto por onde você veio. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você. |
| Grupo | O último do grupo cai, e a Cisterna fecha a válvula atrás dos derrotados. Sem um Braseiro aceso, nenhum canal devolve o que levou. O líquido rubro sobe e cobre o duto por onde vieram. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um. |

### 8.6 Expiração

| Variante | Texto |
|---|---|
| Solo | A Cisterna esperou, e o fluxo não parou por você. As válvulas se fecharam uma a uma, e o duto voltou a encher. O líquido rubro cobriu os degraus da entrada. A sua passagem foi redistribuída com o resto. |
| Grupo | A Cisterna esperou, e o fluxo não parou pelo grupo. As válvulas se fecharam uma a uma, e o duto voltou a encher. O líquido rubro cobriu os degraus da entrada. A passagem do grupo foi redistribuída com o resto. |

### 8.7 Abandono

| Variante | Texto |
|---|---|
| Solo | Ainda dá para voltar pelo duto. Mas a Cisterna não interrompe o fluxo por quem parte. A válvula se fecha atrás de você. Se sair agora, esta incursão se encerra. |
| Grupo | Ainda dá para voltar pelo duto. Mas a Cisterna não interrompe o fluxo por quem parte. A válvula se fecha atrás de você. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você. |

### 8.8 Conclusão

| Variante | Texto |
|---|---|
| Solo | O Coração de Transferência perde a pressão. Os canais se esvaziam, devagar, até o último estalo de bomba. A Cisterna fica em silêncio, pela primeira vez sem fluxo. O líquido rubro estaciona nos tanques. Você saiu dela com o que veio buscar. |
| Grupo | O Coração de Transferência perde a pressão. Os canais se esvaziam, devagar, até o último estalo de bomba. A Cisterna fica em silêncio, pela primeira vez sem fluxo. O líquido rubro estaciona nos tanques. O grupo saiu dela com o que veio buscar. |

---

## 9. Pedreira do Contrapeso (`dungeon.altos.pedreira_contrapeso`), Altos Cinéreos. Texto inventado.

Local de entrada: Pedreiras Suspensas. Tom: guindaste, trilho, basalto, ciclo que segue sem demanda. Cultura de manutenção e carga (Bíblia dos Altos).

### 9.1 Entrada

| Variante | Texto |
|---|---|
| Solo | Das Pedreiras Suspensas, uma rampa de arrasto leva você à Pedreira do Contrapeso. Guindastes antigos pendem sobre o corte, e cabos grossos cruzam o ar. Aqui se extraía e se movia pedra para a Região inteira. Os ciclos continuam, mesmo sem pedido. Você entra no meio de um trabalho que nunca recebeu ordem de parar. |
| Grupo | Das Pedreiras Suspensas, uma rampa de arrasto leva o grupo à Pedreira do Contrapeso. Guindastes antigos pendem sobre o corte, e cabos grossos cruzam o ar. Aqui se extraía e se movia pedra para a Região inteira. Os ciclos continuam, mesmo sem pedido. O grupo entra no meio de um trabalho que nunca recebeu ordem de parar. |

### 9.2 Abertura dos encontros

| # | Encontro | Criaturas | Solo | Grupo |
|---|---|---|---|---|
| 1 | Rampa de Arrasto | Operário Petrificado | S1: Um bloco desce pela rampa de arrasto. Um operário petrificado o empurra como sempre, e agora empurra você.<br>S2: O cabo estica, e a rampa range. O operário petrificado repete o gesto contra você.<br>S3: Poeira de basalto sobe da rampa. O operário petrificado ainda cumpre o turno, e você está no caminho. | G1: Um bloco desce pela rampa de arrasto. Um operário petrificado o empurra como sempre, e agora empurra o grupo.<br>G2: O cabo estica, e a rampa range. O operário petrificado repete o gesto contra o grupo.<br>G3: Poeira de basalto sobe da rampa. O operário petrificado ainda cumpre o turno, e o grupo está no caminho. |
| 2 | Plataforma de Transferência | Operário Petrificado, Escaravelho de Basalto | S1: Na plataforma de transferência, a carga muda de mãos. Um operário petrificado e um escaravelho de basalto a defendem de você.<br>S2: Pedra sobre pedra na plataforma. O operário petrificado vigia, e o escaravelho de basalto se arrasta até você.<br>S3: A plataforma balança com o peso. Um operário petrificado e um escaravelho de basalto fecham o seu caminho. | G1: Na plataforma de transferência, a carga muda de mãos. Um operário petrificado e um escaravelho de basalto a defendem do grupo.<br>G2: Pedra sobre pedra na plataforma. O operário petrificado vigia, e o escaravelho de basalto se arrasta até o grupo.<br>G3: A plataforma balança com o peso. Um operário petrificado e um escaravelho de basalto fecham o caminho do grupo. |
| 3 | Prensor Antigo | Prensor Antigo | S1: A prensa desce no ritmo de sempre. O Prensor Antigo esmaga o que passa, e você passa.<br>S2: O Prensor Antigo ocupa a plataforma, imóvel como um bloco. Só a prensa se mexe, sobre você.<br>S3: O chão treme a cada ciclo. O prensor antigo desce de novo, no seu rumo. | G1: A prensa desce no ritmo de sempre. O Prensor Antigo esmaga o que passa, e o grupo passa.<br>G2: O Prensor Antigo ocupa a plataforma, imóvel como um bloco. Só a prensa se mexe, sobre o grupo.<br>G3: O chão treme a cada ciclo. O prensor antigo desce de novo, no rumo do grupo. |
| 4 | Pátio de Contrapeso | Operário Petrificado, 3 Travas de Carga | S1: Três travas de carga seguram o pátio. Um operário petrificado cuida do contrapeso e vem até você.<br>S2: O contrapeso balança sobre o pátio. As travas de carga seguram, e o operário petrificado avança sobre você.<br>S3: O pátio inteiro depende do contrapeso. Um operário petrificado passa pelas travas de carga e chega a você. | G1: Três travas de carga seguram o pátio. Um operário petrificado cuida do contrapeso e vem até o grupo.<br>G2: O contrapeso balança sobre o pátio. As travas de carga seguram, e o operário petrificado avança sobre o grupo.<br>G3: O pátio inteiro depende do contrapeso. Um operário petrificado passa pelas travas de carga e chega ao grupo. |
| 5 | Peso sem Fim | Peso sem Fim | S1: Do alto, o Peso sem Fim desce, e volta a subir. Guindastes antigos gemem sob a carga, e cabos grossos vibram como cordas de um instrumento imenso. Não há demanda, não há ordem, e o ciclo continua. O chão do corte treme a cada descida. A próxima passa sobre você.<br>S2: O último bloco nunca termina de cair. O Peso sem Fim domina o corte da pedreira, e a poeira que ele levanta nunca assenta. Os ciclos seguem, mesmo sem pedido e sem destino. Você está embaixo, na linha exata de uma descida. O cabo estala, e a sombra cresce.<br>S3: O Peso sem Fim ocupa a pedreira inteira, pendurado entre guindastes que ninguém opera. Marcas de arrasto sulcam a pedra, antigas e repetidas, sempre pelo mesmo caminho. Ninguém mandou que parasse, e ele não parou. O balanço lento da carga mede o tempo do lugar. Quando o balanço muda de rumo, é para vir até você.<br>S4: Sob o guindaste mais alto, uma massa de pedra e corrente sobe e desce num compasso cansado. É o Peso sem Fim, e não há ninguém para dizer onde pousá-lo. O ar tem gosto de pó e de ferrugem. Cada descida abre uma pequena cratera, e cada subida a deixa para trás. A cratera seguinte se abre sob você. | G1: Do alto, o Peso sem Fim desce, e volta a subir. Guindastes antigos gemem sob a carga, e cabos grossos vibram como cordas de um instrumento imenso. Não há demanda, não há ordem, e o ciclo continua. O chão do corte treme a cada descida. A próxima passa sobre o grupo.<br>G2: O último bloco nunca termina de cair. O Peso sem Fim domina o corte da pedreira, e a poeira que ele levanta nunca assenta. Os ciclos seguem, mesmo sem pedido e sem destino. O grupo está embaixo, na linha exata de uma descida. O cabo estala, e a sombra cresce.<br>G3: O Peso sem Fim ocupa a pedreira inteira, pendurado entre guindastes que ninguém opera. Marcas de arrasto sulcam a pedra, antigas e repetidas, sempre pelo mesmo caminho. Ninguém mandou que parasse, e ele não parou. O balanço lento da carga mede o tempo do lugar. Quando o balanço muda de rumo, é para vir até o grupo.<br>G4: Sob o guindaste mais alto, uma massa de pedra e corrente sobe e desce num compasso cansado. É o Peso sem Fim, e não há ninguém para dizer onde pousá-lo. O ar tem gosto de pó e de ferrugem. Cada descida abre uma pequena cratera, e cada subida a deixa para trás. A cratera seguinte se abre sob o grupo. |

### 9.3 Braseiro

| Variante | Texto |
|---|---|
| Solo | Um fogo baixo arde junto a um trilho abandonado. Os cabos param de ranger, e o ar fica sem poeira. O ciclo da pedreira continua lá fora, sem pressa. Por um instante, nada precisa ser levantado. Aqui você pode descansar. |
| Grupo | Um fogo baixo arde junto a um trilho abandonado. Os cabos param de ranger, e o ar fica sem poeira. O ciclo da pedreira continua lá fora, sem pressa. Por um instante, nada precisa ser levantado. Aqui o grupo pode descansar. |

### 9.4 Derrota com Braseiro ativo

| Variante | Texto |
|---|---|
| Solo 1 | Você cai, e o peso da pedreira desce sobre você sem esforço. Tudo é carga e silêncio. Então um cabo se estica, o trilho se inclina, e o fogo do último Braseiro puxa você de volta. O fôlego retorna, as feridas se fecham, e você desperta no trilho baixo, ao calor das brasas. |
| Solo 2 | Você cai, e a pedreira o conta como mais uma carga a mover. O basalto esfria o seu corpo. Mas o último Braseiro arde no trilho baixo, e o guindaste do calor levanta você. O peso sai dos ombros, e o fôlego volta. |
| Solo 3 | Você cai, e a poeira de basalto cobre o seu silêncio. O ciclo da pedreira segue, indiferente. Então o último Braseiro quebra o ritmo, com um estalo de brasa. Ele arrasta você pelo trilho até o fogo, e as feridas se fecham ao calor. |
| Grupo 1 | O último do grupo cai, e o peso da pedreira desce sobre todos sem esforço. Tudo é carga e silêncio. Então um cabo se estica, o trilho se inclina, e o fogo do último Braseiro puxa todos de volta. O fôlego retorna, as feridas se fecham, e todos despertam no trilho baixo, ao calor das brasas. |
| Grupo 2 | O último do grupo cai, e a pedreira os conta como mais uma carga a mover. O basalto esfria os corpos. Mas o último Braseiro arde no trilho baixo, e o guindaste do calor levanta cada um. O peso sai dos ombros, e o fôlego volta. |
| Grupo 3 | O grupo cai, e a poeira de basalto cobre o silêncio. O ciclo da pedreira segue, indiferente. Então o último Braseiro quebra o ritmo, com um estalo de brasa. Ele arrasta todos pelo trilho até o fogo, e as feridas se fecham ao calor. |

### 9.5 Derrota final (sem Braseiro)

| Variante | Texto |
|---|---|
| Solo | Você cai, e a pedreira registra só mais uma carga movida. Sem um Braseiro aceso, nenhum trilho leva você de volta. O pó de basalto cobre a rampa por onde veio. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você. |
| Grupo | O último do grupo cai, e a pedreira registra só mais uma carga movida. Sem um Braseiro aceso, nenhum trilho leva ninguém de volta. O pó de basalto cobre a rampa por onde vieram. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um. |

### 9.6 Expiração

| Variante | Texto |
|---|---|
| Solo | A Pedreira esperou, e o ciclo não esperou por você. Os guindastes completaram mais uma volta, e a rampa foi coberta de pó. O corte se fechou em silêncio. Da sua passagem, restou só uma marca de arrasto. |
| Grupo | A Pedreira esperou, e o ciclo não esperou pelo grupo. Os guindastes completaram mais uma volta, e a rampa foi coberta de pó. O corte se fechou em silêncio. Da passagem do grupo, restou só uma marca de arrasto. |

### 9.7 Abandono

| Variante | Texto |
|---|---|
| Solo | Ainda dá para subir a rampa. Mas a pedreira não para por quem sai. O ciclo continua no mesmo ritmo, com ou sem você. Se sair agora, esta incursão se encerra. |
| Grupo | Ainda dá para subir a rampa. Mas a pedreira não para por quem sai. O ciclo continua no mesmo ritmo, com ou sem você. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você. |

### 9.8 Conclusão

| Variante | Texto |
|---|---|
| Solo | O Peso sem Fim chega, enfim, ao chão. Os cabos soltam, e os guindastes param no meio do movimento. A Pedreira do Contrapeso fica imóvel, pela primeira vez sem ciclo. A poeira de basalto assenta devagar sobre o corte. Você saiu dela com o que veio buscar. |
| Grupo | O Peso sem Fim chega, enfim, ao chão. Os cabos soltam, e os guindastes param no meio do movimento. A Pedreira do Contrapeso fica imóvel, pela primeira vez sem ciclo. A poeira de basalto assenta devagar sobre o corte. O grupo saiu dela com o que veio buscar. |

---

## 10. Bastilha Profunda (`dungeon.altos.bastilha_profunda`), Altos Cinéreos. Texto inventado.

Local de entrada: Bastilha de Carga. Tom: ordens de emergência arquivadas que disputam prioridade. Diferente das Galerias do Vigia: aqui os protocolos entram em conflito.

### 10.1 Entrada

| Variante | Texto |
|---|---|
| Solo | Da Bastilha de Carga, uma escada fria leva você à Bastilha Profunda. Placas de ordem cobrem as paredes, escritas em ordem de prioridade. Algumas dizem que a passagem deve abrir. Outras dizem que deve fechar. Nenhuma foi revogada. Você entra num arquivo de emergência que ainda não decidiu o que fazer. |
| Grupo | Da Bastilha de Carga, uma escada fria leva o grupo à Bastilha Profunda. Placas de ordem cobrem as paredes, escritas em ordem de prioridade. Algumas dizem que a passagem deve abrir. Outras dizem que deve fechar. Nenhuma foi revogada. O grupo entra num arquivo de emergência que ainda não decidiu o que fazer. |

### 10.2 Abertura dos encontros

| # | Encontro | Criaturas | Solo | Grupo |
|---|---|---|---|---|
| 1 | Arquivo de Trânsito | Vigia de Carga | S1: No arquivo de trânsito, as ordens ainda se empilham. Um vigia de carga confere a sua passagem e a nega.<br>S2: O arquivo guarda quem passou e quem deveria passar. O vigia de carga não encontra você na lista.<br>S3: Placas de pedra enchem as prateleiras. O vigia de carga segue a ordem mais recente, e ela é contra você. | G1: No arquivo de trânsito, as ordens ainda se empilham. Um vigia de carga confere a passagem do grupo e a nega.<br>G2: O arquivo guarda quem passou e quem deveria passar. O vigia de carga não encontra o grupo na lista.<br>G3: Placas de pedra enchem as prateleiras. O vigia de carga segue a ordem mais recente, e ela é contra o grupo. |
| 2 | Passagem de Serviço | Vigia de Carga, Quebra-Cabos | S1: Na passagem de serviço, duas ordens se cruzam. Um vigia de carga segura o corredor, e um quebra-cabos rói os apoios. Ambos vêm até você.<br>S2: O vigia de carga segura a passagem, e o quebra-cabos corta o cabo. Nenhum dos dois cede a você.<br>S3: A passagem exige duas coisas opostas. O vigia de carga a mantém, o quebra-cabos a rói, e você está no meio. | G1: Na passagem de serviço, duas ordens se cruzam. Um vigia de carga segura o corredor, e um quebra-cabos rói os apoios. Ambos vêm até o grupo.<br>G2: O vigia de carga segura a passagem, e o quebra-cabos corta o cabo. Nenhum dos dois cede ao grupo.<br>G3: A passagem exige duas coisas opostas. O vigia de carga a mantém, o quebra-cabos a rói, e o grupo está no meio. |
| 3 | Custódio de Ponte | Custódio de Ponte | S1: Uma ponte estreita cruza o vão. O Custódio de Ponte decide quem passa, e não é você.<br>S2: O custódio de ponte mantém a travessia fechada, por uma ordem que ninguém lembra. Você a desafia.<br>S3: Sobre a ponte, nenhuma ordem se repete. O custódio de ponte escolhe uma e avança contra você. | G1: Uma ponte estreita cruza o vão. O Custódio de Ponte decide quem passa, e não é o grupo.<br>G2: O custódio de ponte mantém a travessia fechada, por uma ordem que ninguém lembra. O grupo a desafia.<br>G3: Sobre a ponte, nenhuma ordem se repete. O custódio de ponte escolhe uma e avança contra o grupo. |
| 4 | Coordenador de Carga | Coordenador de Carga | S1: O coordenador de carga reorganiza as prioridades, e você caiu para o fim da fila.<br>S2: Na sala de carga, cada ordem substitui a anterior. O Coordenador de Carga repete a troca, e agora fala de você.<br>S3: O coordenador de carga tenta ordenar o que não se ordena, e a desordem é você. | G1: O coordenador de carga reorganiza as prioridades, e o grupo caiu para o fim da fila.<br>G2: Na sala de carga, cada ordem substitui a anterior. O Coordenador de Carga repete a troca, e agora fala do grupo.<br>G3: O coordenador de carga tenta ordenar o que não se ordena, e a desordem é o grupo. |
| 5 | Guardião do Contrapeso | Guardião do Contrapeso (e Pontos de Ancoragem) | S1: No último nível, placas de ordem cobrem as paredes, e nenhuma foi revogada. O Guardião do Contrapeso sustenta a decisão que ninguém tomou. Pontos de ancoragem prendem a câmara em cada canto, esticados em direções opostas. Algumas ordens mandam abrir, outras mandam fechar, e ele cumpre todas. Você é a prioridade nova, e ele se volta para você.<br>S2: Pontos de ancoragem prendem a câmara, e o Guardião do Contrapeso responde a todas as ordens ao mesmo tempo, inclusive contra você. As correntes puxam em direções contrárias e se equilibram no ar. O ruído é o de duas máquinas discutindo sem palavras. Nenhuma cede. Ele avança entre elas, pesado e dividido.<br>S3: A prioridade final nunca foi definida. O Guardião do Contrapeso carrega o peso das duas versões, a que abre e a que fecha, e sustenta ambas sem escolher. Cada passo dele soa como um protocolo contra o outro. As placas nas paredes rangem, como se tentassem se reordenar. Ele desce o peso sobre você, qualquer que seja a ordem vencedora.<br>S4: A última câmara da Bastilha é um arquivo de emergência com todas as emergências ainda abertas. O Guardião do Contrapeso está no centro, com correntes presas a âncoras que se anulam. Ele não escolhe um lado, porque nunca houve quem lhe mandasse escolher. A contradição o mantém de pé e em movimento. E ela agora aponta para você. | G1: No último nível, placas de ordem cobrem as paredes, e nenhuma foi revogada. O Guardião do Contrapeso sustenta a decisão que ninguém tomou. Pontos de ancoragem prendem a câmara em cada canto, esticados em direções opostas. Algumas ordens mandam abrir, outras mandam fechar, e ele cumpre todas. O grupo é a prioridade nova, e ele se volta para o grupo.<br>G2: Pontos de ancoragem prendem a câmara, e o Guardião do Contrapeso responde a todas as ordens ao mesmo tempo, inclusive contra o grupo. As correntes puxam em direções contrárias e se equilibram no ar. O ruído é o de duas máquinas discutindo sem palavras. Nenhuma cede. Ele avança entre elas, pesado e dividido.<br>G3: A prioridade final nunca foi definida. O Guardião do Contrapeso carrega o peso das duas versões, a que abre e a que fecha, e sustenta ambas sem escolher. Cada passo dele soa como um protocolo contra o outro. As placas nas paredes rangem, como se tentassem se reordenar. Ele desce o peso sobre o grupo, qualquer que seja a ordem vencedora.<br>G4: A última câmara da Bastilha é um arquivo de emergência com todas as emergências ainda abertas. O Guardião do Contrapeso está no centro, com correntes presas a âncoras que se anulam. Ele não escolhe um lado, porque nunca houve quem lhe mandasse escolher. A contradição o mantém de pé e em movimento. E ela agora aponta para o grupo. |

### 10.3 Braseiro

| Variante | Texto |
|---|---|
| Solo | Um fogo baixo arde numa sala de ordem sem placas. Nenhuma prioridade chega até aqui. As ordens da Bastilha ficam do lado de fora, em silêncio. Por um instante, ninguém precisa decidir nada. Aqui você pode descansar. |
| Grupo | Um fogo baixo arde numa sala de ordem sem placas. Nenhuma prioridade chega até aqui. As ordens da Bastilha ficam do lado de fora, em silêncio. Por um instante, ninguém precisa decidir nada. Aqui o grupo pode descansar. |

### 10.4 Derrota com Braseiro ativo

| Variante | Texto |
|---|---|
| Solo 1 | Você cai, e a Bastilha registra a ordem de recolher você, e a ordem contrária também. Por um tempo, nenhuma das duas vence. Então o último Braseiro desempata: o fogo chama, e a ordem do calor prevalece. O fôlego retorna, as feridas se fecham, e você acorda junto às brasas. |
| Solo 2 | Você cai, e todas as placas dizem coisas diferentes sobre o que fazer com você. Nenhuma é obedecida. Só o último Braseiro dá uma instrução simples e clara: voltar. O fogo recompõe o seu corpo, e o fôlego retorna sem protocolo. |
| Solo 3 | Você cai, e a Bastilha arquiva a queda em duas gavetas ao mesmo tempo. O silêncio é de papel e pedra. Mas o último Braseiro não pertence a arquivo algum. Ele reivindica você, e o calor refaz o que a ordem deixou quebrado. |
| Grupo 1 | O último do grupo cai, e a Bastilha registra a ordem de recolher todos, e a ordem contrária também. Por um tempo, nenhuma das duas vence. Então o último Braseiro desempata: o fogo chama, e a ordem do calor prevalece. O fôlego retorna, as feridas se fecham, e todos acordam junto às brasas. |
| Grupo 2 | O último do grupo cai, e todas as placas dizem coisas diferentes sobre o que fazer com eles. Nenhuma é obedecida. Só o último Braseiro dá uma instrução simples e clara: voltar. O fogo recompõe os corpos, e o fôlego retorna sem protocolo. |
| Grupo 3 | O grupo cai, e a Bastilha arquiva a queda em duas gavetas ao mesmo tempo. O silêncio é de papel e pedra. Mas o último Braseiro não pertence a arquivo algum. Ele reivindica todos, e o calor refaz o que a ordem deixou quebrado. |

### 10.5 Derrota final (sem Braseiro)

| Variante | Texto |
|---|---|
| Solo | Você cai, e a Bastilha arquiva o caso sem concluir. Sem um Braseiro aceso, nenhuma ordem manda você de volta. As portas obedecem a uma instrução antiga e se fecham. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você. |
| Grupo | O último do grupo cai, e a Bastilha arquiva o caso sem concluir. Sem um Braseiro aceso, nenhuma ordem manda ninguém de volta. As portas obedecem a uma instrução antiga e se fecham. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um. |

### 10.6 Expiração

| Variante | Texto |
|---|---|
| Solo | A Bastilha esperou, e uma ordem mais antiga prevaleceu sobre a sua. As portas se fecharam por prioridade. O arquivo voltou à ordem de antes, e o que era seu foi guardado. Não resta nenhum registro de que você passou por aqui. |
| Grupo | A Bastilha esperou, e uma ordem mais antiga prevaleceu sobre a do grupo. As portas se fecharam por prioridade. O arquivo voltou à ordem de antes, e o que era do grupo foi guardado. Não resta nenhum registro de que o grupo passou por aqui. |

### 10.7 Abandono

| Variante | Texto |
|---|---|
| Solo | Ainda dá para voltar. Mas a Bastilha não revoga a ordem de quem sai. A saída é registrada, e a incursão fica arquivada. Se sair agora, esta incursão se encerra. |
| Grupo | Ainda dá para voltar. Mas a Bastilha não revoga a ordem de quem sai. A saída é registrada, e a incursão fica arquivada. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você. |

### 10.8 Conclusão

| Variante | Texto |
|---|---|
| Solo | O Guardião do Contrapeso cede, e as ordens em disputa se calam. Nenhuma venceu, e nenhuma foi revogada. As placas continuam nas paredes, mudas. A Bastilha Profunda guarda a decisão que ninguém tomou. Você saiu dela com o que veio buscar. |
| Grupo | O Guardião do Contrapeso cede, e as ordens em disputa se calam. Nenhuma venceu, e nenhuma foi revogada. As placas continuam nas paredes, mudas. A Bastilha Profunda guarda a decisão que ninguém tomou. O grupo saiu dela com o que veio buscar. |

---

## 11. Arquivo do Retorno (`dungeon.confins.arquivo_retorno`), Confins do Véu. Texto inventado.

Local de entrada: Estradas Ausentes. Tom: registro, entrada e saída, estados repetidos que permanecem materialmente presentes. Sem afirmar viagem no tempo.

### 11.1 Entrada

| Variante | Texto |
|---|---|
| Solo | Das Estradas Ausentes, uma porta de registro leva você ao Arquivo do Retorno. Aqui se anotava cada equipe que partia e cada equipe que voltava. As placas de entrada e de saída estão intactas, lado a lado. Algumas se repetem, com o mesmo nome e a mesma marca. Você procura o seu nome entre elas e não tem certeza do que vai achar. |
| Grupo | Das Estradas Ausentes, uma porta de registro leva o grupo ao Arquivo do Retorno. Aqui se anotava cada equipe que partia e cada equipe que voltava. As placas de entrada e de saída estão intactas, lado a lado. Algumas se repetem, com o mesmo nome e a mesma marca. O grupo procura o seu nome entre elas e não tem certeza do que vai achar. |

### 11.2 Abertura dos encontros

| # | Encontro | Criaturas | Solo | Grupo |
|---|---|---|---|---|
| 1 | Mesa de Entrada | Eco sem Origem | S1: Na mesa de entrada, um registro se repete. Um eco sem origem espera ao lado dele e se volta para você.<br>S2: A mesa guarda a mesma marca duas vezes. O eco sem origem a confere, e depois confere você.<br>S3: Ninguém assinou, mas há tinta fresca. Um eco sem origem se vira na sua direção. | G1: Na mesa de entrada, um registro se repete. Um eco sem origem espera ao lado dele e se volta para o grupo.<br>G2: A mesa guarda a mesma marca duas vezes. O eco sem origem a confere, e depois confere o grupo.<br>G3: Ninguém assinou, mas há tinta fresca. Um eco sem origem se vira na direção do grupo. |
| 2 | Ala de Registros | Eco sem Origem, Eco sem Origem | S1: Na ala de registros, o mesmo estado aparece em dois lugares. Dois ecos sem origem o guardam e avançam sobre você.<br>S2: Duas cópias do mesmo registro, lado a lado. Os ecos sem origem se movem em par até você.<br>S3: A ala repete o que já foi escrito. Dois ecos sem origem percorrem as prateleiras e fecham o cerco ao seu redor. | G1: Na ala de registros, o mesmo estado aparece em dois lugares. Dois ecos sem origem o guardam e avançam sobre o grupo.<br>G2: Duas cópias do mesmo registro, lado a lado. Os ecos sem origem se movem em par até o grupo.<br>G3: A ala repete o que já foi escrito. Dois ecos sem origem percorrem as prateleiras e fecham o cerco ao redor do grupo. |
| 3 | Corredor de Volta | Guardião do Retorno | S1: O corredor de volta liga a saída à entrada. O Guardião do Retorno o mantém aberto, nos dois sentidos, e barra você.<br>S2: O Guardião do Retorno confere quem volta e quem parte. Ninguém passa sem registro, e você não tem.<br>S3: Um corredor comprido, e uma só ordem: confirmar o retorno. O guardião do retorno a cumpre diante de você. | G1: O corredor de volta liga a saída à entrada. O Guardião do Retorno o mantém aberto, nos dois sentidos, e barra o grupo.<br>G2: O Guardião do Retorno confere quem volta e quem parte. Ninguém passa sem registro, e o grupo não tem.<br>G3: Um corredor comprido, e uma só ordem: confirmar o retorno. O guardião do retorno a cumpre diante do grupo. |
| 4 | Livro Fechado | Eco sem Origem | S1: As placas de registro de entrada e de saída cercam o livro fechado. Um eco sem origem o protege de você.<br>S2: O livro fechado guarda a última página. O eco sem origem não deixa que você a abra.<br>S3: Entrada e saída, lado a lado. Um eco sem origem lê o que está escrito nelas, e lê você. | G1: As placas de registro de entrada e de saída cercam o livro fechado. Um eco sem origem o protege do grupo.<br>G2: O livro fechado guarda a última página. O eco sem origem não deixa que o grupo a abra.<br>G3: Entrada e saída, lado a lado. Um eco sem origem lê o que está escrito nelas, e lê o grupo. |
| 5 | Sala do Retorno | O Que Chega Antes | S1: Na sala do retorno, O Que Chega Antes já está lá. Placas de entrada e de saída enfileiram os mesmos nomes, lado a lado, intactas. Ele esperava por você, de pé diante do livro de registro. O ar cheira a papel velho e a tinta que nunca secou. Quando você entra, ele já está virado para a porta.<br>S2: O Que Chega Antes aguarda a equipe que ainda não chegou, e você é essa equipe. As placas de registro repetem nomes e marcas, algumas com a mesma letra e o mesmo desgaste. A sala devolve cada som com um atraso estranho, como se já o conhecesse. Nada ali afirma que o tempo andou para trás. Só diz que o registro está feito, e ele o confirma.<br>S3: O registro final já foi feito. O Que Chega Antes o confirma, e se volta para você. As placas de entrada ficam de um lado, as de saída do outro, e as duas fileiras estão completas. Falta só passar pelo meio. O livro de registro está aberto sobre a mesa, com a tinta ainda fresca. Ele não precisa de convite.<br>S4: Entre as placas de entrada e as de saída, uma figura espera junto ao livro fechado. O Que Chega Antes parece ter estado ali desde sempre, e ainda assim se move como quem acaba de chegar. O eco da sala responde a cada passo com o mesmo som, repetido. Não há surpresa nele, e não há pressa. Ele vem até você. | G1: Na sala do retorno, O Que Chega Antes já está lá. Placas de entrada e de saída enfileiram os mesmos nomes, lado a lado, intactas. Ele esperava por o grupo, de pé diante do livro de registro. O ar cheira a papel velho e a tinta que nunca secou. Quando o grupo entra, ele já está virado para a porta.<br>G2: O Que Chega Antes aguarda a equipe que ainda não chegou, e o grupo é essa equipe. As placas de registro repetem nomes e marcas, algumas com a mesma letra e o mesmo desgaste. A sala devolve cada som com um atraso estranho, como se já o conhecesse. Nada ali afirma que o tempo andou para trás. Só diz que o registro está feito, e ele o confirma.<br>G3: O registro final já foi feito. O Que Chega Antes o confirma, e se volta para o grupo. As placas de entrada ficam de um lado, as de saída do outro, e as duas fileiras estão completas. Falta só passar pelo meio. O livro de registro está aberto sobre a mesa, com a tinta ainda fresca. Ele não precisa de convite.<br>G4: Entre as placas de entrada e as de saída, uma figura espera junto ao livro fechado. O Que Chega Antes parece ter estado ali desde sempre, e ainda assim se move como quem acaba de chegar. O eco da sala responde a cada passo com o mesmo som, repetido. Não há surpresa nele, e não há pressa. Ele vem até o grupo. |

### 11.3 Braseiro

| Variante | Texto |
|---|---|
| Solo | Um fogo baixo arde sobre uma mesa de registro vazia. Nenhuma página aqui foi escrita ainda. O cheiro de papel de pedra mistura-se à fumaça. Por um instante, ninguém precisa constar. Aqui você pode descansar. |
| Grupo | Um fogo baixo arde sobre uma mesa de registro vazia. Nenhuma página aqui foi escrita ainda. O cheiro de papel de pedra mistura-se à fumaça. Por um instante, ninguém precisa constar. Aqui o grupo pode descansar. |

### 11.4 Derrota com Braseiro ativo

| Variante | Texto |
|---|---|
| Solo 1 | Você cai, e o Arquivo anota a saída antes que ela aconteça. Por um momento, o seu nome consta em duas colunas. Então o último Braseiro é lido como retorno: o fogo chama, e a página se corrige. O fôlego retorna, as feridas se fecham, e você volta às brasas, registrado de novo como presente. |
| Solo 2 | Você cai, e a placa de saída recebe o seu nome. Logo depois, a de entrada também. O Arquivo não sabe qual vale. O último Braseiro sabe: ele risca a saída, e o calor devolve você à página dos vivos de fôlego e osso. |
| Solo 3 | Você cai, e o seu retorno é anotado antes da queda. Por um instante, tudo já aconteceu duas vezes. Então o último Braseiro apaga a duplicata, e só resta uma versão sua: a que acorda junto ao fogo, com o corpo refeito. |
| Grupo 1 | O último do grupo cai, e o Arquivo anota a saída antes que ela aconteça. Por um momento, o nome de cada um consta em duas colunas. Então o último Braseiro é lido como retorno: o fogo chama, e a página se corrige. O fôlego retorna, as feridas se fecham, e todos voltam às brasas, registrados de novo como presentes. |
| Grupo 2 | O último do grupo cai, e a placa de saída recebe os nomes. Logo depois, a de entrada também. O Arquivo não sabe qual vale. O último Braseiro sabe: ele risca a saída, e o calor devolve todos à página dos vivos de fôlego e osso. |
| Grupo 3 | O grupo cai, e o retorno de todos é anotado antes da queda. Por um instante, tudo já aconteceu duas vezes. Então o último Braseiro apaga a duplicata, e só resta uma versão do grupo: a que acorda junto ao fogo, com os corpos refeitos. |

### 11.5 Derrota final (sem Braseiro)

| Variante | Texto |
|---|---|
| Solo | Você cai, e o Arquivo marca a sua saída sem marcar o retorno. Sem um Braseiro aceso, nenhuma linha fecha a página. A porta de registro se fecha com o último nome ainda em aberto. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você. |
| Grupo | O último do grupo cai, e o Arquivo marca a saída sem marcar o retorno. Sem um Braseiro aceso, nenhuma linha fecha a página. A porta de registro se fecha com o último nome ainda em aberto. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um. |

### 11.6 Expiração

| Variante | Texto |
|---|---|
| Solo | O Arquivo esperou, e o seu registro ficou sem retorno. A página foi fechada com a saída em aberto. A porta de entrada voltou a ser só uma porta. Nenhuma placa guarda o seu nome. |
| Grupo | O Arquivo esperou, e o registro do grupo ficou sem retorno. A página foi fechada com a saída em aberto. A porta de entrada voltou a ser só uma porta. Nenhuma placa guarda o nome do grupo. |

### 11.7 Abandono

| Variante | Texto |
|---|---|
| Solo | Ainda dá para voltar. Mas o Arquivo registra a saída, e o que se registra, consta. Esta página ficará marcada sem conclusão. Se sair agora, esta incursão se encerra. |
| Grupo | Ainda dá para voltar. Mas o Arquivo registra a saída, e o que se registra, consta. Esta página ficará marcada sem conclusão. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você. |

### 11.8 Conclusão

| Variante | Texto |
|---|---|
| Solo | O Que Chega Antes não está mais lá. O registro final finalmente fecha, entrada e saída no mesmo traço. As placas repetidas do Arquivo do Retorno se calam. A página, por fim, tem apenas uma versão. Você saiu dele com o que veio buscar. |
| Grupo | O Que Chega Antes não está mais lá. O registro final finalmente fecha, entrada e saída no mesmo traço. As placas repetidas do Arquivo do Retorno se calam. A página, por fim, tem apenas uma versão. O grupo saiu dele com o que veio buscar. |

---

## 12. Câmara das Contradições (`dungeon.confins.camara_contradicoes`), Confins do Véu. Texto inventado.

Local de entrada: Nó Central. Tom: duas leituras incompatíveis do mesmo fato, nenhuma cede. Sistema criado para reconciliar e que hoje mantém versões excludentes.

### 12.1 Entrada

| Variante | Texto |
|---|---|
| Solo | Do Nó Central, um corredor de referência leva você à Câmara das Contradições. Aqui se conciliavam leituras que discordavam entre si. Hoje as paredes guardam as duas versões, lado a lado, sem se anularem. Cada placa afirma uma coisa, e a vizinha afirma o oposto. Você avança sem saber qual delas está certa. |
| Grupo | Do Nó Central, um corredor de referência leva o grupo à Câmara das Contradições. Aqui se conciliavam leituras que discordavam entre si. Hoje as paredes guardam as duas versões, lado a lado, sem se anularem. Cada placa afirma uma coisa, e a vizinha afirma o oposto. O grupo avança sem saber qual delas está certa. |

### 12.2 Abertura dos encontros

| # | Encontro | Criaturas | Solo | Grupo |
|---|---|---|---|---|
| 1 | Corredor da Referência | Vigia Desfasado | S1: No corredor da referência, uma placa afirma que ele está vazio. Um vigia desfasado o percorre até você.<br>S2: O vigia desfasado e a placa documental discordam sobre você. Ele faz a ronda mesmo assim.<br>S3: A ronda do vigia desfasado chega antes ou depois do tempo. Nunca na hora, e agora é a sua. | G1: No corredor da referência, uma placa afirma que ele está vazio. Um vigia desfasado o percorre até o grupo.<br>G2: O vigia desfasado e a placa documental discordam sobre o grupo. Ele faz a ronda mesmo assim.<br>G3: A ronda do vigia desfasado chega antes ou depois do tempo. Nunca na hora, e agora é a do grupo. |
| 2 | Ponto de Controle | Custódio do Nó Central | S1: No ponto de controle, outra placa nega a primeira. O Custódio do Nó Central confere as duas e barra você.<br>S2: O custódio do Nó Central guarda a passagem, sem decidir qual afirmação vale, e você não passa.<br>S3: Duas versões do mesmo posto. O Custódio do Nó Central cumpre ambas contra você. | G1: No ponto de controle, outra placa nega a primeira. O Custódio do Nó Central confere as duas e barra o grupo.<br>G2: O custódio do Nó Central guarda a passagem, sem decidir qual afirmação vale, e o grupo não passa.<br>G3: Duas versões do mesmo posto. O Custódio do Nó Central cumpre ambas contra o grupo. |
| 3 | Mesa das Ordens | Preceptor de Contradição | S1: O preceptor de contradição ocupa a mesa das ordens. Nenhuma ordem desta mesa confirma a outra, nem a respeito de você.<br>S2: Na mesa, cada ordem anula a anterior. O Preceptor de Contradição as repete sem resolver, e avança sobre você.<br>S3: O pátio de referência está cheio de ordens opostas. O preceptor de contradição emite todas, e uma é contra você. | G1: O preceptor de contradição ocupa a mesa das ordens. Nenhuma ordem desta mesa confirma a outra, nem a respeito do grupo.<br>G2: Na mesa, cada ordem anula a anterior. O Preceptor de Contradição as repete sem resolver, e avança sobre o grupo.<br>G3: O pátio de referência está cheio de ordens opostas. O preceptor de contradição emite todas, e uma é contra o grupo. |
| 4 | Duas Ordens | Custódio do Nó Central, Preceptor de Contradição | S1: Duas ordens, dois executores. O Custódio do Nó Central e o Preceptor de Contradição discordam entre si, e concordam contra você.<br>S2: O registro físico mostra duas versões. O custódio do Nó Central e o preceptor de contradição cumprem uma cada, e ambas passam por você.<br>S3: Um mesmo fato, duas respostas. O custódio do Nó Central e o preceptor de contradição avançam sobre você. | G1: Duas ordens, dois executores. O Custódio do Nó Central e o Preceptor de Contradição discordam entre si, e concordam contra o grupo.<br>G2: O registro físico mostra duas versões. O custódio do Nó Central e o preceptor de contradição cumprem uma cada, e ambas passam pelo grupo.<br>G3: Um mesmo fato, duas respostas. O custódio do Nó Central e o preceptor de contradição avançam sobre o grupo. |
| 5 | Sala da Testemunha | Testemunha Impossível (e Placas de Afirmação) | S1: A Testemunha Impossível viu as duas versões e confirma ambas. Placas de afirmação cercam a sala, cada uma dizendo o oposto da vizinha. Em uma delas, você já a venceu; em outra, você nunca chegou. Nenhuma se apaga. Ela avança, e as duas versões avançam juntas com ela.<br>S2: Duas placas de afirmação cercam a sala, e nenhuma cede à outra. A Testemunha Impossível afirma e nega você ao mesmo tempo, com a mesma calma. As paredes guardam leituras que discordam e que continuam discordando. O ar tem peso de coisa dita duas vezes. Ela se aproxima sem escolher qual das vozes seguir.<br>S3: A última sala exige uma versão só, e a Testemunha Impossível não escolhe. Cada placa ao redor reivindica a sua verdade, em letras limpas, ao lado da contrária. Ela caminha sobre a fronteira entre elas, sem pender para nenhum lado. Quando fala, são duas vozes num mesmo som. E avança sobre você.<br>S4: No centro da Câmara, uma figura parece estar de pé em dois lugares ao mesmo tempo. A Testemunha Impossível olha para você com uma expressão e, logo depois, com a oposta. Atrás dela, as placas de afirmação se contradizem em silêncio. Aqui ninguém concilia nada, só atesta. E o que ela atesta, neste instante, é que você está ao alcance. | G1: A Testemunha Impossível viu as duas versões e confirma ambas. Placas de afirmação cercam a sala, cada uma dizendo o oposto da vizinha. Em uma delas, o grupo já a venceu; em outra, o grupo nunca chegou. Nenhuma se apaga. Ela avança, e as duas versões avançam juntas com ela.<br>G2: Duas placas de afirmação cercam a sala, e nenhuma cede à outra. A Testemunha Impossível afirma e nega o grupo ao mesmo tempo, com a mesma calma. As paredes guardam leituras que discordam e que continuam discordando. O ar tem peso de coisa dita duas vezes. Ela se aproxima sem escolher qual das vozes seguir.<br>G3: A última sala exige uma versão só, e a Testemunha Impossível não escolhe. Cada placa ao redor reivindica a sua verdade, em letras limpas, ao lado da contrária. Ela caminha sobre a fronteira entre elas, sem pender para nenhum lado. Quando fala, são duas vozes num mesmo som. E avança sobre o grupo.<br>G4: No centro da Câmara, uma figura parece estar de pé em dois lugares ao mesmo tempo. A Testemunha Impossível olha para o grupo com uma expressão e, logo depois, com a oposta. Atrás dela, as placas de afirmação se contradizem em silêncio. Aqui ninguém concilia nada, só atesta. E o que ela atesta, neste instante, é que o grupo está ao alcance. |

### 12.3 Braseiro

| Variante | Texto |
|---|---|
| Solo | Um fogo baixo arde num pátio onde só há uma versão. A brasa não discute com ninguém. As placas ao redor estão em branco, como se esperassem. Por um instante, só uma coisa é verdade: o calor. Aqui você pode descansar. |
| Grupo | Um fogo baixo arde num pátio onde só há uma versão. A brasa não discute com ninguém. As placas ao redor estão em branco, como se esperassem. Por um instante, só uma coisa é verdade: o calor. Aqui o grupo pode descansar. |

### 12.4 Derrota com Braseiro ativo

| Variante | Texto |
|---|---|
| Solo 1 | Você cai, e a Câmara registra duas versões do ocorrido: você caiu, e você não caiu. Por um tempo, as duas valem. Então o último Braseiro dá o desempate, e só a versão do fogo permanece. O fôlego retorna, as feridas se fecham, e você acorda junto às brasas, de pé. |
| Solo 2 | Você cai, e uma placa afirma que você está perdido, e outra afirma que nunca esteve. A Câmara não decide. Mas o último Braseiro responde com uma terceira coisa, a única que importa: calor. O fogo refaz o seu corpo, e você volta. |
| Solo 3 | Você cai, e duas versões do silêncio se sobrepõem sobre você. Em uma, o escuro vence. Na outra, vence uma brasa distante. O último Braseiro faz valer a segunda. As feridas se fecham, e o fôlego corre de novo. |
| Grupo 1 | O último do grupo cai, e a Câmara registra duas versões do ocorrido: caíram, e não caíram. Por um tempo, as duas valem. Então o último Braseiro dá o desempate, e só a versão do fogo permanece. O fôlego retorna, as feridas se fecham, e todos acordam junto às brasas, de pé. |
| Grupo 2 | O último do grupo cai, e uma placa afirma que todos estão perdidos, e outra afirma que nunca estiveram. A Câmara não decide. Mas o último Braseiro responde com uma terceira coisa, a única que importa: calor. O fogo refaz os corpos, e todos voltam. |
| Grupo 3 | O grupo cai, e duas versões do silêncio se sobrepõem sobre todos. Em uma, o escuro vence. Na outra, vence uma brasa distante. O último Braseiro faz valer a segunda. As feridas se fecham, e o fôlego corre de novo. |

### 12.5 Derrota final (sem Braseiro)

| Variante | Texto |
|---|---|
| Solo | Você cai, e a Câmara guarda as duas versões sem resolver nenhuma. Sem um Braseiro aceso, nenhuma delas manda você de volta. As portas se fecham, e as placas calam. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você. |
| Grupo | O último do grupo cai, e a Câmara guarda as duas versões sem resolver nenhuma. Sem um Braseiro aceso, nenhuma delas manda ninguém de volta. As portas se fecham, e as placas calam. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um. |

### 12.6 Expiração

| Variante | Texto |
|---|---|
| Solo | A Câmara esperou, e as versões se multiplicaram sem você. Numa delas, você passou. Em outra, nunca chegou. A porta se fechou sem decidir qual vale. |
| Grupo | A Câmara esperou, e as versões se multiplicaram sem o grupo. Numa delas, o grupo passou. Em outra, nunca chegou. A porta se fechou sem decidir qual vale. |

### 12.7 Abandono

| Variante | Texto |
|---|---|
| Solo | Ainda dá para voltar. Mas a Câmara guarda duas versões de quem sai: a que parte e a que fica. Nenhuma das duas decide por você. Se sair agora, esta incursão se encerra. |
| Grupo | Ainda dá para voltar. Mas a Câmara guarda duas versões de quem sai: a que parte e a que fica. Nenhuma das duas decide por você. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você. |

### 12.8 Conclusão

| Variante | Texto |
|---|---|
| Solo | A Testemunha Impossível se cala. As placas de afirmação ficam em branco, uma depois da outra. Nenhuma versão venceu, mas nenhuma ficou de pé. A Câmara das Contradições guarda apenas o silêncio. Você saiu dela com o que veio buscar. |
| Grupo | A Testemunha Impossível se cala. As placas de afirmação ficam em branco, uma depois da outra. Nenhuma versão venceu, mas nenhuma ficou de pé. A Câmara das Contradições guarda apenas o silêncio. O grupo saiu dela com o que veio buscar. |

---

## 13. Identidade das criaturas (texto inventado, exceto onde a Bíblia define)

Cada criatura tem nome (do código), emoji sugerido (único dentro da Masmorra; o mesmo bicho pode repetir emoji em outra Masmorra), aparência e comportamento, e papel no encontro. Respeita os limites de lore já listados: nenhuma criatura é dita morta, consciente, religiosa ou de origem definida onde a Bíblia nega ou cala. "Passivo" e "inativo no início" vêm do código (encontros 4 e 5). Sem números de jogo.

### 13.1 Cripta do Ocaso

| Criatura | Emoji | Aparência e comportamento | Papel |
|---|---|---|---|
| Profanador Calcinado | ⛏️ | Figura enegrecida de fuligem, com uma ferramenta quebrada na mão. Revira o chão sem objetivo claro. Não se diz quem foi. | Encontros 1, 2 e 4. Combatente comum. |
| Carniçal de Fuligem | 🦴 | Criatura magra e encurvada, coberta de cinza. Rasteja entre os ossos dos nichos. | Encontro 2, ao lado do profanador. |
| Guardião das Lápides | 🪦 | Uma lápide que anda sem estar fincada. Pedra sem inscrição, pesada e lenta. | Encontro 3. Elite que barra o corredor. |
| Lápide sem Nome | ⚰️ | Pedra lisa, sem nada gravado, que cerca a câmara. Imóvel. | Encontro 4. Elemento passivo da câmara. |
| O Sem-Nome | 🕯️ | Figura de pé junto à pedra mais funda. Nada nela diz quem foi, e a Cripta não prova o que ela é. | Encontro 5. Chefe. |

### 13.2 Galerias do Vigia

| Criatura | Emoji | Aparência e comportamento | Papel |
|---|---|---|---|
| Vigia Rachado | 🗿 | Figura de pedra riscada de rachaduras. Faz a ronda no mesmo passo, sem vontade que se prove. | Encontros 1 e 2. Combatente comum. |
| Custódio Sem Rosto | 🎭 | Construção asteriana de superfície lisa, sem rosto. Observa e marca o que cruza o posto. | Encontro 2, ao lado do vigia. |
| Vigia Íntegro | 🛡️ | Mesma pedra do vigia, sem uma única falha. Guarda inteira, passo exato. | Encontro 3. Elite. |
| Preceptor Rachado | 📜 | Construção de comando com rachaduras. Tenta restabelecer a ordem na câmara. | Encontro 4. Líder da câmara. |
| Condutor de Guarda | ⚙️ | Peça alinhada na parede que mantém a câmara em funcionamento. Imóvel. | Encontro 4. Elemento passivo. |
| Custódio do Primeiro Selo | 🏛️ | Construção maior, de pedra antiga, que guarda o Primeiro Selo seguindo o protocolo que lhe resta. | Encontro 5. Chefe. |
| Fragmento de Guarda do Selo | 🧩 | Fragmento de pedra que cerca o selo. Inativo no início. | Encontro 5. Elemento do chefe. |

### 13.3 Fosso das Raízes

| Criatura | Emoji | Aparência e comportamento | Papel |
|---|---|---|---|
| Aranha de Cipó | 🕷️ | Aranha de pernas longas que desce por fios e cipós. Sente a passarela vibrar. | Encontros 1 e 2. Combatente comum. |
| Peregrino Enredado | 🧍 | Figura humana presa em raízes, que só se move onde a raiz puxa. Não se diz quem era nem se vive. | Encontro 2, ao lado da aranha. |
| Tecelã do Fosso | 🕸️ | Aranha grande, tecedora de fios grossos e casulos. Espera no centro da trama. | Encontro 3. Elite. |
| Casca Errante | 🪵 | Casca de árvore oca que anda sobre raízes soltas. Lenta e blindada. | Encontro 4. Guardiã dos nós. |
| Nó Pulsante | 🌀 | Nó de raiz que pulsa como pulso lento. Fixo no lugar. | Encontro 4. Elemento passivo. |
| O Que Pende | ⛓️ | Massa de cordas e raízes que pende do alto do vão. Segura e solta. | Encontro 5. Chefe. |
| Raiz de Sustentação | 🌿 | Raiz grossa que sustenta o chefe. Inativa no início. | Encontro 5. Elemento do chefe. |

### 13.4 Santuário do Nó Antigo

| Criatura | Emoji | Aparência e comportamento | Papel |
|---|---|---|---|
| Vigia Enraizado | 👁️ | Figura de pedra asteriana cortada por raízes. Mantém o posto apesar delas. | Encontros 1 e 2. |
| Casca Errante | 🪵 | Casca de árvore oca que anda sobre raízes soltas. | Encontro 2, ao lado do vigia. |
| Custódio Enredado | 🗝️ | Construção asteriana presa e sustentada por raízes ao mesmo tempo. | Encontro 3. Elite. |
| Prelado Enraizado | 🌳 | Figura de pedra e raiz de porte de comando. "Prelado" é nome moderno, sem sentido religioso. | Encontro 4. Líder da câmara. |
| Raiz de Contenção | 🌿 | Raiz grossa que segura o teto da câmara. Imóvel. | Encontro 4. Elemento passivo. |
| Guardião do Nó Antigo | 🪢 | Grande figura de pedra que protege o ponto onde as raízes se juntam. | Encontro 5. Chefe. |
| Selo Radicular | 🌱 | Marca de raiz no chão ao redor do nó. Inativa no início. | Encontro 5. Elemento do chefe. |

### 13.5 Galerias do Meridiano

| Criatura | Emoji | Aparência e comportamento | Papel |
|---|---|---|---|
| Escaravelho de Canal | 🪲 | Escaravelho de carapaça cinza-poeira que se arrasta por calhas e trilhos. | Encontros 1 e 2. |
| Errante das Valas | 🚶 | Figura encurvada que anda pelas valas secas, sempre voltando ao mesmo trecho. | Encontro 2, ao lado do escaravelho. |
| Escavador do Eixo | ⚒️ | Máquina de manutenção com broca, que abre cortes na pedra por rotina. | Encontro 3. Elite. |
| Casco Invertido | 🐚 | Carapaça vazia que anda de cabeça para baixo em relação ao trilho. | Encontro 4. Guardião das balizas. |
| Baliza de Serviço | 🔦 | Poste de serviço que pisca em ordem. Fixo. | Encontro 4. Elemento passivo. |
| O Que Retorna | 🔁 | Forma grande que sempre volta ao ponto de onde saiu. Não se afirma que lembre. | Encontro 5. Chefe. |
| Marco de Retorno | 📍 | Marco de pedra que marca o ponto de volta. Inativo no início. | Encontro 5. Elemento do chefe. |

### 13.6 Observatório Afundado

| Criatura | Emoji | Aparência e comportamento | Papel |
|---|---|---|---|
| Vigia do Meridiano | 🗼 | Figura de pedra vertical, que mantém o prumo mesmo no piso inclinado. | Encontros 1 e 2. |
| Casco Invertido | 🐚 | Carapaça vazia que anda ao contrário do trilho. | Encontro 2, ao lado do vigia. |
| Custódio do Meridiano | 📏 | Construção imóvel e exata no centro da sala. Guarda a medida certa. | Encontro 3. Elite. |
| Preceptor do Eixo | 🧭 | Construção de comando que percorre as balizas e refaz medidas. | Encontro 4. Líder da sala. |
| Baliza de Calibração | 🔆 | Peça luminosa de calibração, fixa no chão. | Encontro 4. Elemento passivo. |
| Guardião da Referência | ⚖️ | Grande construção parada no ponto zero. Tudo é comparado a ele. | Encontro 5. Chefe. |
| Eixo de Calibração | 📐 | Eixo de metal que cruza a sala. Inativo no início. | Encontro 5. Elemento do chefe. |

### 13.7 Enfermaria Afundada

| Criatura | Emoji | Aparência e comportamento | Papel |
|---|---|---|---|
| Transfundido | 🩸 | Figura de corpo percorrido por tubos e linhas de líquido. Segue o procedimento sem saber de que lado. Não se afirma que foi paciente. | Encontros 1, 2 e 4. |
| Curador Vazio | 🩺 | Figura de mãos longas, de aparência clínica, que cuida de leitos sem ninguém. | Encontro 3. Elite. |
| Enxerto de Horto | 🌱 | Planta enxertada que cresce sobre o leito. Blindada por folhas grossas. | Encontro 4, ao lado do transfundido. |
| O Persistente | 💉 | Tratamento que não sabe encerrar. Mantém o procedimento sem alta. Não é pessoa. | Encontro 5. Chefe. |

### 13.8 Cisterna de Transferência

| Criatura | Emoji | Aparência e comportamento | Papel |
|---|---|---|---|
| Vigia Hemaris | 🛡️ | Guarda de dutos que confere válvulas. Mantém a câmara pressurizada. | Encontros 1 e 3. |
| Condutor Rubro | 🔴 | Construção que dirige o fluxo entre canais, marcada de rubro. | Encontro 2. Elite. |
| Executor de Hemaris | 🪓 | Figura pesada que cumpre a ordem de esvaziar o duto. | Encontro 4. Elite. |
| Coração de Transferência | ⚗️ | Nó biotécnico no fim dos dutos. Bombeia, não bate; não é coração literal. | Encontro 5. Chefe. |

### 13.9 Pedreira do Contrapeso

| Criatura | Emoji | Aparência e comportamento | Papel |
|---|---|---|---|
| Operário Petrificado | 🪨 | Figura de pedra em postura de trabalho, que empurra blocos no mesmo gesto. Não se afirma que foi gente. | Encontros 1, 2 e 4. |
| Escaravelho de Basalto | 🪲 | Escaravelho de carapaça de basalto, pesado, que se arrasta pela plataforma. | Encontro 2, ao lado do operário. |
| Prensor Antigo | 🏗️ | Prensa de pedra e ferro que desce em ciclo. | Encontro 3. Elite. |
| Trava de Carga | 🔒 | Trava que segura o contrapeso do pátio. Fixa. | Encontro 4. Elemento passivo. |
| Peso sem Fim | ⚓ | Bloco imenso, cíclico, que desce e volta a subir sem demanda. | Encontro 5. Chefe. |

### 13.10 Bastilha Profunda

| Criatura | Emoji | Aparência e comportamento | Papel |
|---|---|---|---|
| Vigia de Carga | 📦 | Construção blindada que confere cada passagem pela ordem mais recente. | Encontros 1 e 2. |
| Quebra-Cabos | 🐀 | Criatura baixa que rói cabos e apoios. Não segue ordem, só o cabo. | Encontro 2, ao lado do vigia. |
| Custódio de Ponte | 🌉 | Construção que guarda a ponte e decide quem passa, por uma ordem que ninguém lembra. | Encontro 3. Elite. |
| Coordenador de Carga | 📋 | Construção que reorganiza as prioridades da sala, sem conseguir fixar nenhuma. | Encontro 4. Elite. |
| Guardião do Contrapeso | ⚖️ | Grande construção que sustenta a decisão que ninguém tomou. | Encontro 5. Chefe. |
| Ponto de Ancoragem | 🔩 | Ponto fixo que prende a câmara. Inativo no início. | Encontro 5. Elemento do chefe. |

### 13.11 Arquivo do Retorno

| Criatura | Emoji | Aparência e comportamento | Papel |
|---|---|---|---|
| Eco sem Origem | 🔊 | Forma que repete o gesto de um registro, sem fonte que se identifique. Presente materialmente, como o resto do Arquivo. | Encontros 1, 2 e 4. |
| Guardião do Retorno | 🚪 | Construção que confere quem volta e quem parte, nos dois sentidos do corredor. | Encontro 3. Elite. |
| O Que Chega Antes | 📖 | Forma que já está na sala quando a equipe chega. Não se afirma viagem no tempo. | Encontro 5. Chefe. |

### 13.12 Câmara das Contradições

| Criatura | Emoji | Aparência e comportamento | Papel |
|---|---|---|---|
| Vigia Desfasado | 🕰️ | Vigia cuja ronda chega antes ou depois da hora. Nunca coincide com a placa. | Encontro 1. |
| Custódio do Nó Central | 🗄️ | Construção que guarda o posto e cumpre as duas versões sem decidir. | Encontros 2 e 4. Elite. |
| Preceptor de Contradição | 🔀 | Construção que emite ordens opostas sem resolver. | Encontros 3 e 4. Elite. |
| Testemunha Impossível | 👤 | Forma que confirma as duas versões do mesmo fato. | Encontro 5. Chefe. |
| Placa de Afirmação (A e B) | 🪧 | Placa documental que afirma uma versão e é contrariada pela outra. Inativa no início. | Encontro 5. Elemento do chefe. |

Ajuste de abertura feito por coerência com a identidade: na Bastilha Profunda, encontro 2, o quebra-cabos agora "rói os apoios" (é uma criatura, não cumpre ordem).

## 14. Pontos técnicos para quem implementar (não aplicado)

- Hoje `COMPLETED_TEXT`, `FAILED_TEXT`, `EXPIRED_TEXT`, `ABANDON_TEXT` e o texto do Braseiro e da derrota são constantes únicas. Seria preciso um dicionário por `family_id` com chaves solo/grupo. Isso é com o `programmer`.
- **Escolha da variante (aberturas e Derrota com Braseiro):** pela **posição da vez**, isto é, a ordem do combate na run, rodando 1-2-3-1-2-3. Assim a variante nunca repete a anterior. Não usar sorteio. Para a Derrota com Braseiro, a posição da vez conta as derrotas com Braseiro da run (ou usa a mesma ordem de combate; escolha do `programmer`).
- A abertura é a mesma narração no topo da tela de combate e na tela "Escolha o Alvo". O texto escolhido deve ser o mesmo nas duas telas dentro do mesmo combate (derivar da posição da vez, não de novo sorteio por tela).
- Cada Masmorra tem 5 encontros × 3 variantes × 2 modos (Solo, Grupo) de abertura, e 3 + 3 variantes de Derrota com Braseiro.
- A entrada só é exibida quando `view.ordinal <= 1`.
- Os valores atuais de `environment` são ids em alguns casos (ex. Cripta); o programador confirma de onde vêm os textos de abertura exibidos hoje.
- `FAMILY_CONTRACTION` não é necessário nestes textos: já trazem a contração certa por Masmorra.
- Os textos de Entrada usam o nome do Local de origem (ex. Mata Suspensa, Claustro das Raízes, Canais Secos). Se a Masmorra puder ser aberta de outro Local, tirar essa menção.

## 15. Dúvidas que só o autor resolve

1. **Entrada cita o Local de origem.** Confirma que cada Masmorra é aberta a partir do Local citado? Se for aberta de qualquer lugar, retiro a menção.
2. **Emojis das criaturas.** Os emojis da seção 13 são sugestões. Se o jogo já tiver emoji próprio para alguma dessas criaturas (por exemplo as que também aparecem fora das Masmorras, como Casca Errante e Casco Invertido), prevalece o do jogo?
3. **Peregrino Enredado e Transfundido.** Descrevi como figuras humanas presas ou ligadas a tubos, sem dizer se vivem nem quem foram. Aceita esse limite, ou prefere definir mais?
