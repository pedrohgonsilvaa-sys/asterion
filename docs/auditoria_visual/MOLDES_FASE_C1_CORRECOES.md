# Moldes da Fase C1: correções

Só as correções pedidas em 2026-12-03 (2ª e 3ª rodadas incluídas: emoji da arma, Artes e Talentos com
o efeito na descrição, botões dos Talentos, 🚫 nas Doutrinas, lore das Aparências, Materiais,
nomes das Runas e nomes curtos). O resto
de `MOLDES_FASE_C1.md` está aprovado.

**Sobre a quebra de linha em "nas masmorras":** a quebra veio do arquivo de moldes (eu quebrei
as linhas no meio para caber na tela do editor). No jogo o texto sai corrido. Neste arquivo
cada narração fica numa linha só, e no código vou conferir que as frases emendadas sempre
levam espaço entre as partes.

---

## 1. Equipamentos

```
[asset: personagem]

🛡️ **Equipamentos**

*Cada peça que você carrega conta um pedaço da estrada: aço lascado, couro curtido pela fuligem, um amuleto que ainda guarda calor. É isso que fica entre a sua pele e o que espreita nas cinzas.*

📄 **Página** · `1/2`

✋ **Principal:**
⚪️ Cajado de Freixo
❤️ `+12 HP` · 🗡️ `+9 ATQ`
🎯 `+2% Precisão`

🤚 **Secundária:**
🚫 Vazio

🪖 **Cabeça:**
🔵 Elmo de Fuligem
❤️ `+20 HP` · 🛡️ `+6 DEF`

🥋 **Torso:**
⚪️ Gibão Remendado
❤️ `+30 HP` · 🛡️ `+8 DEF`
💨 `+1 AGI`
```

```
[✋ Principal] [🤚 Secundária]
[🪖 Cabeça] [🥋 Torso]
[▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

Posição travada:

```
🤚 **Secundária:**
🔒 Bloqueada pela Arma Principal (2H)
```

Sem nada para equipar:

```
🛡️ **Equipamentos**

*Nenhuma peça da sua bolsa serve nesta posição. Novas peças surgem pela estrada, nas masmorras e nas mãos de quem forja.*
```

## 2. Detalhe do equipamento

Ordem nova: atributos; linha em branco; Runa e Encantamento (cada um no mesmo formato);
linha em branco; informações. O emoji do título é o da raridade do item (⚪️ Comum, 🔵 Raro…),
o mesmo da lista de Equipamentos.

```
[asset: personagem]

⚪️ **Cajado de Freixo**

*Uma haste de madeira escura, polida pelas mãos de quem veio antes. Na ponta, o veio se fecha num nó onde a vontade se acumula, e quem sabe escutar sente o cajado responder antes do gesto.*

❤️ **HP** · `+12`
🗡️ **ATQ** · `+9`
🎯 **Precisão** · `+2%`

🔷 **Runa** · `Olho da Fresta`
🎯 `+2% Precisão`

💫 **Encantamento** · `Eco do Presságio`
💥 `+3% Crítico`

✨ **Grau** · `I`
⚪️ **Raridade** · `Comum`
📦 **Quantidade** · `1`
✋ **Empunhadura** · `2 Mãos`
🎓 **Proficiência** · `Cajado`
🔗 **Vínculo** · `Vinculado`
```

## 3. Inventário: aviso de filtro vazio

Contei os avisos do jogo: **37 sem negrito e 2 com negrito**. Fica **sem negrito**, e os 2
com negrito passam para o padrão.

| Filtro | Aviso |
|---|---|
| Todos | ⚠️ Sua bolsa está vazia. O que você encontrar pela estrada aparece aqui. |
| Equipamentos | ⚠️ Você não carrega nenhum Equipamento fora do corpo. |
| Consumíveis | ⚠️ Você não carrega nenhum Consumível agora. |
| Materiais | ⚠️ Você não carrega nenhum Material agora. |
| Runas | ⚠️ Você não carrega nenhuma Runa agora. |

## 4. Poção de Cura (vale para todos os Consumíveis)

`Somente em Combate PvE` vira `Combate PvE`; `Fora de Combate` continua.

```
[asset: personagem]

❤️‍🩹 **Poção de Cura**

*Um frasco de vidro grosso, selado com cera escura. O líquido é vermelho e espesso, cheira a ferro e erva amarga; desce queimando e, por um instante, a carne aberta lembra como se fechar. Recupera 22% do seu HP Máximo.*

❤️ **Cura** · `22% HP Máximo`
🎯 **Alvo** · `Próprio`

✨ **Grau** · `I`
📦 **Quantidade** · `3`
⚔️ **Uso** · `Combate PvE`
🧪 **Tipo** · `Consumível · Cura`
```

Igual às Artes e aos Talentos: a descrição termina dizendo o que o Consumível faz. As
informações continuam embaixo.

| Consumível | Descrição |
|---|---|
| Poção de Cura | Um frasco de vidro grosso, selado com cera escura. O líquido é vermelho e espesso, cheira a ferro e erva amarga; desce queimando e, por um instante, a carne aberta lembra como se fechar. Recupera 22% do seu HP Máximo. |
| Purificação | Uma essência clara que dissolve males que ainda se agarram ao corpo. Limpa o organismo de maldições passageiras. Remove 1 efeito negativo de você. |
| Antídoto | Um preparo amargo que combate venenos e queimaduras persistentes. Interrompe o mal antes que ele consuma quem o sofre. Remove 1 efeito de dano contínuo (Veneno, Sangramento ou Queimadura) de você. |
| Vigor | Uma infusão forte que devolve fôlego a quem já cansou de caminhar. Renova a disposição para a jornada. Recupera 25% do seu Vigor máximo; só pode ser usado fora de combate e com o Vigor abaixo da metade. |
| Proteção | Um tônico que endurece o corpo por instantes, formando uma camada de proteção contra o próximo golpe. Cria em você uma Barreira de 12% do seu HP Máximo por 2 turnos. |
| Dissipador | Um pó volátil lançado contra o inimigo, capaz de desfazer proteções e fortalecimentos que ele sustenta. Remove 1 efeito positivo removível do inimigo; se o efeito acumular, ele perde 1 Acúmulo. |
| Resguardo | Um amuleto de uso único que guarda o portador contra a primeira influência hostil que o alcançar. Por 2 turnos, bloqueia o primeiro efeito negativo removível que tentar atingir você; o dano do golpe continua normalmente. |

## 5. Artes

### 5.1 Lista

A Arte equipada mostra o emoji da categoria (não mais ✅). Linha em branco depois de
`Artes Equipadas:`.

```
[asset: personagem]

🧿 **Artes**

*Uma Arte é um gesto treinado até virar instinto: o corpo lembra antes da cabeça. Você só consegue manter algumas prontas de cada vez; escolha as que vão com você para a luta.*

📄 **Página** · `1/3`

🛡️ **Artes da Classe** · `Sentinela`

⚔️ **Golpe de Guarda** · `Nv. 1`
🌀 **Quebra-Postura** · `Nv. 4`
✨ **Muralha Breve** · `Nv. 7`
🔒 **Impacto Resoluto** · `Nv. 9`
🔒 **Firmeza** · `Nv. 18`
🔒 **Golpe de Rechaço** · `Nv. 34`

📜 **Artes Equipadas:**

