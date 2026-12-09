# ASTERION — Textos de Passivas, Legado e Marcas — v0.1.0 VARIANTES

Status: **PROPOSTA, aguarda escolha do autor.** Base: spec `ASTERION_SPEC_RECURSOS_DE_CLASSE_E_MENU_PASSIVAS_v0.2.0_PARA_APROVACAO.md` (Partes 3, 4.5 e 4.6).
Molde: itálico curto, 2 a 4 frases, sem números inventados. Onde aparece `{valor}`, a tela preenche com a constante do código. A variante **[RECOMENDADA]** é a sugestão do narrative-designer; as outras são alternativas de tom.
Nenhuma regra, número ou lore novo foi criado: os textos só descrevem o que a spec e o código já definem.

---

## 0. Levantamento do que falta

| Item | Situação | Ação |
|---|---|---|
| Recursos de Classe (7 textos + linhas de Arte) | Não existe texto narrativo | Escrito abaixo (seção 1) |
| Passivas de Raça (5) | **Todas já existem** em `creation_catalog.json` (Adaptabilidade, Eco do Véu, Tenacidade Cinérea, Fome Hemária, Primeiro Clarão), com nome, emoji e efeito | **Nada reescrito.** Ver pergunta P1 |
| Passivas dos Caminhos (12) | `paths.py` só tem `passive_summary` técnico, sem descrição narrativa em itálico | Escrito abaixo (seção 2) para os 12 |
| Aviso "sem Caminho" | Só há o exemplo do Tecelão na spec 4.3 | 3 variantes (seção 3) |
| Legado (6 estados) | 1 versão na spec | 3 variantes cada (seção 4) |
| Marcas de Legado (10) | A spec já traz as 10 (Bolsa Funda, Banca Extra, Chamado do Braseiro na 4.6 B/C/E, mais 7 na tabela) | **Sem lacuna. Nada escrito.** |

---

## 1. Recursos de Classe

Cada texto é o itálico da Seção 2 da tela Passivas. Os campos (Bônus, Duração, Gera, Consome, Alvo) vêm do código e não são tratados aqui.

### 1.1 Retaliação (Sentinela)

- **A** *Todo golpe aparado deixa a guarda carregada. O Sentinela guarda a força do impacto que suportou e a devolve no golpe seguinte, antes que ela se dissipe.*
- **B [RECOMENDADA]** *O Sentinela não foge do impacto: absorve e responde. Defender contra um golpe direto acumula a força recebida, e o próximo ataque a libera de uma vez. Se demorar, ela se perde.*
- **C** *A dor suportada não some, muda de mãos. Quem se defende bem aprende a devolver o que recebeu, mas só no instante seguinte.*

### 1.2 Mira (Vigia)

- **A** *O Vigia não perde o alvo de vista. Cada tiro que acerta fixa o olhar um pouco mais, e a pontaria melhora enquanto a presa continuar à vista.*
- **B [RECOMENDADA]** *Quem vigia aprende a presa. Cada Dano Direto que acerta deixa uma Mira no alvo, e cada Mira afina a percepção e o golpe crítico. Se o Vigia desvia o olhar por tempo demais, a Mira se apaga.*
- **C** *A paciência é a arma do Vigia. O alvo que já foi atingido fica marcado pelo olhar, e o próximo disparo parte de um ponto mais certo.*

### 1.3 Trama (Tecelão)

- **A** *Cada Arte do Tecelão deixa um fio solto no ar. Se a próxima for diferente, as duas se entrelaçam e a segunda sai mais forte. Repetir a mesma Arte desfaz o fio.* (texto da spec 4.3, mantido como base)
- **B [RECOMENDADA]** *Toda Arte do Tecelão deixa um fio no ar, seja de dano, Cura ou Barreira. Uma Arte diferente puxa esse fio e sai fortalecida. Repetir a mesma só o desfaz.*
- **C** *O Tecelão não lança Artes isoladas: ele as costura. O que veio antes sustenta o que vem depois, desde que o desenho mude.*