⚔️ Golpe de Guarda
🚫 Vazio
🚫 Vazio
```

```
[⚔️ Golpe de Guarda]
[🌀 Quebra-Postura]
[✨ Muralha Breve]
[🔒 Impacto Resoluto]
[🔒 Firmeza]
[🔒 Golpe de Rechaço]
[▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 5.2 Detalhe

Sai o bloco "Como funciona". A descrição conta como o golpe acontece e termina dizendo o que
ele faz, com os números (ajuda nas Artes mais complexas). As linhas de informação continuam.

```
[asset: personagem]

🌀 **Quebra-Postura**

*Você mira o ponto onde a armadura do inimigo se apoia e golpeia de lado. A peça cede, e por alguns turnos ele fica mais exposto aos golpes que vêm depois. Causa 90% do ATQ e aplica −10% DEF por 2 turnos.*

⚔️ **Dano** · `90% ATQ`
🌀 **Efeito** · `−10% DEF (2T)`
🎯 **Alvo** · `1 Inimigo`
⏳ **Recarga** · `3 Rodadas`

📑 **Status** · `Desbloqueada`
🔓 **Desbloqueio** · `Nv. 4`
```

```
[1️⃣ Equipar na Arte I]
[2️⃣ Equipar na Arte II]
[❌ Desequipar da Arte III]   (no espaço onde ela já está)
[↩️ Retornar]
[🏠 Menu Principal]
```

Duração passa de `· 2T` para `(2T)` em todas as linhas de efeito e barreira.

**Correção do Alvo (pergunta 7):** Muralha Breve e Véu Premonitório passam a mostrar
`🎯 Alvo · Você`.

### 5.3 Descrições das 84 Artes (sem variantes)

A descrição conta como o golpe acontece e termina dizendo o que ele faz, com os números.
As Artes não terão variantes.

**Sentinela**

| Arte | Descrição |
|---|---|
| Golpe de Guarda | Você firma o escudo à frente e avança com o peso do corpo atrás da lâmina. O golpe sai direto, sem floreio, e acerta o inimigo antes que ele saia da sua guarda. Causa 110% do ATQ. |
| Quebra-Postura | Você mira o ponto onde a armadura do inimigo se apoia e golpeia de lado. A peça cede, e por alguns turnos ele fica mais exposto aos golpes que vêm depois. Causa 90% do ATQ e aplica −10% DEF por 2 turnos. |
| Muralha Breve | Você planta os pés e fecha a guarda como uma porta de ferro. Uma barreira se forma à sua frente e segura os próximos golpes antes que alcancem o corpo. Cria em você uma Barreira de 70% do ATQ por 2 turnos. |
| Impacto Resoluto | Você recua meio passo só para ganhar impulso e desce a arma com tudo. É um golpe pesado e honesto, feito para machucar fundo. Causa 135% do ATQ. |
| Firmeza | Você respira fundo, crava os pés no chão e endurece o corpo inteiro. Por alguns turnos, os golpes do inimigo encontram mais resistência do que esperavam. Concede a você +12% DEF por 2 turnos. |
| Golpe de Rechaço | Você devolve o impacto que acabou de receber com a força guardada nele. Se a sua Retaliação estiver pronta, o golpe encontra a brecha com ainda mais precisão. Causa 145% do ATQ. Com Retaliação ativa, ganha +10% de Precisão. |
| Escudo de Cinzas | Você ergue a guarda e a fuligem ao redor se fecha sobre você como uma segunda armadura. A barreira absorve os golpes até se desfazer em cinza. Cria em você uma Barreira de 95% do ATQ por 2 turnos. |
| Interpor | Você se coloca entre o golpe e quem precisa de proteção, seja você mesmo ou um aliado. O próximo golpe que chegar ali perde parte da força. Reduz em 25% o próximo Dano Direto recebido por você ou por um aliado, por até 2 turnos. |
| Contra-Golpe | Você espera o inimigo se comprometer e responde no mesmo instante. Se a sua Retaliação estiver pronta, o golpe também enfraquece os ataques dele por alguns turnos. Causa 120% do ATQ. Com Retaliação ativa, também aplica −10% ATQ por 2 turnos. |
| Última Muralha | Você bate a arma no escudo e o som chama todos para trás de você. Uma barreira se ergue sobre o grupo inteiro e segura a próxima onda de golpes. Cria em todos os aliados uma Barreira de 65% do ATQ por 2 turnos. |
| Aríete | Você avança de ombro, como um tronco contra um portão. O impacto chega com uma precisão difícil de desviar. Causa 135% do ATQ, com +10% de Precisão. |
| Golpe de Ruptura | Você gira a arma num arco largo e a desce sobre o inimigo sem pressa. O golpe é feito para quebrar, não para cortar. Causa 125% do ATQ. |
| Abalo | Você golpeia o chão com toda a força e o tremor corre por baixo dos inimigos. Todos são atingidos e ficam com a defesa abalada por alguns turnos. Causa 90% do ATQ em todos os inimigos e aplica −8% DEF por 2 turnos. |
| Ruptor | Você junta tudo o que resta num só golpe, o mais pesado que sabe dar. Quanto mais ferido você está, mais força ele carrega. Causa 170% do ATQ. Com o seu HP abaixo de 50%, o golpe ganha +10% de potência. |

**Errante**

| Arte | Descrição |
|---|---|
| Corte Veloz | Você avança num passo curto e a lâmina sai antes que o corpo termine o movimento. Um corte rápido e limpo, na abertura que o inimigo nem percebeu. Causa 115% do ATQ. |
| Ferida Profunda | Você corta fundo e puxa a lâmina devagar, abrindo a carne. O inimigo começa a sangrar e perde vida a cada turno. Causa 90% do ATQ e aplica Sangramento. |
| Passo Velado | Você some num movimento de lado, rápido demais para o olho acompanhar. No turno seguinte os golpes quase não encontram você, e o seu próximo ataque tem mais chance de crítico. Você fica quase impossível de acertar por 1 turno, e o seu próximo Dano Direto, em até 2 turnos, ganha +10% de Crítico. |
| Golpe Oportuno | Você espera o inimigo vacilar e golpeia exatamente ali. Contra um alvo já enfraquecido, o golpe tem muito mais chance de crítico. Causa 125% do ATQ. Contra alvo com Debuff, ganha +15% de Crítico. |
| Corte Duplo | Você corta uma vez para abrir e outra para ferir, antes que o inimigo feche a guarda. São dois golpes seguidos no mesmo alvo. Acerta 2 vezes, causando 60% do ATQ em cada golpe. |
| Brecha Mortal | Você procura a ferida que já está aberta e enfia a lâmina nela. Se o inimigo estiver sangrando, envenenado ou enfraquecido, o golpe acerta com mais precisão. Causa 130% do ATQ. Contra alvo com DoT ou Debuff, ganha +10% de Precisão. |
| Corte de Execução | Você golpeia como quem cumpre uma sentença, sem pressa e sem dúvida. O corte deixa a Marca da Morte, e a sua próxima Arte de Carrasco contra esse inimigo bate mais forte. Causa 135% do ATQ e deixa a Marca da Morte: a sua próxima Arte direta de Carrasco, em até 2 turnos, causa +12%. |
| Hemorragia | Você abre um corte que não fecha e deixa o sangue fazer o resto. O inimigo começa a sangrar e recebe a Marca da Morte. Causa 95% do ATQ, aplica Sangramento e deixa a Marca da Morte: a sua próxima Arte direta de Carrasco, em até 2 turnos, causa +12%. |
| Marca da Morte | Você risca o inimigo com a ponta da lâmina, quase com cuidado. O golpe é leve, mas a marca fica, e a sua próxima Arte de Carrasco contra ele bate mais forte. Causa 80% do ATQ e deixa a Marca da Morte: a sua próxima Arte direta de Carrasco, em até 2 turnos, causa +12%. |
| Ceifa | Você golpeia num arco baixo, como quem colhe o que já estava maduro. Contra um inimigo muito ferido, o corte tem mais chance de crítico, e ainda deixa a Marca da Morte. Causa 165% do ATQ. Contra alvo com HP em 40% ou menos, ganha +10% de Crítico. Também deixa a Marca da Morte (+12% na próxima Arte direta de Carrasco, em até 2 turnos). |
| Veneno Velado | Você roça o inimigo com uma lâmina untada que ele mal sente. O veneno entra e corrói a vida dele turno após turno. Causa 85% do ATQ e aplica Veneno. |
| Fio Cortado | Você corta tendões e correias com um golpe preciso. O braço do inimigo perde firmeza, e os ataques dele ficam mais fracos por alguns turnos. Causa 95% do ATQ e aplica −12% ATQ por 2 turnos. |
| Trava de Passos | Você mira as pernas e golpeia onde o passo se apoia. O inimigo fica mais lento por alguns turnos. Causa 80% do ATQ e aplica −18% AGI por 2 turnos. |
| Colapso Preparado | Você espera o trabalho sujo fazer efeito e só então dá o golpe final. Cada mal diferente que o inimigo carrega deixa o golpe mais forte. Causa 120% do ATQ, com +10% de potência para cada tipo diferente de DoT ou Debuff no alvo, até +30%. |

**Vigia**

| Arte | Descrição |
|---|---|
| Disparo Preciso | Você puxa a corda até o rosto, prende a respiração e solta. A flecha vai reta, sem pressa, direto ao alvo. Causa 115% do ATQ. |
| Marca da Presa | Você acerta um ponto que a armadura não cobre bem e deixa a presa marcada. A defesa dela cai por alguns turnos. Causa 85% do ATQ e aplica −8% DEF por 2 turnos. |
| Saraivada | Você solta três flechas tão rápido que parecem uma só. Todas buscam o mesmo alvo. Acerta 3 vezes, causando 40% do ATQ em cada disparo. |
| Olho da Vigília | Você para, respira e enxerga o campo inteiro com calma. Por alguns turnos, seus disparos ficam mais precisos e com mais chance de crítico. Concede a você +12% de Precisão e +8% de Crítico por 2 turnos. |
| Tiro Calculado | Você mede a distância, o vento e o passo do inimigo antes de soltar. Se o alvo já estiver bem marcado pela sua Mira, o tiro tem mais chance de crítico. Causa 125% do ATQ. Com 2 ou mais Miras no alvo, ganha +10% de Crítico. |
| Voleio | Você aponta para o alto e solta uma chuva de flechas sobre o grupo inimigo. Ninguém escapa inteiro. Causa 75% do ATQ em todos os inimigos. |
| Tiro Perfurante | Você solta uma flecha de ponta pesada, feita para atravessar couro e placa. Ela acerta com uma precisão difícil de evitar. Causa 130% do ATQ, com +10% de Precisão. |
| Fixar Alvo | Você escolhe um inimigo e não tira mais os olhos dele. O disparo acerta firme e o deixa preso na sua Mira. Causa 100% do ATQ. |
| Rajada Controlada | Você dispara três vezes no mesmo ritmo, sem perder a linha. Cada flecha cai perto da anterior. Acerta 3 vezes, causando 45% do ATQ em cada disparo. |
| Disparo Terminal | Você espera o alvo estar todo marcado e dá o tiro que encerra a caçada. Com a Mira cheia, o disparo tem mais chance de crítico e consome as marcas. Causa 175% do ATQ. Com 4 ou mais Miras no alvo, ganha +15% de Crítico e consome 4 Miras depois do disparo. |
| Flecha Serrilhada | Você solta uma flecha de lâmina dentada que rasga ao entrar e ao sair. O inimigo começa a sangrar. Causa 90% do ATQ e aplica Sangramento. |
| Laço de Caça | Você acerta as pernas da presa com um disparo baixo e certeiro. Ela fica bem mais lenta por alguns turnos. Causa 80% do ATQ e aplica −20% AGI por 2 turnos. |
| Chuva de Rastros | Você dispara sobre o caminho que os inimigos vão pisar. As flechas caem sobre todos eles. Causa 70% do ATQ em todos os inimigos. |
| Predação Persistente | Você segue a presa ferida até ela não ter para onde ir. Cada mal diferente que ela carrega deixa o disparo mais forte. Causa 135% do ATQ, com +8% de potência para cada tipo diferente de DoT ou Debuff no alvo, até +16%. |

**Tecelão**

| Arte | Descrição |
|---|---|
| Fio Cortante | Você puxa um fio invisível da trama e o estica como uma lâmina contra o inimigo. O corte prepara a Trama, ou a consome se ela já estiver pronta. Causa 120% do ATQ e prepara a Trama Encadeada, ou a consome se ela já estiver pronta. |
| Chama Tecida | Você trança faíscas num fio de fogo e o prende ao inimigo. Ele começa a queimar, e a Trama é preparada ou consumida. Causa 85% do ATQ, aplica Queimadura e prepara ou consome a Trama Encadeada. |
| Ruptura da Trama | Você rasga a trama ao redor e o rasgo atinge todos os inimigos de uma vez. A Trama é preparada ou consumida. Causa 80% do ATQ em todos os inimigos e prepara ou consome a Trama Encadeada. |
| Véu Entrelaçado | Você costura fios no ar à sua frente até formarem um véu firme. A barreira protege você, e a Trama é preparada ou consumida. Cria em você uma Barreira de 90% do ATQ por 2 turnos e prepara ou consome a Trama Encadeada. |
| Geada Tecida | Você tece um fio de frio e o enrola nas pernas do inimigo. Ele fica mais lento por alguns turnos, e a Trama é preparada ou consumida. Causa 90% do ATQ, aplica −15% AGI por 2 turnos e prepara ou consome a Trama Encadeada. |
| Surto do Véu | Você puxa a trama inteira de uma vez e a solta contra um único inimigo. O golpe é forte, e a Trama é preparada ou consumida. Causa 145% do ATQ e prepara ou consome a Trama Encadeada. |
| Estilhaço do Véu | Você quebra um pedaço do Véu e o arremessa como vidro afiado. O estilhaço atinge um inimigo com força. Causa 140% do ATQ. |
| Incêndio Trançado | Você espalha fios de fogo pelo chão e os fecha sobre os inimigos. Todos são atingidos e começam a queimar. Causa 75% do ATQ em todos os inimigos e aplica Queimadura. |
| Convergência Arcana | Você reúne três correntes de energia e as solta em sequência contra o mesmo alvo. São três golpes seguidos. Acerta 3 vezes, causando 50% do ATQ em cada golpe. |
| Rasgo Conjurado | Você abre um rasgo no ar e deixa passar a força que vive do outro lado. Ela atinge todos os inimigos de uma vez. Causa 125% do ATQ em todos os inimigos. |
| Runa de Guarda | Você traça uma runa de proteção no ar e a prende a você ou a um aliado. Ela se torna uma barreira firme contra os próximos golpes. Cria em você ou em um aliado uma Barreira de 105% do ATQ por 2 turnos. |
| Runa de Ruptura | Você grava uma runa de quebra no inimigo com um golpe. A defesa dele cede por alguns turnos. Causa 90% do ATQ e aplica −10% DEF por 2 turnos. |
| Runa de Retorno | Você desenha uma runa que puxa de volta o que foi perdido. Ela cura você ou um aliado. Cura você ou um aliado em 70% do ATQ. |
| Círculo Rúnico | Você fecha um círculo de runas ao redor do grupo inteiro. Uma barreira cobre todos os aliados. Cria em todos os aliados uma Barreira de 60% do ATQ por 2 turnos. |

**Oráculo**

| Arte | Descrição |
|---|---|
| Sinal Funesto | Você aponta para o inimigo e diz em voz baixa o que vai acontecer com ele. O golpe acerta, e o medo deixa os ataques dele mais fracos por alguns turnos. Causa 105% do ATQ e aplica −8% ATQ por 2 turnos. |
| Vislumbre | Você vê o próximo movimento um instante antes de ele acontecer e avisa. Você ou um aliado fica mais ágil por alguns turnos. Concede a você ou a um aliado +10% AGI por 2 turnos. |
| Ruína Predita | Você já viu este golpe acontecer antes, em sonho. Agora só falta repeti-lo, e ele acerta em cheio. Causa 120% do ATQ. |
| Véu Premonitório | Você ergue um véu feito do que ainda não aconteceu. A barreira protege você e enfraquece os males que tentarem atravessá-la. Cria em você uma Barreira de 70% do ATQ por 2 turnos. Enquanto ela durar, os Debuffs que você receber ficam 10% mais fracos. |
| Augúrio Favorável | Você lê um bom sinal no ar e o entrega a quem precisa. Você ou um aliado ataca com mais força por alguns turnos. Concede a você ou a um aliado +10% ATQ por 2 turnos. |
| Selo da Queda | Você marca o inimigo com o selo de quem vai cair. O golpe acerta, e a defesa dele cede por alguns turnos. Causa 100% do ATQ e aplica −10% DEF por 2 turnos. |
| Mau Agouro | Você anuncia a desgraça do inimigo e ela começa a se cumprir. Os ataques dele enfraquecem, e a sua próxima Arte de Agoureiro fica mais forte. Causa 95% do ATQ e aplica −10% ATQ por 2 turnos. A sua próxima Arte de Agoureiro, em até 2 turnos, causa +20%. |
| Destino Lento | Você prende os passos do inimigo ao destino que já viu para ele. Ele fica bem mais lento, e a sua próxima Arte de Agoureiro fica mais forte. Causa 70% do ATQ e aplica −18% AGI por 2 turnos. A sua próxima Arte de Agoureiro, em até 2 turnos, causa +20%. |
| Condenação | Você pronuncia a sentença sem levantar a voz. O golpe é leve, mas prepara a sua próxima Arte de Agoureiro para bater mais forte. Causa 80% do ATQ. A sua próxima Arte de Agoureiro, em até 2 turnos, causa +20%. |
| Eclipse Previsto | Você apaga a luz que ainda restava ao inimigo. O golpe é pesado e, se consumir um Presságio Ofensivo, o inimigo passa a receber menos cura por alguns turnos. Causa 150% do ATQ. Se consumir o Presságio Ofensivo do alvo, aplica −15% de Cura recebida por 2 turnos. A sua próxima Arte de Agoureiro, em até 2 turnos, causa +20%. |
| Lobo | Você chama o lobo dos sonhos e ele salta sobre o inimigo. A mordida acerta em cheio. Causa 125% do ATQ. |
| Coruja | Você chama a coruja, que desce em silêncio e acerta as costas do inimigo. Ele fica mais lento por alguns turnos. Causa 85% do ATQ e aplica −15% AGI por 2 turnos. |
| Urso | Você chama o urso, que se ergue à sua frente como um muro de pelo e osso. Ele protege você com uma barreira. Cria em você uma Barreira de 100% do ATQ por 2 turnos. |
| Tríade Encarnada | Você chama de volta a última fera que respondeu ao seu chamado, agora inteira e mais forte. O lobo morde com fúria, a coruja fere e prende os passos, ou o urso protege com uma barreira maior. Repete a última fera chamada, mais forte: o Lobo causa 155% do ATQ; a Coruja causa 95% do ATQ e aplica −20% AGI por 2 turnos; o Urso cria uma Barreira de 120% do ATQ por 2 turnos. |

**Luminar**

| Arte | Descrição |
|---|---|
| Fulgor | Você ergue a mão e um clarão corta o ar até o inimigo. A luz fere como lâmina. Causa 110% do ATQ. |
| Renovação | Você toca a ferida e a luz a fecha devagar. Você ou um aliado recupera vida. Cura você ou um aliado em 85% do ATQ. |
| Égide Solar | Você ergue um escudo de luz quente sobre você ou um aliado. Ele segura os próximos golpes. Cria em você ou em um aliado uma Barreira de 90% do ATQ por 2 turnos. |
| Julgamento | Você aponta e a luz desce como sentença sobre o inimigo. O golpe é forte, e por alguns turnos ele recebe menos cura. Causa 130% do ATQ e aplica −15% de Cura recebida por 2 turnos. |
| Luz Restauradora | Você derrama luz sobre a ferida até ela fechar. Você ou um aliado recupera vida e ganha uma barreira leve. Cura você ou um aliado em 70% do ATQ e cria uma Barreira de 35% do ATQ por 2 turnos. |
| Explosão Solar | Você deixa a luz explodir de dentro para fora. Todos os inimigos são atingidos. Causa 85% do ATQ em todos os inimigos. |
| Cura Solar | Você chama o sol para dentro da ferida. Você ou um aliado recupera bastante vida. Cura você ou um aliado em 100% do ATQ. |
| Égide Compartilhada | Você divide a sua égide em dois escudos de luz. As duas barreiras seguram os golpes que viriam a seguir. Cria duas Barreiras por 2 turnos: uma de 90% do ATQ no aliado escolhido e outra de 45% do ATQ em você. |
| Purgação Luminosa | Você queima com luz o que corrompe o corpo. Você ou um aliado recupera vida. Cura você ou um aliado em 65% do ATQ. |
| Aurora Guardiã | Você chama uma aurora sobre o grupo inteiro. Todos os aliados recuperam vida. Cura todos os aliados em 55% do ATQ. |
| Lança de Luz | Você condensa a luz numa lança e a arremessa. Ela atravessa o inimigo com força. Causa 135% do ATQ. |
| Selo da Penitência | Você marca o inimigo com o selo da penitência. O golpe acerta, e por alguns turnos ele recebe bem menos cura. Causa 100% do ATQ e aplica −20% de Cura recebida por 2 turnos. |
| Purga Ardente | Você deixa a luz arder sobre o inimigo até não restar sombra. O golpe é pesado e sem piedade. Causa 120% do ATQ. |
| Veredito | Você pronuncia o veredito e desce a luz inteira de uma vez. Contra um inimigo já enfraquecido, o golpe tem mais chance de crítico. Causa 170% do ATQ. Contra alvo com Debuff, ganha +10% de Crítico. |

## 6. Talentos

Concordo com emoji próprio para cada Talento: ajuda a reconhecer o Talento de cara, na lista,
no detalhe, nos botões e na Doutrina. O estado vai na linha de baixo do texto, sempre
`emoji \`texto\``; os botões mostram só o emoji do Talento e o nome.

### 6.1 Lista

```
[asset: personagem]

🌳 **Talentos**

*Cada luta deixa alguma coisa no corpo: um reflexo mais rápido, uma pele mais dura, um hábito que salva a vida. Talentos são essas marcas, e uma vez escolhidos passam a ser parte de quem você é.*

🌿 **Pontos de Talento** · `1`
📄 **Página** · `1/3`

🔥 **Aço Desperto**
✅ `Adquirido`

🪨 **Carne de Pedra**
✨ `Disponível`

🥁 **Ritmo de Guarda**
✨ `Disponível`

📍 **Ponta Revidada**
🔒 `Requer Nv. 15`

🧱 **Placas Internas**
🔒 `Requer Nv. 15`

🛡️ **Guarda Preparada**
🔒 `Requer Nv. 15`
```

```
[🔥 Aço Desperto]
[🪨 Carne de Pedra]
[🥁 Ritmo de Guarda]
[📍 Ponta Revidada]
[🧱 Placas Internas]
[🛡️ Guarda Preparada]
[🌿 Redistribuição de Talentos]
[▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 6.2 Detalhe

```
[asset: personagem]

🔥 **Aço Desperto**

*A experiência de combate desperta uma força que já estava presente no corpo. O Sentinela transforma firmeza e presença em golpes mais seguros e pesados. Concede +1% ATQ.*

⚔️ **Efeito** · `+1% ATQ`
🎋 **Categoria** · `Pressão`

🔓 **Requisito** · `Nv. 5`
✨ **Status** · `Disponível`
```

### 6.3 Redistribuição

```
[✅ Confirmar] [❌ Cancelar]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 6.4 Emojis dos 108 Talentos

| Classe | Talentos (na ordem do jogo) |
|---|---|
| Sentinela | 🔥 Aço Desperto · 🪨 Carne de Pedra · 🥁 Ritmo de Guarda · 📍 Ponta Revidada · 🧱 Placas Internas · 🛡️ Guarda Preparada · 💢 Pressão de Fissuras · ⛰️ Firme sob Impacto · 🔁 Retaliação Persistente · 👁️ Olho de Combate · 🧊 Barreira Densa · ⚖️ Contrapeso · 📌 Ponta Penetrante · 🗿 Postura de Ferro · 🕯️ Vigília · ⚰️ Punição Final · 🌋 Persistência · 🔰 Guarda Íntegra |
| Errante | 🔪 Fio Afiado · 👣 Passo Prudente · ⚡ Instinto Rápido · 🎯 Brecha Exposta · 🌀 Reflexo · 🧊 Sangue Frio · 💥 Precisão Cruel · 🦺 Couro Leve · 🌑 Passos da Sombra · 🦊 Oportunismo Ampliado · 🩹 Sobrevivência · 🔀 Desvio Ofensivo · 🪡 Fio Perfurante · 🦎 Pele Endurecida · 🐆 Ritmo Predatório · ⏳ Fim Próximo · 💨 Primeiro Desvio · 🏃 Instinto de Fuga |
| Vigia | ✊ Mão Firme · 🥾 Sobrevivente das Trilhas · 🦌 Passo do Caçador · 🦅 Olho Afiado · 🗼 Postura Vigilante · 🎯 Mira Estável · 📐 Perfuração Calculada · 🔭 Antecipação · 🏹 Aquisição Rápida · 🔴 Alvo Exposto · 🔙 Recuo Instintivo · 👁️ Visão Persistente · 💔 Ponto Fraco · 🌾 Couro de Campo · 🐾 Leitura de Movimento · 💀 Disparo Implacável · 🌄 Último Horizonte · 📜 Caçada Metódica |
| Tecelão | 🧵 Fio Potente · 💗 Trama Vital · 🕸️ Passo Entre Fios · ✂️ Fenda Precisa · 🌫️ Véu Denso · ♾️ Trama Duradoura · 🪡 Fio Perfurante · 🧶 Proteção Tecida · 🌊 Alternância Fluida · 🔥 Trama Agressiva · 🛡️ Reforço do Véu · 🔁 Fio Persistente · 💥 Ruptura Profunda · 🧱 Tecelagem Defensiva · 🔔 Eco de Alternância · ⚡ Sobrecarga Controlada · 🌪️ Véu de Emergência · 🎯 Trama Precisa |
| Oráculo | 👁️ Visão Cruel · 💓 Pressentimento Vital · 👣 Passos do Destino · 🗡️ Presságio Cortante · 🌫️ Véu Cauteloso · 🕯️ Sinal Persistente · 🎲 Destino Exposto · 🔮 Antevisão Defensiva · 📖 Leitura dos Sinais · 🩸 Profecia Dolorosa · ⏳ Destino Adiado · 🔁 Presságio Flexível · 🕳️ Fraqueza Prevista · 🧠 Mente Velada · 🌀 Sequência Profética · ☠️ Fim Anunciado · 🌒 Última Visão · ✴️ Sinais Convergentes |
| Luminar | ☀️ Luz Incisiva · 💛 Vitalidade Solar · ⚡ Clarão Ágil · ⚖️ Julgamento Preciso · 🙏 Corpo Consagrado · 🔆 Contraluz Persistente · 🌟 Luz Perfurante · 🛡️ Égide Densa · 🌗 Alternância Radiante · 🔥 Veredito Ardente · 🩹 Cura Prudente · 🔁 Ciclo Luminoso · ⛓️ Punição da Fraqueza · 🕯️ Luz Protetora · 💧 Fluxo Restaurador · 🌞 Sentença Solar · 🌅 Último Alvorecer · 💠 Contraluz Perfeita |

### 6.5 Descrições dos 108 Talentos

Igual às Artes: a narração de hoje e, no fim, o que o Talento faz.

**Sentinela**

| Talento | Descrição |
|---|---|
| Aço Desperto | A experiência de combate desperta uma força que já estava presente no corpo. O Sentinela transforma firmeza e presença em golpes mais seguros e pesados. Concede +1% ATQ. |
| Carne de Pedra | O Sentinela aprende a suportar o impacto sem ceder. Cada confronto endurece o corpo e torna mais difícil derrubá-lo. Concede +1% HP. |
| Ritmo de Guarda | Depois de receber um impacto e responder a ele, o Sentinela encontra um ritmo próprio. A guarda passa a conduzir o próximo movimento. Ao usar a Retaliação, você ganha +5% AGI até o fim do próximo turno. |
| Ponta Revidada | Quando o adversário abre uma brecha ao atacar, o Sentinela responde no instante em que a defesa se transforma em oportunidade. Ações feitas com Retaliação ganham +4% de Precisão. |
| Placas Internas | A proteção deixa de depender apenas da armadura visível. Postura, encaixe e experiência fazem o corpo absorver melhor aquilo que não pode evitar. Concede +2% DEF. |
| Guarda Preparada | Uma defesa bem executada prepara o corpo para o impacto seguinte. O Sentinela transforma o tempo ganho ao se proteger em uma reserva de segurança. Quando Defender reduz um Dano Direto, a sua próxima Barreira, em até 2 turnos, fica 6% mais forte. |
| Pressão de Fissuras | O Sentinela reconhece quando uma defesa já começou a ceder. Nessas fissuras, cada golpe encontra menos resistência. Causa +3% de Dano Direto contra alvos com DEF reduzida. |
| Firme sob Impacto | Grandes impactos não fazem o Sentinela recuar. Quando um golpe realmente pesa, o corpo se fecha ainda mais para suportar o que vier depois. Quando uma ação inimiga tira 8% ou mais do seu HP, você ganha +5% DEF por 1 turno. |
| Retaliação Persistente | Uma oportunidade de resposta não desaparece imediatamente. O Sentinela conserva a tensão da guarda até que o momento certo apareça. A Retaliação dura 1 turno a mais, sem carga extra. |
| Olho de Combate | Depois de tantos confrontos, certos movimentos se tornam previsíveis. O Sentinela reconhece o instante em que um golpe pode encontrar um ponto decisivo. Concede +2% de Crítico. |
| Barreira Densa | Quando uma proteção se forma ao redor do Sentinela, ela encontra uma base mais estável. O corpo sustenta a defesa em vez de simplesmente depender dela. As Barreiras que você recebe ficam 5% mais fortes. |
| Contrapeso | Toda resposta deixa uma consequência. Ao devolver um golpe, o Sentinela reorganiza sua postura e permanece preparado para o próximo impacto. Depois de uma Retaliação, você ganha +4% DEF por 1 turno. |
| Ponta Penetrante | A força deixa de ser suficiente. O Sentinela direciona cada ataque para o ponto em que a defesa oferece menor resistência. Concede +2% de Precisão. |
| Postura de Ferro | Defender-se torna-se um ato consciente, não uma reação desesperada. A postura permanece firme mesmo quando o combate tenta quebrá-la. Defender fica 2% mais eficaz. |
| Vigília | Quando o perigo realmente se aproxima, os sentidos do Sentinela se aguçam. O momento em que muitos recuariam se torna uma oportunidade de resposta. Na primeira vez que o seu HP cai para 50% ou menos, você recebe 1 Retaliação. |
| Punição Final | O Sentinela reconhece quando uma luta está chegando ao fim. Quando o adversário perde terreno, cada golpe passa a carregar o peso de uma decisão. Causa +4% de Dano Direto contra alvos com HP em 40% ou menos. |
| Persistência | Mesmo ferido, o Sentinela permanece de pé. A proximidade da derrota desperta uma resistência que não existia no início do combate. Com o seu HP em 35% ou menos, você ganha +7% DEF. |
| Guarda Íntegra | Uma guarda perfeita não protege apenas contra o golpe. Ela preserva o corpo contra aquilo que tenta permanecer depois dele. Depois de Defender, o próximo Debuff numérico removível que você receber antes do seu turno fica 10% mais fraco. |

**Errante**

| Talento | Descrição |
|---|---|
| Fio Afiado | Um golpe mais limpo, mais direto e preciso. O Errante transforma pequenos espaços de abertura em ataques que encontram o alvo com maior eficiência. Concede +1% ATQ. |
| Passo Prudente | O Errante aprende a preservar o corpo e avançar sem se expor além do necessário. Concede +1% HP. |
| Instinto Rápido | Movimentos rápidos e respostas imediatas permitem ao Errante agir antes que a situação se feche. Concede +3% AGI. |
| Brecha Exposta | Quando uma abertura surge, o Errante sabe exatamente onde pressionar para transformá-la em vantagem. Ações feitas com Oportunismo ganham +4% de Precisão. |
| Reflexo | O corpo reage antes do pensamento, desviando de golpes que pareciam inevitáveis. Concede +1% de Esquiva. |
| Sangue Frio | Depois de escapar de um golpe, o Errante mantém a calma e encontra uma oportunidade para contra-atacar. Depois de uma Esquiva, o seu próximo Dano Direto, em até 2 turnos, ganha +5% de Crítico. |
| Precisão Cruel | Ataques contra pontos vulneráveis tornam-se ainda mais perigosos quando executados sem hesitação. Concede +2% de Crítico. |
| Couro Leve | Equipamento e postura são ajustados para resistir ao impacto sem comprometer a mobilidade. Concede +2% DEF. |
| Passos da Sombra | Ao enfraquecer o inimigo, o Errante aproveita a confusão para desaparecer da linha de resposta. Ao aplicar um efeito negativo, você ganha +5% AGI até o próximo turno. |
| Oportunismo Ampliado | Uma abertura pequena pode se transformar em uma vantagem decisiva para quem sabe esperar o momento certo. O bônus do Oportunismo sobe de 8% para 10%. |
| Sobrevivência | Quando a luta se torna perigosa, cada movimento passa a ser guiado pela necessidade de permanecer de pé. Com o seu HP em 40% ou menos, você ganha +5% DEF. |
| Desvio Ofensivo | Um desvio bem executado não encerra o movimento: ele cria a abertura para o próximo golpe. Depois de uma Esquiva, o seu próximo Dano Direto ganha +4% de Precisão. |
| Fio Perfurante | O Errante concentra força e precisão em pontos onde a defesa oferece menor resistência. Concede +2% de Precisão. |
| Pele Endurecida | A experiência torna o corpo mais preparado para suportar os efeitos persistentes deixados pelo combate. Você recebe 8% menos dano de DoT. |
| Ritmo Predatório | Depois de encontrar uma oportunidade, o Errante acelera o ritmo e não permite que o alvo recupere o controle. Depois de usar o Oportunismo, você ganha +5% AGI no próximo turno. |
| Fim Próximo | Quando o inimigo já está enfraquecido, o Errante sabe exatamente quando transformar vantagem em desfecho. Causa +4% de Dano Direto contra alvos com HP em 35% ou menos. |
| Primeiro Desvio | O primeiro golpe de uma batalha raramente encontra o Errante desprevenido. O primeiro Dano Direto que você recebe no combate fica 8% menor. |
| Instinto de Fuga | Quando a situação chega ao limite, o instinto assume o controle e transforma perigo em distância. Na primeira vez que o seu HP cai para 30% ou menos, você ganha +10% de Esquiva até o próximo turno. |

**Vigia**

| Talento | Descrição |
|---|---|
| Mão Firme | O Vigia mantém a mão estável mesmo quando o campo de batalha se move ao redor. A precisão começa antes mesmo do disparo. Concede +1% ATQ. |
| Sobrevivente das Trilhas | Longas jornadas ensinam o Vigia a suportar frio, cansaço e terreno hostil sem perder a capacidade de continuar avançando. Concede +1% HP. |
| Passo do Caçador | O Vigia se move como quem conhece o terreno antes de pisar nele, economizando movimentos e mantendo distância quando necessário. Concede +3% AGI. |
| Olho Afiado | Um instante de observação basta para encontrar uma falha que outros não percebem. Concede +2% de Crítico. |
| Postura Vigilante | Mesmo enquanto observa, o Vigia permanece pronto para o impacto. A atenção nunca significa descuido. Concede +2% DEF. |
| Mira Estável | Uma vez encontrado o alvo, o Vigia mantém a leitura por mais tempo, esperando o momento em que o disparo será decisivo. A Mira dura 1 turno a mais. |
| Perfuração Calculada | O Vigia não dispara contra a armadura; dispara contra o ponto onde ela deixa de proteger. Concede +2% de Precisão. |
| Antecipação | A observação começa antes do confronto. O primeiro movimento hostil raramente surpreende quem já estava esperando por ele. O primeiro Dano Direto que você recebe fica 7% menor. |
| Aquisição Rápida | O primeiro contato com um alvo fornece ao Vigia uma quantidade incomum de informação. Um único disparo pode revelar mais do que parece. O primeiro Dano Direto contra um alvo sem Mira gera 1 Mira extra, uma vez por alvo em cada combate. |
| Alvo Exposto | Quanto mais o Vigia compreende um alvo, menos espaço resta para esconder seus pontos vulneráveis. Com 2 ou mais Miras no alvo, você causa +3% de Dano Direto. |
| Recuo Instintivo | Quando o perigo alcança o Vigia, o corpo recua antes que a mente precise ordenar. A distância conquistada permite reorganizar a defesa. Na primeira vez que o seu HP cai para 40% ou menos, você ganha +8% DEF por 1 turno. |
| Visão Persistente | Uma observação não desaparece simplesmente porque o olhar mudou. O Vigia conserva parte da leitura enquanto procura uma nova ameaça. Ao trocar de alvo, 1 Mira fica no alvo anterior por mais 1 turno. |
| Ponto Fraco | Depois de observar o suficiente, o Vigia deixa de procurar uma abertura e passa a saber onde ela está. Com 3 ou mais Miras no alvo, você ganha +2% de Crítico. |
| Couro de Campo | A vida nas trilhas ensinou o Vigia a reconhecer e suportar os efeitos persistentes que o terreno e os inimigos deixam no corpo. Você recebe 8% menos dano de DoT. |
| Leitura de Movimento | Ao reduzir a mobilidade de um inimigo, o Vigia entende melhor o ritmo do confronto e usa essa leitura para se mover antes dele. Ao reduzir a AGI de um inimigo, você ganha +5% AGI por 1 turno. |
| Disparo Implacável | Quando o alvo já está enfraquecido, o Vigia não desperdiça o momento. O disparo final nasce de toda a observação acumulada. Causa +4% de Dano Direto contra alvos com HP em 35% ou menos. |
| Último Horizonte | Mesmo cercado e ferido, o Vigia procura o espaço necessário para continuar de pé e manter a visão do campo. Com o seu HP em 35% ou menos, você ganha +6% DEF. |
| Caçada Metódica | Quando todas as pistas apontam para o mesmo ponto, o Vigia transforma observação em uma execução precisa. Ao acertar um alvo com a Mira no máximo, o seu próximo Dano Direto, em até 2 turnos, ganha +3% de Precisão. |

**Tecelão**

| Talento | Descrição |
|---|---|
| Fio Potente | O Tecelão tensiona a Trama até que sua força se manifeste no momento certo, fazendo cada ação carregar mais intenção. Concede +1% ATQ. |
| Trama Vital | O corpo encontra estabilidade ao permanecer ligado àquilo que o cerca. O Tecelão aprende a não deixar que a tensão o desfaça. Concede +1% HP. |
| Passo Entre Fios | Mover-se entre forças invisíveis exige precisão. O Tecelão atravessa os espaços da batalha sem romper a própria concentração. Concede +3% AGI. |
| Fenda Precisa | A Trama revela pequenas irregularidades no instante certo. O Tecelão transforma essas falhas em pontos de ruptura. Concede +2% de Crítico. |
| Véu Denso | Camadas de proteção se sobrepõem até formar uma defesa difícil de atravessar. Concede +2% DEF. |
| Trama Duradoura | Nem toda tensão precisa ser resolvida imediatamente. O Tecelão conserva uma trama preparada sem perder seu controle. A Trama Encadeada fica pronta por 3 turnos, em vez de 2. |
| Fio Perfurante | Um fio bem colocado pode atravessar uma estrutura inteira. O Tecelão direciona sua força para o ponto exato de menor resistência. Concede +2% de Precisão. |
| Proteção Tecida | Uma Barreira bem construída não é apenas uma camada. Ela se ajusta ao corpo e absorve melhor aquilo que tenta atravessá-la. As Barreiras que você recebe ficam 5% mais fortes. |
| Alternância Fluida | Trocar tensão por movimento se torna natural. O Tecelão deixa uma ação alimentar imediatamente a próxima. Ao consumir a Trama, você ganha +5% AGI por 1 turno. |
| Trama Agressiva | Quando a Trama é convertida em força ofensiva, o Tecelão extrai dela uma intensidade maior sem perder o controle. Quando um golpe de dano consome a Trama, ele ganha +2% de potência. |
| Reforço do Véu | A presença de uma proteção permite ao Tecelão trabalhar com mais segurança, reforçando a estrutura enquanto ela permanece intacta. Enquanto você tiver uma Barreira, ganha +5% DEF. |
| Fio Persistente | Uma tensão que parecia perdida pode ser recuperada. O Tecelão agarra o último instante antes que o fio desapareça. A primeira Trama que expirar sem uso se renova por mais 1 turno. |
| Ruptura Profunda | Quando uma ferida continua aberta, a Trama encontra mais caminhos para aprofundá-la. Causa +3% de Dano Direto contra alvos com DoT. |
| Tecelagem Defensiva | A primeira grande proteção estabelece o padrão para o restante do confronto. O Tecelão prepara a estrutura antes que a pressão aumente. A primeira Barreira que você cria no combate fica 10% mais forte. |
| Eco de Alternância | A mudança entre técnicas deixa um eco na Trama. O Tecelão aproveita essa transição para tornar a próxima ofensiva mais precisa. Ao consumir a Trama com uma Arte diferente da que a preparou, a sua próxima Arte ofensiva, em até 2 turnos, ganha +3% de Precisão. |
| Sobrecarga Controlada | Quando o inimigo já está próximo do limite, o Tecelão concentra a tensão restante em uma descarga cuidadosamente controlada. Quando um golpe de dano consome a Trama contra alvo com HP em 40% ou menos, ele ganha +4% de potência. |
| Véu de Emergência | Quando toda margem desaparece, a Trama responde antes que o corpo seja vencido. Na primeira vez que o seu HP cai para 30% ou menos, você recebe uma Barreira de 6% do HP por 1 turno. |
| Trama Precisa | O Tecelão reconhece o destino de cada fio e ajusta sua tensão conforme aquilo que precisa ser realizado. Ao consumir a Trama, Artes ofensivas ganham +2% de Crítico, e Curas e Barreiras ganham +2% de potência. |

**Oráculo**

| Talento | Descrição |
|---|---|
| Visão Cruel | O Oráculo aprende a enxergar não apenas aquilo que está diante dos olhos, mas o instante em que uma possibilidade se torna inevitável. Concede +1% ATQ. |
| Pressentimento Vital | Há momentos em que o corpo recua antes do perigo chegar. O Oráculo aprende a confiar nesse aviso silencioso. Concede +1% HP. |
| Passos do Destino | O Oráculo parece se mover um instante antes da decisão acontecer, como se já tivesse percebido o caminho que o combate tomaria. Concede +3% AGI. |
| Presságio Cortante | Um sinal corretamente interpretado pode transformar uma previsão em um golpe inevitável. Artes ofensivas que consomem um Presságio ganham +2% de Precisão. |
| Véu Cauteloso | O Oráculo envolve o próprio corpo com uma cautela que nasce daquilo que ainda não aconteceu. Concede +2% DEF. |
| Sinal Persistente | Nem todo presságio desaparece quando o momento passa. Alguns sinais permanecem tempo suficiente para revelar seu verdadeiro significado. O Presságio dura 1 turno a mais. |
| Destino Exposto | Quando o caminho provável de um inimigo se torna claro, o Oráculo sabe exatamente onde intervir. Concede +2% de Crítico. |
| Antevisão Defensiva | Uma proteção ganha força quando o Oráculo já conhece o perigo que está por vir. Enquanto você tiver uma Barreira, ganha +5% DEF. |
| Leitura dos Sinais | Cada sinal deixado no inimigo fornece ao Oráculo uma nova leitura do campo de batalha. Ao aplicar um Presságio em um inimigo, você ganha +5% AGI por 1 turno. |
| Profecia Dolorosa | Alguns futuros são difíceis de evitar. Quando o Oráculo decide revelá-los através de um ataque, a previsão ganha peso sobre o alvo. Artes ofensivas que consomem um Presságio ganham +2% de potência. |
| Destino Adiado | Nem todo acontecimento precisa acontecer quando parece inevitável. O Oráculo encontra um instante para adiar aquilo que deveria atingi-lo. O primeiro Dano Direto que você recebe fica 7% menor. |
| Presságio Flexível | Um sinal perdido pode voltar a aparecer. O Oráculo aprende que uma previsão ignorada nem sempre deixa de ter importância. O primeiro Presságio que expirar sem uso se renova por mais 1 turno. |
| Fraqueza Prevista | Quando um inimigo já carrega sinais de sua própria ruína, o Oráculo reconhece a fraqueza antes que ela se manifeste completamente. Causa +3% de Dano Direto contra alvos com Debuff. |
| Mente Velada | Nem toda influência consegue alcançar uma mente que aprendeu a desconfiar até das próprias certezas. Os Debuffs numéricos removíveis que você recebe ficam 6% mais fracos. |
| Sequência Profética | Uma previsão conduz naturalmente à próxima. O Oráculo se move entre esses sinais como quem segue uma sequência já conhecida. Ao consumir um Presságio, você ganha +3% AGI por 1 turno. |
| Fim Anunciado | Quando o fim já pode ser percebido, o Oráculo não precisa esperar que ele aconteça. Basta reconhecer o momento. Causa +4% de Dano Direto contra alvos com HP em 35% ou menos. |
| Última Visão | No limite, uma última possibilidade se revela. O Oráculo a transforma em proteção antes que o destino se feche. Na primeira vez que o seu HP cai para 30% ou menos, você recebe uma Barreira de 6% do HP por 1 turno. |
| Sinais Convergentes | Quando vários sinais apontam para o mesmo resultado, o Oráculo deixa de interpretar possibilidades isoladas e age sobre a convergência. Ao consumir um Presságio Defensivo, a Arte ganha +3% de potência; ao consumir um Presságio Ofensivo, ganha +2% de Crítico. |

**Luminar**

| Talento | Descrição |
|---|---|
| Luz Incisiva | A luz do Luminar não serve apenas para iluminar. Ela revela o ponto em que um golpe pode atravessar a escuridão. Concede +1% ATQ. |
| Vitalidade Solar | O Luminar preserva a própria força como uma brasa que precisa continuar acesa mesmo em meio à adversidade. Concede +1% HP. |
| Clarão Ágil | Um movimento rápido pode mudar a posição de toda uma luta. O Luminar responde antes que a oportunidade desapareça. Concede +3% AGI. |
| Julgamento Preciso | Quando o julgamento já foi pronunciado, o Luminar transforma a sentença em um golpe que encontra seu destino. Artes ofensivas fortalecidas pelo Julgamento ganham +2% de Crítico. |
| Corpo Consagrado | A disciplina do Luminar transforma o próprio corpo em um ponto de estabilidade diante do caos. Concede +2% DEF. |
| Contraluz Persistente | Uma manifestação de luz não precisa desaparecer imediatamente. O Luminar a mantém presente enquanto ainda houver propósito. Fulgor e Julgamento duram 1 turno a mais. |
| Luz Perfurante | A luz encontra frestas onde os olhos comuns só veem uma superfície fechada. Concede +2% de Precisão. |
| Égide Densa | Uma proteção sustentada pelo Luminar ganha consistência e permanece firme mesmo sob pressão. As Barreiras que você aplica ficam 4% mais fortes. |
| Alternância Radiante | A passagem entre ataque e proteção torna-se fluida. Cada manifestação de luz deixa o corpo preparado para a próxima. Ao consumir Fulgor ou Julgamento, você ganha +4% AGI por 1 turno. |
| Veredito Ardente | Quando a decisão já foi tomada, o Luminar concentra sua força no instante em que o julgamento deixa de ser palavra e se torna consequência. O Dano Direto fortalecido pelo Julgamento ganha +2% de potência. |
| Cura Prudente | O Luminar reconhece quando uma vida precisa de cuidado imediato, direcionando sua força para quem está mais próximo do limite. Curas em alvos com HP em 40% ou menos ficam 5% mais fortes. |
| Ciclo Luminoso | A luz pode desaparecer sem realmente se perder. O Luminar recupera uma manifestação antes que seu ciclo termine. O primeiro Fulgor ou Julgamento que expirar sem uso se renova por mais 1 turno. |
| Punição da Fraqueza | Quando a recuperação de um inimigo já foi comprometida, o Luminar reconhece a oportunidade de encerrar aquilo que permanece de pé. Causa +3% de Dano Direto contra alvos com Cura reduzida. |
| Luz Protetora | A presença de uma proteção reforça a postura do Luminar, permitindo que permaneça firme enquanto a luz ainda o envolve. Enquanto você tiver uma Barreira, ganha +5% DEF. |
| Fluxo Restaurador | Uma cura bem direcionada não termina quando a ferida fecha. Ela deixa no corpo restaurado a força necessária para resistir ao próximo impacto. Quando uma Cura consome o Fulgor, o alvo ganha +4% DEF por 1 turno. |
| Sentença Solar | Quando o combate chega ao último instante, o Luminar concentra toda a certeza de sua luz em uma sentença final. Causa +4% de Dano Direto contra alvos com HP em 35% ou menos. |
| Último Alvorecer | Quando a escuridão parece próxima demais, resta uma última reserva. O Luminar encontra força para permanecer de pé sem transformar o momento em espetáculo. Na primeira vez que o seu HP cai para 30% ou menos, você recupera 5% do HP. Essa cura não tem Crítico, gatilhos nem bônus. |
| Contraluz Perfeita | O Luminar distingue o destino de cada manifestação. A mesma luz pode restaurar ou punir, desde que sua intenção esteja perfeitamente definida. O Fulgor fortalece Curas e Barreiras em +2% de potência, e o Julgamento dá +2% de Precisão ao Dano Direto. |

## 7. Doutrinas

As Doutrinas não têm nome próprio: são **Doutrina I, II e III** (já é assim no jogo).

```
[asset: personagem]

🗂️ **Doutrinas**

*Ninguém enfrenta uma cripta como enfrenta a arena. Uma Doutrina guarda um jeito de lutar, com as armas, as Artes e os Talentos certos, pronta para quando a estrada pedir.*

📜 **Lista de Doutrinas:**

✅ **Doutrina I**
🚫 **Doutrina II**
🚫 **Doutrina III**
```

```
[✅ Doutrina I]
[🚫 Doutrina II]
[🚫 Doutrina III]
[↩️ Retornar]
[🏠 Menu Principal]
```

Detalhe: posições no formato da seção 1 (`✋ **Principal:**` e o item na linha de baixo),
linha em branco depois de `Artes Equipadas:` e `Talentos:`, e Talentos com o emoji próprio:

```
📄 **Página** · `3/3`

🌳 **Talentos:**

🔥 Aço Desperto
🛡️ Guarda Preparada
🚫 Vazio
```

```
[✅ Ativar] [✏️ Editar]      (Ativar só se estiver inativa)
[◀️ Anterior] [▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

## 8. História

### 8.1 Linha em branco entre o título e o texto

```
📜 **A Filha do Ferreiro**

┃ Nasci entre o martelo e a brasa, numa vila que não existe mais…
```

### 8.2 Sem história

```
⚠️ Nenhuma história escrita ainda.
```

### 8.3 Mensagem divulgada (assinatura no fim)

```
📖 **A Filha do Ferreiro**

┃ Nasci entre o martelo e a brasa, numa vila que não existe mais…

✍️ **Aldren** · Nv. 12
```

- **Onde:** Chat Global (o link você manda depois; até lá o botão mostra o texto para copiar,
  como o Divulgar do Mercado faz sem link configurado).
- **Recarga:** 1 vez por dia. Antes disso: `⚠️ Você já divulgou sua história hoje. Tente de novo amanhã.`

### 8.4 Mínimo de 600 caracteres

Sai **agora** (pergunta 4). Motivo: o pedido diz "um aviso só, quando passa de 1.200"; se o
mínimo ficasse, teria um segundo aviso. Fica só o máximo de 1.200.

## 9. Cosméticos

### 9.1 Lista de Aparências

```
✅🌒 Viajante de Asterion
🧍 Sobrevivente de Nareth
🌫️ Errante das Cinzas
```

Títulos e Molduras seguem o mesmo molde (`✅🎖️ Caminhante das Cinzas`).

### 9.2 Detalhe

```
🧍 **Sobrevivente de Nareth**

*Tecido cru queimado pelo sol das planícies, remendado com o que havia por perto. Quem o veste aprendeu a andar sem norte e a voltar mesmo assim.*

🔵 **Raridade** · `Raro`
🌐 **Origem** · `Horizonte sem Norte`
🚫 **Status** · `Desequipada`
```

Equipada: `✅ **Status** · \`Equipada\``. Títulos e Molduras no masculino (`Desequipado`,
`Equipado`).

```
[✅ Equipar]          (só se não estiver equipada)
[↩️ Retornar]
[🏠 Menu Principal]
```

### 9.3 Descrições novas das Aparências (substituem as da §9.4 do arquivo original)

Em vez de descrever a roupa, cada descrição conta a história dela: de onde veio, quem usou
primeiro e por que ainda existe.

| Aparência | Descrição |
|---|---|
| 🌒 Viajante de Asterion | Ninguém sabe quem costurou a primeira destas capas. Contam que ela passou de ombro em ombro pelas estradas, sempre deixada no último abrigo por quem não precisava mais dela, e sempre encontrada por quem estava só começando. Vesti-la é aceitar que você também vai deixá-la para alguém, um dia. |
| 🧍 Sobrevivente de Nareth | Quando os marcos de Nareth pararam de apontar o caminho, as caravanas se perderam nas planícies por semanas. Os poucos que voltaram vinham vestidos com o que sobrou das tendas e das bandeiras. Desde então, quem atravessa Nareth sem norte e volta ganha o direito de usar a mesma roupa remendada. |
| 🌫️ Errante das Cinzas | Os primeiros que cruzaram o Ocaso depois da queda do céu voltaram cobertos de fuligem, e a fuligem nunca saiu. Os vilarejos passaram a chamá-los de Errantes das Cinzas, metade com medo, metade com respeito. O manto é herança deles: quem o veste prometeu não esquecer o que o fogo levou. |
| 🏞️ Sobrevivente dos Vales | Nos Vales dos Enforcados, os condenados eram deixados nas árvores para que a mata decidisse o fim. Alguns cortaram as cordas e fugiram pela floresta, vestidos com o couro que arrancaram dos próprios carrascos. Os poucos que desceram vivos guardaram um pedaço de corda, para lembrar que escaparam. |
| 🌊 Sobrevivente das Várzeas | Na noite em que a água das Várzeas ficou vermelha, as vilas da margem afundaram antes do amanhecer. Quem sobreviveu passou dias agarrado aos telhados, com a roupa encharcada de sal e lama rubra. Ninguém lavou essas roupas depois: elas são o registro do que a várzea levou. |
| ⚓ Capa do Porto da Salmoura | No Porto da Salmoura, a capa encerada é dada a quem ajuda a puxar um barco da tempestade. Não se compra nem se pede; só se recebe das mãos de um pescador, sem cerimônia. Quem a carrega fora do porto leva junto uma dívida antiga de gratidão, e qualquer cais da costa a reconhece. |
| 🕸️ Viajante do Véu | Os primeiros a entrar nos Confins do Véu voltaram mudos, e as roupas deles nunca pararam de se mexer. Os fios pálidos cresceram na trama enquanto dormiam, como se algo do outro lado quisesse acompanhá-los. Hoje, quem volta do Véu veste o traje por escolha, para avisar aos outros que já cruzou o limite. |
| 🪽 Arauto de Asterion | Quando as regiões ainda não se falavam, os Arautos levavam notícias de uma muralha a outra, a pé e sem escolta. Muitos não chegaram. As vestes com asas bordadas passaram a ser dadas a quem carregasse o chamado de Asterion até o fim do caminho, custe o que custar. |
| 🧥 Manto de Quem Respondeu | Quando o chamado ecoou pela primeira vez, poucos atenderam. Esses poucos não pediram brasão nem título; amarraram um nó de corda no fecho do manto e partiram. O nó virou o único sinal entre eles, e só quem estava lá desde o começo sabe dá-lo do jeito certo. |
| 🎒 Vestes do Itinerante dos Ecos | Os Itinerantes seguiam os ecos de lugar em lugar, recolhendo o que cada um deixava para trás: uma pedra, um botão, um bilhete sem assinatura. Cada objeto ia para um bolso costurado na hora, até as roupas pesarem mais do que a bolsa. Quem as veste herda os bolsos e a promessa de continuar recolhendo. |
| 📝 Traje do Registrador de Campo | Depois que os arquivos de Asterion queimaram, alguns decidiram anotar tudo de novo, à mão, no próprio campo. Os Registradores andavam com tinta, cera e carvão, e escreviam até quando o chão tremia. O casaco é deles, e lembra que o que não se escreve some nas cinzas. |
| 📖 Manto da Última Leitura | Os ecos deixaram uma frase escrita pela metade em todas as ruínas que tocaram. Só alguns conseguiram ler a frase inteira, e quem leu nunca contou o final. O manto, coberto de letras que mudam de lugar, é dado a quem chegou à última página e fechou o que os ecos haviam aberto. |
| 👑 Manto do Patrono | Quando a estrada ainda estava sendo aberta, alguns sustentaram Asterion com o que tinham: ouro, abrigo, ferramentas e tempo. Não lutaram nas linhas de frente, mas sem eles não haveria linha nenhuma. O manto leva a gratidão de quem veio depois e o nome de quem ajudou a abrir o caminho. |

## 10. Feitos

### 10.1 Tela inicial: botões em 2 colunas

```
[🧭 Exploração] [⚔️ Combate]
[🏰 Guilda] [🏟️ Arena]
[🌌 Eventos] [⛓️ PvE]
[⚒️ Ofícios] [📖 Crônicas]
[🐾 Bestiário] [👁️ Segredos]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 10.2 Categoria: estado na linha de baixo

```
🧭 **Cinzas na Estrada**
✅ `Concluído`

🧭 **Andarilho das Cinzas**
⏳ `Pendente`
```

### 10.3 Recompensas (molde novo, em todo o jogo)

Linha em branco depois de `🎁 **Recompensas:**`. Vale para **todas** as telas que mostram
recompensa (Prólogo, Desbravar, Masmorras, Missões, Eventos, Flagelo, Feitos etc.), porque
todas usam o mesmo ajudante (`ui_format.rewards`).

```
⚔️ **A Última Guarda**

*Você enfrentou o Vigia Partido e o derrubou pela primeira vez. A última guarda do Ocaso caiu, e o caminho que ela protegia agora é seu.*

🌐 **Origem** · `Terras do Ocaso`
✅ **Status** · `Concluído`

🎁 **Recompensas:**

✨ `2.370 XP`
⛏️ `2 Ferro de Fuligem`
🐾 `2 Couro Escoriado`
🌿 `2 Erva Cinzenta`
💧 `2 Resíduo do Ocaso`
🪨 `1 Pó de Têmpera I`
🎖️ `Vigia das Cinzas`
```

### 10.4 Sugestão de XP e materiais (pergunta 1)

Regra que usei, para você balancear depois mexendo só em 3 números por porte:

| Porte | Quando | XP | Materiais |
|---|---|---|---|
| Grande | concluir a campanha de uma Região | 30% do XP do nível de referência | 3 de cada básico + 2 Fragmentos |
| Médio | chefe, Masmorra, missão principal, Bestiário completo, Região explorada, Crônica | 15% | 2 de cada básico + 1 Fragmento |
| Pequeno | descoberta, segredo, registro, voto, Prólogo | 8% (o mesmo dos Eventos) | 1 de cada básico |

- "XP do nível de referência" = XP que falta para subir no nível final da Região (Ocaso Nv.10,
  Vales Nv.20, Nareth Nv.30, Várzeas Nv.40, Altos Nv.50, Confins e Crônica Nv.59; Prólogo
  Nv.1). Arredondado de 10 em 10.
- "Básicos" = os 4 materiais básicos da Região do Feito (Metal, Couro, Reagente, Essência).
- "Pó de Têmpera" = o antigo Pó de Têmpera, do Grau da Região.
- Feitos já concedidos antes desta mudança: a recompensa nova **não** é paga de novo para quem
  já tem o Feito (evita pagar de uma vez centenas de milhares de XP para jogadores antigos).
  Se preferir pagar retroativo, me avise.

| # | Feito | Porte | XP | Materiais |
|---|---|---|---|---|
| 1 | Cinzas na Estrada | Pequeno | `380 XP` | 1 de cada básico I |
| 2 | Andarilho das Cinzas | Pequeno | `380 XP` | 1 de cada básico I |
| 3 | Sob a Superfície | Pequeno | `1.260 XP` | 1 de cada básico I |
| 4 | A Última Guarda | Médio | `2.370 XP` | 2 de cada básico I + 1 Pó de Têmpera I |
| 5 | Silêncio entre os Nomes | Médio | `2.370 XP` | 2 de cada básico I + 1 Pó de Têmpera I |
| 6 | A Ordem Interrompida | Médio | `2.370 XP` | 2 de cada básico I + 1 Pó de Têmpera I |
| 7 | Cinzas Fraturadas | Médio | `2.370 XP` | 2 de cada básico I + 1 Pó de Têmpera I |
| 8 | Caçador do Ocaso | Médio | `2.370 XP` | 2 de cada básico I + 1 Pó de Têmpera I |
| 9 | Entre Aquilo que Caça | Pequeno | `1.260 XP` | 1 de cada básico I |
| 10 | Testemunha dos Guardiões | Pequeno | `1.260 XP` | 1 de cada básico I |
| 11 | Nomes sob a Cinza | Pequeno | `1.260 XP` | 1 de cada básico I |
| 12 | A Ordem Ainda Permanece | Pequeno | `1.260 XP` | 1 de cada básico I |
| 13 | Terras do Ocaso | Grande | `4.740 XP` | 3 de cada básico I + 2 Pó de Têmpera I |
| 14 | Primeiro Meridiano | Médio | `9.780 XP` | 2 de cada básico III + 1 Pó de Têmpera III |
| 15 | Andarilho de Nareth | Médio | `9.780 XP` | 2 de cada básico III + 1 Pó de Têmpera III |
| 16 | Sob o Mesmo Eixo | Pequeno | `5.220 XP` | 1 de cada básico III |
| 17 | A Câmara se Cala | Médio | `9.780 XP` | 2 de cada básico III + 1 Pó de Têmpera III |
| 18 | O Que Retorna | Médio | `9.780 XP` | 2 de cada básico III + 1 Pó de Têmpera III |
| 19 | Referência Afundada | Médio | `9.780 XP` | 2 de cada básico III + 1 Pó de Têmpera III |
| 20 | Eixos Fraturados | Médio | `9.780 XP` | 2 de cada básico III + 1 Pó de Têmpera III |
| 21 | Caçador de Nareth | Médio | `9.780 XP` | 2 de cada básico III + 1 Pó de Têmpera III |
| 22 | Horizonte sem Norte | Pequeno | `5.220 XP` | 1 de cada básico III |
| 23 | A Medida que Permanece | Pequeno | `5.220 XP` | 1 de cada básico III |
| 24 | Os Caminhos que Não Coincidem | Pequeno | `5.220 XP` | 1 de cada básico III |
| 25 | A Rede Mede Ainda | Pequeno | `5.220 XP` | 1 de cada básico III |
| 26 | Planícies de Nareth | Grande | `19.560 XP` | 3 de cada básico III + 2 Pó de Têmpera III |
| 27 | O Berço Silencia | Médio | `5.430 XP` | 2 de cada básico II + 1 Pó de Têmpera II |
| 28 | Aquilo que Pende | Médio | `5.430 XP` | 2 de cada básico II + 1 Pó de Têmpera II |
| 29 | Sob as Raízes | Pequeno | `2.900 XP` | 1 de cada básico II |
| 30 | O Nó Antigo | Médio | `5.430 XP` | 2 de cada básico II + 1 Pó de Têmpera II |
| 31 | Raízes Fraturadas | Médio | `5.430 XP` | 2 de cada básico II + 1 Pó de Têmpera II |
| 32 | A Pedra que Ainda Guarda | Pequeno | `2.900 XP` | 1 de cada básico II |
| 33 | Vales dos Enforcados | Grande | `10.860 XP` | 3 de cada básico II + 2 Pó de Têmpera II |
| 34 | A Rede Não Dorme | Pequeno | `2.900 XP` | 1 de cada básico II |
| 35 | Nomes Presos à Madeira | Pequeno | `2.900 XP` | 1 de cada básico II |
| 36 | Água de Ferro | Médio | `15.420 XP` | 2 de cada básico IV + 1 Pó de Têmpera IV |
| 37 | Entre os Diques | Pequeno | `8.220 XP` | 1 de cada básico IV |
| 38 | O Pulso sob a Lama | Médio | `15.420 XP` | 2 de cada básico IV + 1 Pó de Têmpera IV |
| 39 | Hortos Vazios | Médio | `15.420 XP` | 2 de cada básico IV + 1 Pó de Têmpera IV |
| 40 | Nome Recuperado | Pequeno | `8.220 XP` | 1 de cada básico IV |
| 41 | Transferência | Médio | `15.420 XP` | 2 de cada básico IV + 1 Pó de Têmpera IV |
| 42 | Sem Paciente | Médio | `15.420 XP` | 2 de cada básico IV + 1 Pó de Têmpera IV |
| 43 | Fluxo Contido | Médio | `15.420 XP` | 2 de cada básico IV + 1 Pó de Têmpera IV |
| 44 | Persistência tem Preço | Médio | `15.420 XP` | 2 de cada básico IV + 1 Pó de Têmpera IV |
| 45 | Quarentena Encerrada | Médio | `15.420 XP` | 2 de cada básico IV + 1 Pó de Têmpera IV |
| 46 | Matriz Silenciada | Médio | `15.420 XP` | 2 de cada básico IV + 1 Pó de Têmpera IV |
| 47 | Naturalista das Várzeas | Médio | `15.420 XP` | 2 de cada básico IV + 1 Pó de Têmpera IV |
| 48 | Cartógrafo Carmesim | Médio | `15.420 XP` | 2 de cada básico IV + 1 Pó de Têmpera IV |
| 49 | Ordens de Emergência | Médio | `22.350 XP` | 2 de cada básico V + 1 Pó de Têmpera V |
| 50 | Continuidade a Qualquer Custo | Médio | `22.350 XP` | 2 de cada básico V + 1 Pó de Têmpera V |
| 51 | Os Desvelados | Médio | `22.350 XP` | 2 de cada básico V + 1 Pó de Têmpera V |
| 52 | Fora do Arquivo | Pequeno | `11.920 XP` | 1 de cada básico V |
| 53 | Dizer Não | Pequeno | `11.920 XP` | 1 de cada básico V |
| 54 | A Ordem que Restou | Médio | `22.350 XP` | 2 de cada básico V + 1 Pó de Têmpera V |
| 55 | Antes da Convergência | Médio | `22.350 XP` | 2 de cada básico V + 1 Pó de Têmpera V |
| 56 | O Peso Pode Cessar | Médio | `22.350 XP` | 2 de cada básico V + 1 Pó de Têmpera V |
| 57 | Altos Cinéreos | Grande | `44.700 XP` | 3 de cada básico V + 2 Pó de Têmpera V |
| 58 | Cartógrafo do Peso | Médio | `22.350 XP` | 2 de cada básico V + 1 Pó de Têmpera V |
| 59 | Peso em Movimento | Médio | `22.350 XP` | 2 de cada básico V + 1 Pó de Têmpera V |
| 60 | Primeira Marcha | Médio | `29.680 XP` | 2 de cada básico VI + 1 Pó de Têmpera VI |
| 61 | O Nome da Fratura | Médio | `29.680 XP` | 2 de cada básico VI + 1 Pó de Têmpera VI |
| 62 | Nomear sem Dominar | Médio | `29.680 XP` | 2 de cada básico VI + 1 Pó de Têmpera VI |
| 63 | Nó Não é Fonte | Médio | `29.680 XP` | 2 de cada básico VI + 1 Pó de Têmpera VI |
| 64 | A Noite Reconstruída | Médio | `29.680 XP` | 2 de cada básico VI + 1 Pó de Têmpera VI |
| 65 | Encerrar sem Curar | Médio | `29.680 XP` | 2 de cada básico VI + 1 Pó de Têmpera VI |
| 66 | Depois da Ordem | Médio | `29.680 XP` | 2 de cada básico VI + 1 Pó de Têmpera VI |
| 67 | Confins do Véu | Grande | `59.370 XP` | 3 de cada básico VI + 2 Pó de Têmpera VI |
| 68 | Versões Preservadas | Médio | `29.680 XP` | 2 de cada básico VI + 1 Pó de Têmpera VI |
| 69 | Multidão Repetida | Médio | `29.680 XP` | 2 de cada básico VI + 1 Pó de Têmpera VI |
| 70 | Escriba Repetido | Médio | `29.680 XP` | 2 de cada básico VI + 1 Pó de Têmpera VI |
| 71 | Fim de Turno | Médio | `29.680 XP` | 2 de cada básico VI + 1 Pó de Têmpera VI |
| 72 | Sem Resposta | Médio | `29.680 XP` | 2 de cada básico VI + 1 Pó de Têmpera VI |
| 73 | Respondeu ao Eco | Pequeno | `15.830 XP` | 1 de cada básico VI |

Básicos de cada Grau:
I ⛏️ Ferro de Fuligem, 🐾 Couro Escoriado, 🌿 Erva Cinzenta, 💧 Resíduo do Ocaso ·
II ⛏️ Ferro Enredado, 🐾 Couro Musgoso, 🌿 Erva de Turfa, 💧 Resina Enredada ·
III ⛏️ Bronze de Marco, 🐾 Couro de Horizonte, 🌿 Erva de Vento, 💧 Pó de Eixo ·
IV ⛏️ Ferro de Salmoura, 🐾 Couro de Várzea, 🌿 Junco Ferruginoso, 💧 Soro Antigo ·
V ⛏️ Ferro de Contrapeso, 🐾 Couro de Escarpa, 🌿 Líquen de Pedreira, 💧 Cinza de Basalto ·
VI ⛏️ Ferro de Baliza, 🐾 Couro de Marcha, 🌿 Musgo de Limiar, 💧 Pó de Referência.

### 10.5 Feitos de "dificuldade Fraturada" (pergunta 2)

Achei uma brecha: o jogo já guarda cada Masmorra concluída (tabela `dungeon_runs`). A
condição passa de "concluir em Fraturada" para **concluir as duas Masmorras da Região 10
vezes cada**. Nome, Moldura e recompensa continuam.

| # | Feito | Condição nova | Descrição base |
|---|---|---|---|
| 7 | Cinzas Fraturadas | Concluir a Cripta do Ocaso e as Galerias do Vigia 10 vezes cada. | Você desceu tantas vezes à Cripta e às Galerias que a pedra já racha sob os seus passos. |
| 20 | Eixos Fraturados | Concluir as Galerias do Meridiano e o Observatório Afundado 10 vezes cada. | Você voltou tantas vezes aos eixos de Nareth que eles já não sabem se partir sem você. |
| 31 | Raízes Fraturadas | Concluir o Fosso das Raízes e o Santuário do Nó Antigo 10 vezes cada. | Você atravessou tantas vezes o Fosso e o Santuário que as raízes já se partem ao ouvir seus passos. |

O "10 vezes" é sugestão minha; troque se quiser.

## 11. Bug corrigido nesta fase

Muralha Breve e Véu Premonitório: `🎯 Alvo · 1 Inimigo` passa a `🎯 Alvo · Você`
(Arte sem dano que só dá Barreira em si mesmo).

## 12. Emojis dos Materiais

Hoje só 13 Materiais têm emoji próprio; os outros 46 aparecem com 🧱. Cada Material passa a
ter o seu. Exceção: Catalisador de Elite e Pó de Têmpera são a mesma peça em
Graus diferentes, então mantêm um emoji por família (⚗️ e 🪨) e o Grau os diferencia.
O 🧱 continua só no botão e no filtro **Materiais** do Inventário.

**Básicos (por Região)**

| Grau | Metal | Couro | Reagente | Essência |
|---|---|---|---|---|
| I · Terras do Ocaso | ⛓️ Ferro de Fuligem | 🐗 Couro Escoriado | 🌾 Erva Cinzenta | 🌫️ Resíduo do Ocaso |
| II · Vales dos Enforcados | 🪝 Ferro Enredado | 🦌 Couro Musgoso | 🍂 Erva de Turfa | 🍯 Resina Enredada |
| III · Planícies de Nareth | 🔔 Bronze de Marco | 🐎 Couro de Horizonte | 🍃 Erva de Vento | 🧭 Pó de Eixo |
| IV · Várzeas Carmesins | 🧂 Ferro de Salmoura | 🐊 Couro de Várzea | 🎋 Junco Ferruginoso | 🫗 Soro Antigo |
| V · Altos Cinéreos | ⚖️ Ferro de Contrapeso | 🐐 Couro de Escarpa | 🍄 Líquen de Pedreira | 🌋 Cinza de Basalto |
| VI · Confins do Véu | 📍 Ferro de Baliza | 🥾 Couro de Marcha | 🌿 Musgo de Limiar | ✨ Pó de Referência |

**Recursos Especiais**

| Material | Emoji |
|---|---|
| Catalisador de Elite I a VI | ⚗️ |
| Pó de Têmpera I a VI | 🪨 |

**Núcleos (um por chefe ou Masmorra)**

| Núcleo (nome novo) | Emoji |
|---|---|
| Brasa Sepulcral (de: Núcleo da Cripta do Ocaso) | ⚰️ |
| Lanterna Morta (de: Núcleo das Galerias do Vigia) | 🏮 |
| Olho Partido (de: Núcleo do Vigia Partido) | 👁️ |
| Semente Mãe (de: Núcleo da Matriarca das Raízes) | 🌳 |
| Raiz Funda (de: Núcleo do Fosso das Raízes) | 🕳️ |
| Nó Vivo (de: Núcleo do Nó Antigo) | 🪢 |
| Agulha Cega (de: Núcleo das Galerias do Meridiano) | 🗺️ |
| Lente Submersa (de: Núcleo do Observatório Afundado) | 🔭 |
| Coroa Invertida (de: Núcleo do Arconte Invertido) | 🔻 |
| Febre Afogada (de: Núcleo da Enfermaria Afundada) | ⚕️ |
| Gota Turva (de: Núcleo da Cisterna de Transferência) | 🫙 |
| Pulso Rubro (de: Núcleo da Matriz Rubra) | 🫀 |
| Peito do Colosso (de: Núcleo do Colosso Cinéreo) | 🗿 |
| Pedra-Lastro (de: Núcleo da Pedreira do Contrapeso) | ⛏️ |
| Chave Funda (de: Núcleo da Bastilha Profunda) | 🏰 |
| Folha do Retorno (de: Núcleo do Arquivo do Retorno) | 📚 |
| Eco Contrário (de: Núcleo da Câmara das Contradições) | 🌀 |

**Materiais do Flagelo**

| Material | Emoji |
|---|---|
| Cinza Densa | ♨️ |
| Laço Morto | 🧵 |
| Marco Partido | 🪦 |
| Coágulo Rubro | 🩸 |
| Peso Fraturado | ⚓ |
| Leitura Avessa | 📜 |

O emoji aparece em todo lugar onde o Material é listado: Inventário, detalhe, Recompensas,
receitas, Mercado e Armazém.

## 13. Nomes novos das Runas

Os Encantamentos **já têm nomes próprios** no jogo (Fio Cinéreo, Pele de Pedra, Marca da Fresta,
Seiva da Matriarca…); o "Encantamento da Brasa" do meu molde estava errado, e eles ficam como
estão. As 32 Runas deixam de se chamar "Runa da X" e ganham nome próprio. O tipo continua
aparecendo no detalhe (`🔷 **Runa** · \`Olho da Fresta\``). De quebra, corrige três nomes com
erro de gênero no jogo ("Runa da Caminhante", "Runa da Presságio", "Runa da Desvio").

| Atributo | Terras do Ocaso | Vales dos Enforcados | Planícies de Nareth | Várzeas Carmesins |
|---|---|---|---|---|
| ATQ | Ferrão de Brasa | Acúleo | Lança do Meridiano | Rompe-Dique |
| DEF | Lápide Cinzenta | Carapaça Velha | Prumo Firme | Comporta |
| AGI | Rastro do Andarilho | Salto das Copas | Vento Aberto | Junco Ligeiro |
| Precisão | Olho da Fresta | Nó Certeiro | Marco Zero | Lanceta |
| Crítico | Agouro Rubro | Presa da Forca | Estrela Distante | Sangria |
| HP | Lume Teimoso | Seiva Negra | Tenda Antiga | Sutura |
| Esquiva | Sombra Esquiva | Bruma Funda | Miragem | Correnteza |
| Bloqueio | Portão de Fuligem | Raiz Mestra | Muro de Eixo | Eclusa |

## 14. Nomes mais curtos

| Hoje | Novo |
|---|---|
| Pó de Têmpera I a VI | **Pó de Têmpera I a VI** (já decidido na auditoria) |
| Fragmento de Cinza Condensada | Cinza Densa |
| Fibra do Laço Morto | Laço Morto |
| Marco do Meridiano Partido | Marco Partido |
| Coágulo de Salmoura Rubra | Coágulo Rubro |
| Peso Fraturado | Peso Fraturado (já é curto) |
| Fragmento de Leitura Incompatível | Leitura Avessa |