### 1.4 Presságio, ofensivo (Oráculo)

- **A** *Antes de ferir, o Oráculo anuncia. Um veneno ou maldição lançado planta o presságio no alvo, e o próximo dano contra ele cai como a profecia cumprida.*
- **B [RECOMENDADA]** *O mal anunciado tende a se cumprir. Quando o Oráculo aplica DoT ou Debuff, o alvo carrega um Presságio, e o próximo dano que ele sofrer pesa mais. A profecia tem prazo: se não se cumprir, desfaz-se.*
- **C** *Quem foi amaldiçoado já está meio caído. O Oráculo apenas espera o golpe que confirma o que a maldição disse.*

### 1.5 Presságio, defensivo (Oráculo)

- **A** *O Oráculo também prevê o que protege. Uma Barreira ou um Buff deixam no ar um sinal de amparo, e a próxima Cura ou Barreira chega mais forte por causa dele.*
- **B [RECOMENDADA]** *Nem todo presságio é de ruína. Ao conceder Barreira ou Buff, o Oráculo deixa um sinal de amparo, e a próxima Cura ou Barreira o aproveita e sai reforçada. Sem uso, o sinal some.*
- **C** *A proteção também pode ser anunciada. O que o Oráculo resguarda hoje fortalece o que ele resguardar logo em seguida.*

### 1.6 Fulgor e Julgamento (Luminar)

- **A** *A luz do Luminar corre nos dois sentidos. O dano acende o Fulgor, que amplia o amparo seguinte. O amparo acende o Julgamento, que dá peso ao golpe seguinte.*
- **B [RECOMENDADA]** *A luz do Luminar não se gasta, circula. Ferir acende o Fulgor, e a próxima Cura ou Barreira o consome. Amparar acende o Julgamento, e o próximo dano o consome. Quem alterna, nunca deixa a luz parada.*
- **C** *O Luminar condena e protege com o mesmo fogo. O que se faz de um lado alimenta o outro, desde que a mão não demore a mudar.*

### 1.7 Brecha (Errante)

Base já na spec 4.2 (A). Alternativas:

- **A** *O Errante não luta de frente: ele abre feridas e espera o momento certo. Quando uma Arte sua aplica Veneno, Sangramento ou um Debuff, o inimigo fica com uma Brecha. A próxima Arte de Dano Direto contra ele atravessa essa abertura e causa mais dano. Só um inimigo pode estar marcado por vez.* (spec)
- **B [RECOMENDADA]** *O Errante fere para abrir caminho. Veneno, Sangramento ou Debuff deixam uma Brecha no alvo, e a próxima Arte de Dano Direto passa por ela com mais força. Só uma presa por vez carrega a abertura.*
- **C** *Toda defesa tem uma falha, e o Errante sabe esperar por ela. Primeiro enfraquece, depois golpeia pela fresta.*

### 1.8 Linha da Arte (gera ou consome recurso)

Texto curto de uma linha, no lugar de "prepara ou consome a janela". O exemplo da spec é "Gera Trama, ou consome uma Trama ativa: +10%".

| Caso | A | B [RECOMENDADA] | C |
|---|---|---|---|
| Só gera | Gera {recurso} | Gera {recurso} no alvo | Deixa {recurso} |
| Só consome | Consome {recurso}: {bônus} | Consome {recurso} ativo: {bônus} | Gasta {recurso}: {bônus} |
| Gera e consome | Gera {recurso}, ou consome um ativo: {bônus} | Gera {recurso}, ou consome um {recurso} ativo: {bônus} | Cria {recurso}; se já houver um, gasta-o: {bônus} |
| Condição de classe (ex.: Retaliação) | Gera Retaliação ao Defender | Defender gera Retaliação; o próximo golpe a consome | Defender prepara Retaliação |

---

## 2. Passivas dos Caminhos (12)