Muda só o nome que aparece; o código interno de cada item continua o mesmo, então ninguém perde
o que já tem.

**Núcleos:** saem do "Núcleo da/do + lugar" e ganham nome próprio curto, ligado ao chefe ou à
Masmorra de onde vêm. O detalhe continua mostrando `🧱 **Tipo** · \`Núcleo de Chefe\``, então
fica claro que é um Núcleo.

| Hoje | Novo |
|---|---|
| Núcleo da Cripta do Ocaso | Brasa Sepulcral |
| Núcleo das Galerias do Vigia | Lanterna Morta |
| Núcleo do Vigia Partido | Olho Partido |
| Núcleo da Matriarca das Raízes | Semente Mãe |
| Núcleo do Fosso das Raízes | Raiz Funda |
| Núcleo do Nó Antigo | Nó Vivo |
| Núcleo das Galerias do Meridiano | Agulha Cega |
| Núcleo do Observatório Afundado | Lente Submersa |
| Núcleo do Arconte Invertido | Coroa Invertida |
| Núcleo da Enfermaria Afundada | Febre Afogada |
| Núcleo da Cisterna de Transferência | Gota Turva |
| Núcleo da Matriz Rubra | Pulso Rubro |
| Núcleo do Colosso Cinéreo | Peito do Colosso |
| Núcleo da Pedreira do Contrapeso | Pedra-Lastro |
| Núcleo da Bastilha Profunda | Chave Funda |
| Núcleo do Arquivo do Retorno | Folha do Retorno |
| Núcleo da Câmara das Contradições | Eco Contrário |