`paths.py` só tem o resumo técnico (`passive_summary`). Abaixo, o itálico narrativo para a tela, seguido dos campos do código. Os números vêm de `paths.py`.

### Sentinela

**Bastião · Fortaleza**
- **A** *O Bastião transforma a guarda em muralha. Quem se defende bem erguido ganha uma proteção extra, e as Barreiras que concede resistem mais.*
- **B [RECOMENDADA]** *No Bastião, defender é construir. Aparar um golpe direto e carregar Retaliação ergue também uma Barreira, e todas as suas Barreiras saem mais firmes.*
- **C** *A pedra não se vinga, só aguenta. O Bastião aguenta tão bem que o próprio impacto vira escudo.*

**Devastador · Ímpeto Doloroso**
- **A** *O Devastador responde à dor com fúria. Um golpe pesado recebido acende o próximo ataque, desde que ele venha logo.*
- **B [RECOMENDADA]** *A dor é combustível. Quando um golpe forte atinge o Devastador, sua próxima Arte de Dano Direto cai com mais força, se ele a usar a tempo.*
- **C** *Quem sangra e continua de pé tem raiva a gastar. O Devastador a devolve na primeira Arte que puder.*

### Errante

**Carrasco · Sentença**
- **A** *O Carrasco reconhece quando a presa já não tem para onde fugir. Contra um inimigo à beira da morte, cada golpe vem para encerrar.* (spec 4.2, mantido)
- **B [RECOMENDADA]** *Contra quem já está caindo, o Carrasco não hesita. Dano Direto em alvo ferido de morte causa mais Dano Final.*
- **C** *Ele não perde tempo com quem ainda luta: espera o momento em que o fim é só questão de golpe.*

**Sabotador · Interferência**
- **A** *O Sabotador faz as fraquezas durarem. O que ele enfraquece demora a se recompor, e o inimigo carrega o prejuízo por mais tempo.*
- **B [RECOMENDADA]** *Para o Sabotador, um Debuff curto é só um começo. Os enfraquecimentos que ele aplica, sem ser controle rígido, duram um turno a mais, até um limite.*
- **C** *Uma falha plantada com cuidado se estende. O Sabotador sabe quanto tempo o dano sutil leva para pesar.*

### Vigia

**Atirador · Mira Perfeita**
- **A** *O Atirador vive de um alvo só. Quanto mais Miras acumula nele, mais certo é o disparo, e a última é a que decide.*
- **B [RECOMENDADA]** *O Atirador concentra o olhar numa presa. Cada Mira aguça sua pontaria, e a Mira final abre caminho para o golpe crítico.*
- **C** *Menos alvos, mais certeza. O Atirador troca amplitude por precisão.*

**Rastreador · Rastros Múltiplos**
- **A** *O Rastreador segue várias pistas ao mesmo tempo. Mira em poucos alvos, e aquilo que fere ou atrasa a presa também a marca.*
- **B [RECOMENDADA]** *O Rastreador conhece mais de uma trilha. Mantém Miras em vários inimigos ao mesmo tempo, e DoT ou lentidão também deixam o rastro.*
- **C** *Nenhum vulto escapa inteiro. O Rastreador divide o olhar sem perder o cheiro de nenhum deles.*

### Tecelão

**Conjurador · Convergência**
- **A** *No Conjurador, os fios convergem para o dano. Uma Trama gasta num golpe rende muito mais do que gasta em amparo.*
- **B [RECOMENDADA]** *O Conjurador entrelaça para ferir. A Trama consumida por uma Arte de dano rende um bônus maior; por Cura ou Barreira, um bônus menor.*
- **C** *Tudo o que ele tece aponta para o golpe. O amparo ainda serve, mas a ofensiva é onde o desenho se fecha.*

**Rúnico · Inscrição**
- **A** *O Rúnico inscreve a proteção no ar. A Trama gasta numa Cura ou Barreira rende mais, e o dano aproveita menos.*
- **B [RECOMENDADA]** *O Rúnico entrelaça para proteger. A Trama consumida por Cura ou Barreira rende um bônus maior; por dano, um bônus menor.*
- **C** *As runas guardam melhor do que ferem. Seu fio dura mais quando serve a quem precisa de amparo.*

### Oráculo

**Agoureiro · Mau Presságio**
- **A** *O Agoureiro faz da ruína a sua especialidade. O Presságio ofensivo, quando cumprido, pesa mais do que nas mãos de qualquer outro Oráculo.*
- **B [RECOMENDADA]** *O Agoureiro anuncia desgraças e as vê cumprir. O Presságio Ofensivo consumido rende um bônus maior; o Defensivo segue como era.*
- **C** *Quando ele fala em mau agouro, o mundo tende a concordar.*

**Invocador · Tríade**
- **A** *O Invocador alterna manifestações como quem troca de voz. Chamar uma diferente da anterior, em pouco tempo, fortalece o chamado.*
- **B [RECOMENDADA]** *O Invocador ganha força na variedade. Usar uma manifestação diferente da anterior, dentro do prazo, dá um bônus de potência.*
- **C** *Nenhuma presença se repete duas vezes seguidas. O que vem em seguida chega mais forte por ser diferente.*

### Luminar

**Guardião · Aurora**
- **A** *No Guardião, a luz serve primeiro para amparar. O Fulgor reforça a Cura e a Barreira, e o Julgamento pesa pouco no golpe.*
- **B [RECOMENDADA]** *O Guardião acende a aurora para quem precisa. O Fulgor consumido numa Cura ou Barreira rende um bônus maior; o Julgamento em Dano Direto, um bônus menor.*
- **C** *Primeiro proteger, depois ferir. A luz do Guardião chega antes aos que precisam dela.*

**Inquisidor · Julgamento Implacável**
- **A** *O Inquisidor julga sem pressa e executa sem pena. O Julgamento pesa muito no golpe, e o Fulgor serve pouco ao amparo.*
- **B [RECOMENDADA]** *O Inquisidor acende a luz para condenar. O Julgamento consumido em Dano Direto rende um bônus maior; o Fulgor em Cura ou Barreira, um bônus menor.*
- **C** *A sentença vem antes do consolo. O que o Inquisidor protege é só o que lhe permite continuar julgando.*

---

## 3. Aviso "sem Caminho" (liberado no Nível 10)

Linha exibida na Seção 3 da tela Passivas, no lugar da passiva do Caminho. O nível vem da constante do código, sem número fixo no texto.

- **A** *Você ainda não escolheu um Caminho. Quando escolher, ele muda o bônus da sua {recurso}.* (spec 4.3, para classes com recurso; a classe entra por placeholder)
- **B [RECOMENDADA]** *Seu Caminho ainda não se revelou. Ele se abre no Nível {nível}, e então muda a forma como o seu {recurso} age.*
- **C** *Nenhum Caminho marca você ainda. Ao chegar ao Nível {nível}, você poderá escolher o rumo do seu instinto de classe.*

---

## 4. Legado (4.5) — 6 descrições, 3 variantes cada

Sem números inventados. Para manter a linha de "vidas" coerente, só aparecem contagens que o Legado já indica (I a V).

**Sem Legado**
- **A [RECOMENDADA]** *Toda jornada tem um limite, e quem o alcança descobre que ainda há caminho além dele. A Ascensão devolve você ao primeiro passo, mas carrega tudo o que foi conquistado. Nenhum Legado foi deixado ainda.* (spec, com corte da última frase por concisão; a original continua válida)
- **B** *O topo ainda não pediu nada de você. Quando pedir, a Ascensão levará você de volta ao início sem tirar o que conquistou. Por ora, nenhum Legado foi deixado.*
- **C** *Um nome sem Legado é um nome sem sombra. A primeira Ascensão ainda espera por você ao fim do caminho.*

**Legado I**
- **A [RECOMENDADA]** *Você já caiu uma vez até o início e se levantou mais forte. O primeiro Legado é uma cicatriz que não dói: lembra que o fim de uma jornada pode ser só a véspera de outra.* (spec)
- **B** *Uma vez você chegou ao fim e escolheu recomeçar. Não é fraqueza voltar ao início: é saber que o caminho se refaz.*
- **C** *A primeira volta deixa um sinal discreto. Ninguém repara, mas você carrega o peso de quem já viu o topo.*

**Legado II**
- **A [RECOMENDADA]** *Duas vidas inteiras cabem agora no mesmo corpo. O mundo ainda não sabe quem você é, mas as cinzas por onde você passa começam a reconhecer seus passos.* (spec)
- **B** *Duas jornadas, um só nome. O que se aprende na segunda é o que a primeira não sabia ensinar.*
- **C** *Recomeçar pela segunda vez já não assusta. Os caminhos parecem mais curtos para quem os percorreu antes.*

**Legado III**
- **A [RECOMENDADA]** *Três vezes você chegou ao topo e escolheu descer. Os veteranos param de rir quando ouvem o seu nome, porque ninguém recomeça tanto sem saber exatamente o que está buscando.* (spec)
- **B** *Três ciclos fecharam-se e você continua aqui. Quem o vê passar já não pergunta por que volta: pergunta o que ainda procura.*
- **C** *A terceira volta já não é recomeço, é ofício. O mundo aprendeu a respeitar quem não se cansa de voltar.*

**Legado IV**
- **A [RECOMENDADA]** *Poucos chegaram tão longe, e menos ainda tiveram coragem de voltar ao início tantas vezes. Falta um último passo para que a sua história deixe de ser sua e se torne parte de Asterion.* (spec)
- **B** *Quatro vezes você refez o caminho. Resta um passo, e então o seu nome deixa de ser só seu.*
- **C** *Quase ninguém chega a este ponto. Você sabe que falta pouco e sabe também o quanto custou chegar até aqui.*

**Legado V**
- **A [RECOMENDADA]** *Não há mais Ascensão a buscar. Cinco vidas, cinco recomeços, e um nome que agora pertence às crônicas. Daqui em diante, cada passo seu é a herança que outros tentarão alcançar.* (spec)
- **B** *O ciclo se fechou. Cinco vezes você voltou ao início e cinco vezes subiu de novo; agora o caminho fica para quem vier depois.*
- **C** *Não há mais topo a alcançar, só rastros a deixar. O que você foi já é parte do que Asterion lembra.*

---

## 5. Marcas de Legado (4.6)

**Sem lacuna.** A spec já traz as 10 descrições: Bolsa Funda (4.6 C), Banca Extra (B), Chamado do Braseiro (E), e as 7 da tabela (Armazém Amplo, Entregas Guardadas, Pregão Constante, Sexta Doutrina, Vigia do Vigor, Mensageiro, Lembrete de Recargas). Nenhuma variante foi escrita. Se o autor quiser alternativas de tom, peça numa conversa nova.

---

## 6. Perguntas ao autor

- **P1 (Raças).** As 5 passivas de Raça no `creation_catalog.json` são técnicas (efeito com números). A spec 4.2 e 4.3 mostram para Fome Hemária e Eco do Véu um itálico narrativo diferente do catálogo, mas o CA13 exige texto igual ao catálogo. Qual vale na tela Passivas? Se for o narrativo, escrevo as 5.
- **P2 (Caminhos).** As descrições da seção 2 incluem só o efeito qualitativo; os números ficam para os campos da tela. Está certo, ou a descrição deve repetir o `passive_summary` de `paths.py`?
- **P3 (Presságio).** A spec trata Presságio ofensivo e defensivo como dois textos de uma mesma passiva. Eles aparecem separados ou juntos na tela do Oráculo?
- **P4 (Nível do Caminho).** O aviso "sem Caminho" usa `{nível}`. Confirmar que o valor vem do código e que é 10, como indicado no pedido.
