# Moldes da Fase C2: Refúgio, NPCs e Aventura

Versão para aprovação (2026-12-04). Segue o `GUIA_DE_ESTILO.md`. Cada narração tem **1 versão base**; as 3 variantes ficam para a Fase D.

Como ler:
- `**texto**` = negrito, `*texto*` = itálico, `` `texto` `` = monoespaçado.
- `[Botão]` = um botão. `[A] [B]` na mesma linha = dois botões lado a lado.
- Regra dos botões de opção: quantidade **par** fica lado a lado, em pares (4 = 2x2); quantidade **ímpar** fica um abaixo do outro. Como a lista muda (família aprendida sai, Classe sem escudo etc.), o jogo aplica a regra pela quantidade que sobrar.
- Parágrafos de narração e de fala são sempre um bloco inteiro, sem quebra de linha no meio.
- Dados de exemplo (nomes, números) são só ilustração; o jogo mostra os dados reais.
- **Mudança** = o que muda em relação ao jogo de hoje.
- `{local}` = o jogo troca pelo nome do Local da luta.

Regra em todas as telas desta fase: os dois últimos botões são `↩️ Retornar` e `🏠 Menu Principal`, nessa ordem.

As perguntas que dependem de você estão no fim (seção 14). As 72 narrações de monstros estão no Apêndice A.

---

## 1. Aventura

**Mudanças:** descrição com mais profundidade; `🏠 Menu Principal` no fim; Masmorras com o mesmo emoji da tela delas (🗝️).

```
[asset: mapa da Região atual]

⛰️ **Aventura**

*Além dos muros do Refúgio, a cinza cobre tudo por igual: estrada, ruína e osso. Há trilhas que só aparecem para quem insiste em caminhar, portas que esperam debaixo da terra e coisas que espreitam entre uma coisa e outra. Cada passo para fora é uma escolha, e as Terras do Ocaso não esquecem quem as atravessa.*
```

```
[⚔️ Desbravar]
[🗝️ Masmorras]
[🌘 Refúgio do Ocaso]
[↩️ Retornar]
[🏠 Menu Principal]
```

---

## 2. Desbravar: narração dos monstros

**Mudanças:** as 72 narrações deixam de começar com `Em {local},`. O Local vai no meio da frase ou nem aparece. As palavras coladas (`costelasà mostra`) somem: cada frase é revisada.

Exemplo (Cão Cinéreo, tom aprovado na Fase B):

```
🐺 **Cão Cinéreo**

*Um rosnado grave sobe da fuligem antes que você veja de onde vem. Das cinzas de {local} sai um cão de pelo cinza, costelas marcando a pele e focinho sujo de brasa. Ele não corre: fareja o ar devagar, como quem reconhece um cheiro antigo e já decidiu o que fazer com ele.*
```

O resto da tela de luta não muda. Todas as 72 narrações estão no **Apêndice A**.

---

## 3. Derrota (Desbravar)

**Mudanças:** `❤️ **HP**` em negrito, no padrão das linhas de informação; narração nova.

```
[asset: Braseiro onde você desperta]

💀 **Derrota**

*O último golpe chega antes que a guarda se refaça, e o chão sobe ao encontro do seu rosto. A luta se apaga num gosto de cinza e ferro. Quando os olhos voltam a abrir, é o calor do {braseiro} que devolve o ar aos pulmões; o corpo está inteiro, mas a queda ainda pesa em cada respiração.*

❤️ **HP** · `1/250`
🟩⬜⬜⬜⬜⬜⬜⬜⬜⬜
```

```
[🔥 Descansar]
[🏠 Menu Principal]
```

`{braseiro}` = nome do Braseiro onde o personagem desperta (já é assim hoje).

---

## 4. Masmorras

**Mudanças:** narração muda conforme o número de Masmorras conhecidas (0, 1, 2 ou mais); cada Masmorra ganha narração própria na tela antes de entrar (hoje todas usam o mesmo texto); `🗝️` como emoji do menu.

Asset: **não existe asset neutro de Masmorras**. Enquanto você não criar, continua o da Cripta (`dungeon_crypt`). Sugestão de nome do arquivo: `assets/menu/menu_masmorras.v01.png`.

### 4.1 Nenhuma Masmorra conhecida

```
🗝️ **Masmorras**

*Debaixo da cinza há portas que ninguém abre há muito tempo, mas você ainda não encontrou nenhuma. Elas não se mostram a quem só passa pela estrada: aparecem para quem desbrava, cedo ou tarde, quando o chão cede um pouco mais que o normal.*
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

### 4.2 Uma Masmorra conhecida

```
🗝️ **Masmorras**

*Você já sabe onde fica uma das portas. Ela continua lá, fechada sob a cinza, guardando o que ninguém veio buscar. Outras devem existir, à espera de quem tenha coragem de procurar.*
```

```
[⛓️ Cripta do Ocaso]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 4.3 Duas ou mais Masmorras conhecidas

```
🗝️ **Masmorras**

*Você conhece mais de um caminho para baixo. Cada porta guarda um silêncio diferente, e nenhuma delas promete volta. Escolha qual escuridão vai enfrentar hoje.*
```

```
[⛓️ Cripta do Ocaso]
[🏛️ Galerias do Vigia]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 4.4 Tela de cada Masmorra (antes de entrar)

Molde (o aviso só aparece quando houver bloqueio, como hoje):

```
⛓️ **Cripta do Ocaso**

*(narração da Masmorra, abaixo)*
```

```
[👤 Solo]
[👥 Grupo]
[↩️ Retornar]
[🏠 Menu Principal]
```

**Mudança:** Solo e Grupo ficam um abaixo do outro (decisão do Pedro em 2026-12-23; exceção à regra de pares).

Narrações (1 base por Masmorra):

- **Cripta do Ocaso:** *Uma escada de pedra desce para o escuro sob a cinza. Do fundo sobe um cheiro de fuligem velha e de nomes que alguém quis apagar. Lá embaixo, algo ainda revira as cinzas.*
- **Galerias do Vigia:** *Sob as Ruínas do Vigia, uma porta estreita espera fechada, limpa demais para um lugar abandonado. Do outro lado não há som nenhum, só a certeza de que tudo ali dentro continua em ordem, à espera de alguém para vigiar.*
- **Fosso das Raízes:** *A Mata Suspensa se abre num vazio sem fundo, cruzado por raízes esticadas como cordas. Uma passarela velha desce entre elas, marcada por quem passou antes. Nem todos deixaram marca na volta.*
- **Santuário do Nó Antigo:** *No fundo do Claustro das Raízes, pedra lavrada e raiz viva disputam a mesma entrada, e nenhuma das duas cede. O que elas apertam lá dentro ainda tem quem o proteja.*
- **Galerias do Meridiano:** *Uma comporta antiga nos Canais Secos guarda a descida. Abaixo da planície, trilhos e tubos correm em linhas retas demais, e quem entra percebe tarde que todo corredor volta ao ponto de partida.*
- **Observatório Afundado:** *Uma escada inclinada desce do Observatório do Eixo para uma pedra que perdeu o prumo. Lá embaixo, marcas de medição cobrem as paredes, e nenhuma concorda com a outra.*
- **Enfermaria Afundada:** *Nos Brejos do Pulso, uma porta baixa deixa escapar água parada e cheiro de remédio velho. Lá dentro, leitos de pedra esperam em fila. Ninguém que entrou ali recebeu alta.*
- **Cisterna de Transferência:** *Um duto largo nas Galerias de Transferência pulsa sob a sua mão. Do outro lado, bombas estalam dentro das paredes e um líquido rubro corre por canais que ninguém desligou.*
- **Pedreira do Contrapeso:** *Uma rampa de arrasto desce das Pedreiras Suspensas até o corte. Guindastes rangem sobre o vazio, e cabos grossos ainda se movem, cumprindo um trabalho que ninguém mandou parar.*
- **Bastilha Profunda:** *Uma escada fria desce da Bastilha de Carga. Nas paredes, placas de ordem mandam abrir e mandam fechar a mesma passagem. Nenhuma foi revogada, e lá embaixo algo ainda obedece a todas.*
- **Arquivo do Retorno:** *Nas Estradas Ausentes, uma porta de registro guarda os nomes de quem partiu e de quem voltou. Alguns nomes aparecem duas vezes. Antes de entrar, você se pergunta se o seu já está lá.*
- **Câmara das Contradições:** *Do Nó Central, um corredor leva a uma câmara onde cada parede afirma uma coisa e a vizinha afirma o oposto. Lá dentro, toda certeza que você trouxer vai ser posta à prova.*

Os textos de dentro da Masmorra (entrada, Braseiro, derrota etc.) não mudam nesta fase.

---

## 5. Refúgio do Ocaso

**Mudanças:** descrição nova; botões em pares (6 NPCs = 3 linhas); `↩️ Retornar` volta à **⛰️ Aventura** (hoje chama `tdo:explore`, que **dispara um Desbravar** em vez de voltar: é um bug); `🏠 Menu Principal` no fim.

```
[asset: Refúgio do Ocaso]

🌘 **Refúgio do Ocaso**

*Muros remendados com pedra de ruína seguram o vento e a cinza do lado de fora. No centro, o braseiro nunca se apaga, e à volta dele o abrigo trabalha sem pressa: o martelo de Thorin, a pena de Oren, o tilintar dos frascos de Sila. Aqui ninguém pergunta de onde você veio, só se pretende voltar para a estrada.*
```

```
[🧭 Alda] [🖋️ Oren]
[⚔️ Darian] [⚒️ Thorin]
[🧪 Sila] [🎖️ Vael]
[↩️ Retornar]
[🏠 Menu Principal]
```

As falas de Alda e Oren não mudam nesta fase; as telas deles só ganham `🏠 Menu Principal`.

---

## 6. Darian

### 6.1 Darian (entrada)

**Mudanças:** botões com o nome completo do treinamento; `🏠 Menu Principal`. A fala atual de Darian continua (já está imersiva).

```
[asset: Darian]

**⚔️ Darian, o Mestre de Armas**

(fala atual, sem mudança)
```

```
[⚔️ Treinamento de Armas]
[🥋 Treinamento de Armaduras]
[🛡️ Treinamento de Escudos]      ← só para quem pode usar escudo, como hoje
[↩️ Retornar]
[🏠 Menu Principal]
```

---

## 7. Darian, Treinamento de Armas

**Mudanças:** conversa imersiva no lugar do texto de catálogo; asset do Darian (hoje é o asset genérico `menu`); botões pela regra par/ímpar; família já aprendida **sai da lista** e Darian comenta; diálogo especial quando tiver todas; detalhe mostra as armas da família; Custo com 🪙; botão `📜 Adquirir Proficiência` igual em todas as famílias (hoje varia: ⚔️, 🛡️, 🥋).

### 7.1 Lista (nenhuma família aprendida)

```
[asset: Darian]

⚔️ **Treinamento de Armas**

*Darian caminha entre os suportes e passa a mão por cabos gastos, lâminas lascadas e cordas de arco ainda tensas. Cada arma ali já salvou alguém, e já deixou alguém cair.*

— Cada arma pede um corpo diferente. Escolha a que quer aprender e eu mostro onde a sua mão erra.
```

```
[🗡️ Espadas] [🔪 Lâminas]
[🔨 Contundentes] [🪓 Machados]
[⚔️ Hastes] [🏹 Arcos]
[🏹 Bestas] [🔮 Focos Arcanos]
[↩️ Retornar]
[🏠 Menu Principal]
```

Só aparecem as famílias que a Classe pode aprender (como hoje). Com 8 famílias, ficam 4 linhas de 2; com número ímpar, um abaixo do outro.

### 7.2 Lista (algumas já aprendidas)

```
⚔️ **Treinamento de Armas**

*Darian observa você segurar uma das armas do suporte e assente uma vez, sem sorrir.*

— Espadas e Arcos você já segura do jeito certo. Não vou gastar seu tempo com o que já aprendeu. Vamos ao que ainda falta.

📜 **Proficiências** · `Espadas, Arcos`
```

```
[🔪 Lâminas] [🔨 Contundentes]
[🪓 Machados] [⚔️ Hastes]
[🏹 Bestas] [🔮 Focos Arcanos]
[↩️ Retornar]
[🏠 Menu Principal]
```

Sobraram 6 (par), então ficam em pares; se sobrassem 5, ficariam um abaixo do outro. A fala cita as famílias aprendidas pelo nome (o jogo monta "Espadas", "Espadas e Arcos" ou "Espadas, Arcos e Bestas").

### 7.3 Lista (todas aprendidas)

```
⚔️ **Treinamento de Armas**

*Darian pega uma lâmina do suporte e a estende para você pelo cabo. Desta vez não corrige nada: só observa a sua mão fechar em volta dela.*

— Não tenho mais nada para lhe ensinar com o aço. O resto quem ensina é a estrada. Volte inteiro, e de vez em quando venha me mostrar que não esqueceu.

📜 **Proficiências** · `Dominadas`
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

### 7.4 Detalhe da família (ainda não aprendida)

```
[asset: Darian]

🗡️ **Espadas**

*Darian pousa duas lâminas sobre a bancada e passa os dedos pelo fio, examinando o equilíbrio antes de olhar para você.*

— Espada não perdoa mão indecisa. Se vai aprender a usá-la, primeiro aprenda a controlar onde termina cada golpe.

⚔️ **Armas** · `Espada, Espada de Guerra`
🪙 **Custo** · `2.000 Coroas`
```

```
[📜 Adquirir Proficiência]
[↩️ Retornar]
[🏠 Menu Principal]
```

`⚔️ Armas` lista só as armas da família que a Classe usa (como a regra já define). Ex.: Espadas tem a Espada (1 mão) e a Espada de Guerra (2 mãos). Sentinela vê as duas; Errante, Vigia, Tecelão e Luminar veem só `Espada`.

Cena de cada família (1 base; Espadas fica como está hoje):

- **Lâminas:** *Darian gira uma adaga entre os dedos sem olhar para ela e a crava na bancada, a um palmo da sua mão.* — Lâmina curta não ganha luta pela força. Ganha porque chega antes. Se for lento, ela não serve para nada.
- **Contundentes:** *Darian ergue uma maça pesada e deixa a cabeça de ferro cair sobre um escudo velho. O estrondo ecoa pelo pátio.* — Contra armadura, fio não adianta. Isto aqui não corta: quebra. Aprenda a deixar o peso trabalhar por você.
- **Machados:** *Darian apoia um machado no ombro e mostra a lasca no fio, larga como um dedo.*
  — Machado não pede delicadeza, pede compromisso. Depois que o golpe começa, não tem volta. Garanta que vale a pena.
- **Hastes:** *Darian segura uma lança pelo meio e varre o chão diante de você, sem deixar você dar um passo.* — Quem segura a haste decide a distância da luta. Mantenha o inimigo onde ele não alcança, e ele nunca vai alcançar.
- **Arcos:** *Darian tensiona a corda de um arco até o rosto, segura, e solta sem flecha. O estalo seco corta o pátio.* — O arco é paciência. Respire, espere o vento, e só solte quando tiver certeza. Flecha perdida não volta.
- **Bestas:** *Darian arma uma besta com a manivela, devagar, e a deixa apontada para o chão.* — A besta faz o trabalho pesado antes da luta. Seu trabalho é escolher o tiro, porque recarregar custa caro no meio do combate.
- **Focos Arcanos:** *Darian empurra um cajado na sua direção com a ponta da bota, como quem prefere não tocar.* — Disso eu não entendo a parte que brilha. Mas entendo de postura: quem canaliza de guarda aberta não termina o encanto.
- **Escudos:** *Darian bate com o punho no centro de um escudo de madeira reforçada e o empurra contra o seu peito.* — Escudo não é parede. É braço. Aprenda a movê-lo antes do golpe, e não depois.

### 7.5 Treinamento de Escudos

Mesmo molde do 7.4, com título `🛡️ **Treinamento de Escudos**`, `🛡️ **Armas** · \`Escudo\`` e `📜 Adquirir Proficiência`. Quando já aprendido:

```
🛡️ **Treinamento de Escudos**

*Darian empurra o escudo contra o seu braço e você o ergue sem pensar, no ângulo certo.*

— Esse você já leva como parte do corpo. Não tenho o que corrigir.

📜 **Proficiência** · `Dominada`
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

---

## 8. Darian, Treinamento de Armaduras

**Mudanças:** botões pela regra par/ímpar (4 = 2x2; com 3 sobrando, um abaixo do outro); asset do Darian; categoria aprendida sai da lista e Darian comenta; diálogo especial com todas; detalhe mostra as peças e o bônus por peça; botão `📜 Adquirir Proficiência` padronizado.

### 8.1 Lista

```
[asset: Darian]

🥋 **Treinamento de Armaduras**

*Darian atravessa a oficina entre couro, placas e peças ainda marcadas pela estrada. Ele ergue uma das proteções e pesa o material nas mãos antes de devolvê-la ao suporte.*

— Armadura não existe para deixar você bonito. Existe para garantir que o golpe que deveria derrubar você não seja o último.
```

```
[👘 Vestes] [🥋 Leve]
[🦺 Média] [⛑️ Pesada]
[↩️ Retornar]
[🏠 Menu Principal]
```

Com alguma aprendida, a fala ganha uma linha e a categoria sai dos botões (como em 7.2):

```
— Leve você já veste sem perder o movimento. Não vou repetir essa lição.

📜 **Proficiências** · `Leve`
```

Com todas aprendidas:

```
🥋 **Treinamento de Armaduras**

*Darian observa você ajustar as correias de uma placa sem precisar de ajuda e cruza os braços.*

— Do linho ao aço, você já sabe o peso de cada um. O que falta agora é escolher o que vestir a cada estrada, e isso nenhum mestre decide por você.

📜 **Proficiências** · `Dominadas`
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

### 8.2 Detalhe (ex.: Leve)

```
[asset: Darian]

🥋 **Leve**

*Darian segura a peça de Armadura Leve diante de você e aponta para as correias e articulações.*

— Você ainda não aprendeu a lutar dentro dela. Antes de vestir uma armadura, precisa entender como ela acompanha seus movimentos, e onde começa a atrapalhá-los.

🧩 **Peças** · `Cabeça, Torso, Mãos e Pés`
⚡️ **Esquiva** · `+0,75% por peça`
💢 **Bloqueio** · `+0,25% por peça`
🪙 **Custo** · `1.000 Coroas`
```

```
[📜 Adquirir Proficiência]
[↩️ Retornar]
[🏠 Menu Principal]
```

Bônus por peça (números da spec Classes de Armadura v1.0.0, já no jogo; linha com 0 não aparece):

| Categoria | Esquiva | Bloqueio | Custo |
|---|---|---|---|
| 👘 Vestes | +1% por peça | — | 500 Coroas |
| 🥋 Leve | +0,75% por peça | +0,25% por peça | 1.000 Coroas |
| 🦺 Média | +0,5% por peça | +0,5% por peça | 4.000 Coroas |
| ⛑️ Pesada | — | +1% por peça | 10.000 Coroas |

As cenas de "ainda não aprendeu" de cada categoria continuam as de hoje (já são próprias de cada uma). As cenas de "já domina" saem, porque a categoria aprendida não abre mais detalhe.

---

## 9. Thorin

### 9.1 Thorin (quem já tem Ofícios)

**Mudanças:** fala nova; Principal e Secundário lado a lado (2 = par); Trocar Ofícios embaixo; Retornar e Menu Principal um abaixo do outro (hoje lado a lado).

```
[asset: Thorin]

**⚒️ Thorin, o Mestre dos Ofícios**

*Thorin não para o martelo quando você entra. Termina o golpe, confere a peça contra a luz do braseiro e só então a deixa esfriar na bancada.*

— Mãos que já aprenderam um ofício nunca mais ficam paradas. Escolha em que bancada vai trabalhar hoje.
```

```
[⚒️ Ferreiro] [⚙️ Artífice]
[🔄 Trocar Ofícios]
[↩️ Retornar]
[🏠 Menu Principal]
```

Os dois primeiros são o Principal e o Secundário do personagem, nessa ordem.

### 9.2 Tela de cada Ofício (molde como Forja)

**Mudanças:** hoje esta tela repete a apresentação longa e só mostra o Nível. Passa a ser: Título > narração curta > Nível com a barra de XP padrão > botões.

```
[asset: Forja]

⚒️ **Ferreiro**

*O metal espera na bigorna, ainda escuro. O fole sopra, a brasa responde, e o martelo pesa certo na sua mão.*

📈 **Nível** · `Nv. 12`
✨ **XP** · `1.436/4.800`
🟦🟦🟦⬜⬜⬜⬜⬜⬜⬜
```

```
[🛠️ Criar] [⚒️ Aprimorar]
[🎲 Rerrolar] [🔧 Desmontar]
[↩️ Retornar]
[🏠 Menu Principal]
```

No nível máximo da posição, a linha de XP mostra `✨ **XP** · \`Máximo\`` e a barra fica cheia.

Botões de cada Ofício (**só molde**; a regra de quem faz o quê entra na Fase E2):

| Ofício | Botões |
|---|---|
| ⚒️ Ferreiro | 🛠️ Criar · ⚒️ Aprimorar · 🎲 Rerrolar · 🔧 Desmontar |
| 🧵 Curteiro | 🛠️ Criar · ⚒️ Aprimorar · 🎲 Rerrolar · 🔧 Desmontar |
| ⚙️ Artífice | 🛠️ Criar · 🔮 Runas · ✨ Encantamentos |
| ⚗️ Alquimista | 🛠️ Criar |
| 💎 Joalheiro | 🛠️ Criar |

Narração curta de cada Ofício (1 base):

- **⚒️ Ferreiro:** *O metal espera na bigorna, ainda escuro. O fole sopra, a brasa responde, e o martelo pesa certo na sua mão.*
- **⚙️ Artífice:** *Sob a lente, as runas parecem maiores do que são. Um traço fora do lugar muda tudo, e a sua mão já sabe ficar parada.*
- **⚗️ Alquimista:** *Os frascos tilintam quando você puxa o banco. O cheiro de ervas e de coisas mais estranhas sobe da bancada, e cada medida pede atenção.*
- **🧵 Curteiro:** *O couro cede devagar sob os seus dedos. A agulha atravessa a peça com um estalo seco, e a costura segue firme, ponto a ponto.*
- **💎 Joalheiro:** *A pedra gira entre a pinça e a luz até mostrar o defeito escondido. Um corte errado e ela vira pó; um corte certo e ela guarda a luz para sempre.*

Asset: Ferreiro e Curteiro usam o asset da Forja (`menu_forja`); os outros, o retrato de Thorin (não há asset próprio de bancada).

---

## 10. Trocar Ofícios

**Mudanças:** fala de Thorin sem conceito de jogo; cada Ofício com a barra de XP padrão; o risco de perder progresso vira um aviso `⚠️` (fora da fala); Alterar Principal e Alterar Secundário lado a lado.

### 10.1 Trocar Ofícios

```
[asset: Thorin]

🔄 **Trocar Ofícios**

*Thorin afasta as ferramentas de uma das bancadas e limpa o tampo com a manga, abrindo espaço.*

— Toda mão pode mudar de rumo. Mas o que se aprende na bancada principal não cabe inteiro na outra. Pense no que quer dominar, e no que aceita deixar pela metade.

⚒️ **Ferreiro** · `Principal`
📈 **Nível** · `Nv. 22`
✨ **XP** · `1.436/4.800`
🟦🟦🟦⬜⬜⬜⬜⬜⬜⬜

⚙️ **Artífice** · `Secundário`
📈 **Nível** · `Nv. 9`
✨ **XP** · `310/1.200`
🟦🟦⬜⬜⬜⬜⬜⬜⬜⬜

⚠️ O Ofício Secundário vai no máximo até o Nv. 15; níveis acima disso se perdem na troca.
```

```
[🔄 Alterar Principal] [🔄 Alterar Secundário]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 10.2 Alterar Principal / Alterar Secundário

Grade 2x2 mantida (como você aprovou). Fala nova, sem "Principal" nem "Secundário" na boca de Thorin.

```
🔄 **Alterar Principal**

*Thorin percorre as bancadas com o olhar, uma por uma, e para diante de você.*

— Então quer outro ofício à frente de todos. Diga qual deles vai ocupar suas mãos de verdade daqui em diante.
```

```
[⚙️ Artífice] [⚗️ Alquimista]
[🧵 Curteiro] [💎 Joalheiro]
[↩️ Retornar]
[🏠 Menu Principal]
```

```
🔄 **Alterar Secundário**

*Thorin bate os dedos na bancada menor, a que fica ao lado da principal.*

— Uma segunda arte, para quando a primeira não bastar. Escolha qual vai ficar ao alcance da mão.
```

```
[⚒️ Ferreiro] [⚗️ Alquimista]
[🧵 Curteiro] [💎 Joalheiro]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 10.3 Confirmar troca (substituir)

```
🔄 **Confirmar Troca**

*Thorin passa o dedo pela ferramenta do ofício antigo, como quem se despede de uma velha conhecida.*

— Largar um ofício é largar o que suas mãos sabiam dele. Tem certeza?

⚒️ **Ofício Atual** · `Ferreiro · Nv. 22`
⚗️ **Novo Principal** · `Alquimista · Nv. 1`
🪙 **Custo** · `2.000 Coroas`

⚠️ O progresso do Ferreiro será perdido.
```

```
[✅ Confirmar]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 10.4 Confirmar troca de posições

```
🔄 **Trocar Posições**

*Thorin troca as duas bancadas de lugar com um empurrão firme, e as ferramentas tilintam.*

— O que estava à frente vai para o lado, e o que estava ao lado vem para a frente.

⚙️ **Artífice** · `Nv. 9 → Principal`
⚒️ **Ferreiro** · `Nv. 22 → Nv. 15`
🪙 **Custo** · `2.000 Coroas`

⚠️ O Ferreiro perde os níveis acima do Nv. 15.
```

```
[✅ Confirmar]
[↩️ Retornar]
[🏠 Menu Principal]
```

O aviso só aparece quando há perda. `❌ Cancelar` sai (era o mesmo que `↩️ Retornar`).

---

## 11. Sila, a Alquimista

**Mudança:** narração como se as prateleiras já estivessem cheias. A loja ainda não existe, então a tela não ganha botão de compra.

```
[asset: Sila]

**🧪 Sila, a Alquimista**

*Sila confere o rótulo de um frasco contra a luz da lamparina e o devolve à prateleira, entre dezenas de outros. Poções vermelhas, tinturas turvas e pós de cor estranha se alinham do chão ao teto, e o cheiro de ervas secas toma o abrigo inteiro.*

— Cada frasco aqui tem um nome e um preço. Diga onde dói, ou o que pretende enfrentar, e eu digo qual deles volta para casa com você.

*Ela limpa as mãos no avental e espera, sem pressa, como quem sabe que ninguém sai da estrada ileso.*

— Remédio errado mata mais que a ferida. Por isso, aqui, quem escolhe sou eu.
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

---

## 12. Vael, Provações de Classe

**Mudanças:** o botão do Vael vira `🎖️ Provações de Classe`; a tela tem esse título e explica como funciona; botões com emoji; `🏠 Menu Principal`.

### 12.1 Vael

```
[asset: Vael]

**🎖️ Vael, o Veterano**

(narração e fala atuais, sem mudança)
```

```
[🎖️ Provações de Classe]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 12.2 Provações de Classe

```
[asset: Vael]

🎖️ **Provações de Classe**

*Vael traça um círculo na terra batida com a ponta do bastão e fica do lado de fora dele.*

— Dentro do círculo, você enfrenta ecos: lembranças de luta que testam o que a sua classe deveria saber fazer. São três etapas. Cair numa não apaga as que você venceu. Passe pelas três, e eu lhe mostro os dois caminhos que a sua classe pode seguir.

📜 **Etapas** · `3`
🔓 **Requisito** · `Nv. 10`
```

Linha de estado e botão, conforme o caso:

| Caso | Linha | Botão |
|---|---|---|
| Disponível | `✨ **Provação** · \`Disponível\`` | `⚔️ Iniciar Provação` |
| Em andamento | `🔄 **Provação** · \`Etapa II/III\`` | `⚔️ Retomar Provação` |
| Abaixo do Nv. 10 | `🔒 **Provação** · \`Nv. 10\`` | — |
| Outra atividade aberta | `⚠️ Conclua a atividade em andamento para começar a Provação.` | — |
| Concluída, sem Caminho | `✅ **Provação** · \`Concluída\`` | `🎭 Escolher Caminho` |

```
[⚔️ Iniciar Provação]
[↩️ Retornar]
[🏠 Menu Principal]
```

Com o Caminho já escolhido, a tela do Caminho não muda nesta fase (é do Personagem).

---

## 13. Mapa

**Mudanças:** narração nova do Mapa e das Terras do Ocaso; `🏠 Menu Principal`.

```
[asset: mapa da Região atual]

🗺️ **Mapa**

*O mapa é um couro gasto, dobrado tantas vezes que as linhas quase somem nas dobras. Cada região que você alcança ganha um traço novo a carvão; o resto ainda é mancha e boato. Toque num nome, e a estrada até ele se abre diante de você.*
```

```
[🌘 Terras do Ocaso]
[...outras Regiões conhecidas]
[↩️ Retornar]
[🏠 Menu Principal]
```

```
🌘 **Terras do Ocaso**

*Fuligem no céu, pedra escurecida no chão e árvores que queimaram de pé. Entre trilhas antigas e ruínas que se recusam a cair, o Refúgio do Ocaso ainda mantém o fogo aceso, o último lugar seguro antes das terras que ninguém mapeou direito.*
```

---

## 14. Perguntas para você

1. **Variantes antigas do Desbravar e da Derrota.** Hoje há 2 narrações extras por monstro (`road_narrative_variants.py`) e 3 de Derrota, todas no estilo antigo (com `Em {local},` e palavras coladas). Proposta: até a Fase D, o jogo mostra **só a versão base nova**; na Fase D entram as 3 variantes novas. Ok? 2. **Telas dos Ofícios.** Proposta para a implementação da C2: a tela de cada Ofício já fica no molde novo (título, narração curta, barra de XP e `🛠️ Criar`, que abre as Receitas como hoje). Os botões da Forja (Aprimorar, Rerrolar, Desmontar, Runas, Encantamentos) só entram na Fase E2. Ok? 3. **Botões de cada Ofício** (tabela do 9.2): a divisão está boa para a Fase E2 usar como base? 4. **Asset de Masmorras:** quando criar, use `assets/menu/menu_masmorras.v01.png` (ou me diga o nome).

---

## 15. Ajustes finais aprovados (2026-12-04)

Valem sobre as seções 6 a 8 quando houver diferença.

- **Darian:** os 3 botões (`⚔️ Treinamento de Armas`, `🥋 Treinamento de Armaduras`, `🛡️ Treinamento de Escudos`) aparecem para todas as Classes; quem não pode usar escudo recebe a recusa de Darian na tela de Escudos.
- **Lista de Armas e de Armaduras:** sempre todas as famílias (8, em pares) e categorias (4, em 2x2). A lista mostra só a apresentação de Darian, sem a linha `📜 Proficiências`; com tudo aprendido, só o diálogo especial.
- **Família ou categoria já aprendida (ao clicar):** *Darian observa você segurar uma das armas do suporte e assente uma vez, sem sorrir.* — {Família} você já segura do jeito certo. Não vou gastar seu tempo com o que já aprendeu. Vamos ao que ainda falta. Linha `📜 **Proficiência** · \`Dominada\``. Armaduras no mesmo molde: *Darian observa você ajustar as correias de uma das peças e assente uma vez, sem sorrir.* — {Categoria} você já usa sem perder o movimento. Não vou gastar seu tempo com o que já aprendeu. Vamos ao que ainda falta.
- **Família que a Classe não pode aprender (ao clicar):** Darian recusa com um motivo (1 cena por família e para Escudos); sem Custo e sem botão de compra.
- **Armas:** nomes ligados por "e" (`Espada e Espada de Guerra`).
- **Detalhe da armadura:** sem a linha de Peças; bônus sem "por peça" (`⚡️ **Esquiva** · \`+0,75%\``).

---

## Apêndice A: narrações dos monstros (1 base cada)

Nenhuma começa com `Em {local},`. Onde aparece, `{local}` fica no meio da frase.

### Terras do Ocaso

- 🐺 **Cão Cinéreo:** *Um rosnado grave sobe da fuligem antes que você veja de onde vem. Das cinzas de {local} sai um cão de pelo cinza, costelas marcando a pele e focinho sujo de brasa. Ele não corre: fareja o ar devagar, como quem reconhece um cheiro antigo e já decidiu o que fazer com ele.*
- 🐦 **Corvo de Fuligem:** *Um corvo de penas acinzentadas pousa a poucos passos e inclina a cabeça. Ele observa você com um olho só, sem pressa, como quem calcula o peso da sua mochila e quanto tempo você ainda aguenta de pé.*
- 🐺 **Alfa Cinéreo:** *O bando inteiro se cala ao mesmo tempo. Da fumaça que cobre {local} sai um cão maior que os outros, com cicatrizes brancas cruzando o focinho. Ele para no meio do caminho sem rosnar: já sabe como isso termina.*
- 🧍 **Peregrino Calcinado:** *Um homem de pele queimada arrasta o cajado pela cinza, murmurando uma prece rouca. Ele não olha para você. Reza como se você fosse parte de um castigo que ele viu chegar há muito tempo.*
- 🕷️ **Aranha de Cinza:** *Um fio cinzento cruza o caminho e balança no vento. Depois descem as patas finas, uma a uma, medindo em silêncio o espaço entre você e a saída.*
- 🦌 **Cervo Escoriado:** *Entre as raízes, a pelagem de um cervo aparece coberta de cortes e sangue seco. Ele não foge. Baixa a cabeça e mostra os chifres, como quem já lutou demais hoje para recuar agora.*
- 🦴 **Carniçal de Fuligem:** *Um corpo quase sem pelos se arrasta pela cinza, deixando um rastro de pó. O pescoço estala quando a cabeça se ergue, devagar, e as narinas se abrem na sua direção.*
- 🦋 **Mariposa de Brasa:** *Uma mariposa pousa à sua frente, e as asas pulsam como brasa soprada. A cada batida, fagulhas caem sobre {local} e morrem na cinza antes de tocar o chão.*
- 🗿 **Vigia Rachado:** *Uma estátua de pedra se move com um rangido longo. Poeira escorre das fendas do corpo enquanto a cabeça gira na sua direção, como se esperasse por você desde antes de existir estrada.*
- 🕯️ **Custódio Sem Rosto:** *Um capuz se volta para você, e não há rosto por trás dele. O guardião não respira nem faz som; apenas fecha o caminho e ergue a mão, como um último aviso.*
- 🕯️ **Custódio do Poente:** *A luz do fim de tarde escorre pela armadura de um guardião alto, que avança contra o sol como se o poente fosse seu inimigo. A cada passo, as placas soltam um clarão vermelho. Ele firma a lança no chão, e você entende que não há passagem sem luta.*
- 🕷️ **Viúva da Fuligem:** *Um fio cinzento pende diante do seu rosto, balançando devagar. Na ponta dele, uma aranha de patas finas gira o corpo para você, paciente, como quem sabe que a teia já está pronta.*

### Vales dos Enforcados

- 🐦 **Gralha do Vale:** *Um grasnado agudo corta a névoa. Uma gralha de penas úmidas desce até um galho baixo e acompanha cada gesto seu com o bico entreaberto.*
- 🐺 **Lobo Musgoso:** *Um lobo se ergue entre as raízes de {local}, e o musgo escorre do pelo a cada passo. Ele fixa os olhos em você sem pressa, como um caçador que cresceu junto com a mata.*
- 🧍 **Peregrino Enredado:** *Um peregrino se debate contra os cipós e, mesmo preso, avança na sua direção, arrastando o corpo pela trilha. Cada passo é uma luta, mas o olhar não se desvia do seu.*
- 🕷️ **Aranha de Cipó:** *Uma aranha se solta de uma trepadeira e cai no caminho, as patas verdes abertas como uma armadilha. Ela se firma no chão e fica imóvel, esperando.*
- 🦌 **Cervo do Nó:** *Os cipós se movem sem vento. Da mata sai um cervo de galhada entrelaçada e cheia de nós, arrastando trepadeiras atrás de si, de cabeça baixa.*
- 🌿 **Nó-Feroz:** *A trilha parece se enrolar sobre si mesma, e cada nó da vegetação aperta o caminho um pouco mais. No centro, a criatura se ergue, tensa como corda prestes a arrebentar, e os nós estalam a cada movimento dela.*
- 🪵 **Casca Errante:** *Um tronco range e se endireita no meio do caminho, como se tivesse decidido andar. A madeira estala a cada passo, e cada nó da casca parece um olho antigo fixo em você.*
- 🪱 **Sanguessuga de Turfa:** *Uma massa escura sai da lama com um estalo molhado e se vira para você. A boca redonda se abre, cheia de dentes miúdos, e o corpo se estica na sua direção.*
- 🕷️ **Viúva dos Cipós:** *Uma aranha desce por um fio verde e para diante de você, balançando no ar com as patas longas e curvas. Ela não se apressa: a teia inteira é dela, e cada vibração denuncia onde você está.*
- 🦋 **Mariposa do Breu Verde:** *Uma mariposa de asas escuras bate devagar contra um tronco, envolta num brilho esverdeado. O ar fica pesado, com cheiro doce de resina.*
- 🪓 **Carrasco de Casca:** *Um golpe seco ecoa pela mata. Da sombra de um tronco sai uma figura de carapaça rachada, que range a cada movimento. Ela para à sua frente, ombros tensos, e o silêncio que vem depois é pior que qualquer grito.*
- 🗿 **Vigia Enraizado:** *Um braço de pedra se ergue no centro do claustro, e as raízes do chão estalam em volta. A estátua desperta devagar e fecha a passagem, com a calma de quem nunca precisou correr.*

### Planícies de Nareth

- 🦅 **Abutre de Marco:** *Um abutre pousa sobre o marco de pedra e abre as asas devagar, medindo você de cima a baixo. Ele não tem pressa. A estrada sempre traz alguém que cai.*
- 🚶 **Errante das Valas:** *Uma figura encharcada sobe do canal, pingando água suja. Ela para no caminho e ergue o rosto como quem reconhece você de algum lugar. Ou de algum afogamento.*
- 🐺 **Galgo do Meridiano:** *Uma sombra veloz corta o campo em linha reta e para de repente, a poucos passos, levantando poeira. É um galgo magro, de músculos tensos, à espera do seu primeiro movimento.*
- 🐺 **Alfa do Horizonte:** *Uma silhueta pálida se destaca contra o céu, no alto da colina. Ela desce sem pressa, e cada passo afunda no capim, como se o campo inteiro reconhecesse quem comanda esta caçada.*
- 🪲 **Escaravelho de Canal:** *Uma carapaça molhada sobe pela margem, brilhando sob a luz fraca. O besouro mede você com as antenas e firma as patas dianteiras, pronto para investir.*
- 🦌 **Cervo do Horizonte:** *Um cervo cruza o campo quase sem peso, e o contorno some contra o céu. Quando você o encontra de novo, ele já está parado diante de você, como se nunca tivesse saído dali.*
- 🐍 **Serpe das Campinas:** *A grama alta se abre em linha reta. Uma serpe longa desliza entre os caules, a cabeça sempre baixa, rente ao chão, sem fazer nenhum ruído.*
- 🐍 **Serpe do Eixo:** *A serpe avança sem uma curva, como se o caminho inteiro tivesse sido traçado para ela. Para a poucos passos de você, a língua corta o ar, e o silêncio pesa como chumbo.*
- 🐴 **Casco Invertido:** *Cascos batem no chão, e o animal avança de lado, com a cabeça virada para trás. É um trote que não deveria existir, como se o corpo tivesse sido montado ao contrário.*
- 🦋 **Mariposa do Eixo:** *A mariposa traça círculos cada vez mais fechados ao seu redor, como se desenhasse no ar uma marca que só ela sabe ler. O zumbido chega mais perto a cada volta.*
- 🗿 **Vigia do Meridiano:** *Uma figura de pedra gira o corpo com um rangido longo e passa a mirar você. Atrás dela, a linha do horizonte de {local} parece feita para emoldurar o seu fim.*
- 🕯️ **Custódio Invertido:** *Uma figura caminha de costas na sua direção, balançando uma lanterna apagada. Os passos são firmes, sem hesitação, e ela só para quando a própria sombra cobre os seus pés.*

### Várzeas Carmesins

- 🐺 **Cão de Salmoura:** *Um latido rouco atravessa a várzea. Da lama surge um cão encharcado, dentes manchados de sal e pelo colado ao corpo, e ele vem direto, sem hesitar.*
- 🏺 **Portador Rubro:** *O cheiro de ferro chega antes dele, denso e doce. Um homem de mãos tingidas de vermelho aperta um recipiente contra o peito e avança, pingando a cada passo.*
- 🦩 **Garça Ferruginosa:** *Uma garça pousa nos juncos com o bico longo e enferrujado apontado para você. As penas rangem ao vento. Ela fica imóvel, como uma lança à espera da hora certa.*
- 🐺 **Alfa de Salmoura:** *A água da várzea se agita, e um animal enorme se ergue com o pelo encharcado de sal e lama. Ele sacode o corpo devagar, espalhando gotas que ardem nos olhos, e rosna baixo sem desviar o olhar.*
- 🕷️ **Aranha de Junco:** *Os juncos se abrem sem ruído. Entre os caules, uma aranha de patas longas espera, quieta, quase transparente contra o verde do pântano.*
- 🦌 **Cervo Ferrugem:** *Entre os juncos de {local}, um cervo ergue a cabeça devagar. A pelagem range como metal velho, e a galhada pinga ferrugem sobre a água parada.*
- 🌱 **Enxerto de Horto:** *As mudas se agitam nos canteiros, e uma massa de raízes se levanta do chão. Os galhos se esticam na sua direção, devagar, como braços que aprenderam a andar há pouco.*
- 🪱 **Lampreia de Várzea:** *Algo se ergue da água turva: uma boca redonda, cheia de dentes miúdos, que se abre e se fecha devagar. Ela procura o calor da sua pele.*
- 🕷️ **Viúva Rubra:** *Uma pata afasta as folhas com cuidado, e um abdômen vermelho-vivo surge na sombra. A aranha se ergue em alerta, cada pelo do corpo vibrando de vontade de atacar.*
- 🦋 **Mariposa de Soro:** *Uma mariposa paira sobre a poça, e gotas pálidas escorrem das asas finas. Onde tocam o chão, deixam um rastro claro que cheira a sal e a algo azedo.*
- 🩸 **Coletor Hemático:** *Entre os tubos da várzea, uma figura de vestes manchadas para junto aos recipientes e vira o rosto. As mãos guardam o vermelho seco de muitas coletas. O olhar pousa em você com a calma de quem já escolheu a próxima amostra.*
- 🗿 **Vigia Hemaris:** *Um guardião de pedra se solta da parede, com marcas de sangue seco escorrendo pelo corpo. Ele dá um passo à frente, e o estalo ecoa longe.*

### Altos Cinéreos

- 🦅 **Abutre da Fuligem:** *Um abutre pousa na escarpa e sacode as asas cobertas de cinza. A nuvem que se levanta engole a trilha, e quando ela baixa, ele ainda está olhando para você.*
- 🐺 **Lobo de Escarpa:** *Um lobo desce pelas pedras soltas de {local} sem tirar os olhos de você. O pelo cinza se confunde com a poeira, e cada passo é firme, de quem conhece cada pedra do caminho.*
- 🪲 **Escaravelho de Basalto:** *Uma carapaça negra estala entre as pedras. O escaravelho avança, e cada passo soa como uma batida de martelo, dura e compassada.*
- 🐏 **Carneiro do Peso:** *Um carneiro baixa a cabeça pesada e crava as patas na encosta. O pelo cinzento parece feito de pedra, e os olhos fixos em você têm uma calma que não é de paz.*
- 🦎 **Lagarto de Escória:** *Um lagarto se ergue das pedras mornas, soltando fagulhas de resíduo a cada movimento. A pele coberta de escória raspa a rocha. Ele conhece o calor muito antes de você.*
- ⛓️ **Quebra-Cabos:** *Correntes rangem entre os cabos de ferro. A criatura surge arrastando elos soltos, e o metal geme sob o peso dela a cada passo.*
- 🦇 **Morcego de Chaminé:** *Um morcego cai da fumaça, batendo asas sujas de fuligem. O guincho agudo ecoa nas pedras, e ele mergulha na direção do seu rosto.*
- 🪨 **Carcaça Mineral:** *Entre os escombros, algo se levanta com um estalo de pedra. Placas de rocha se ajeitam sobre o corpo da carcaça, e cada passo dela faz o chão tremer.*
- 🗿 **Vigia de Carga:** *Uma figura ergue os olhos dos fardos e se vira, devagar, para você. Tem a postura de quem passou horas de guarda e não tem paciência para visitas.*
- 🪨 **Quebra-Escarpas:** *Duas pedras se chocam, e o estrondo faz a encosta tremer. A criatura se ergue entre os rolamentos, com braços de rocha que se fecham como um torno, e avança abrindo caminho.*
- 👹 **Devorador de Escória:** *Os rejeitos do monte começam a se mover sozinhos. Uma massa enorme de metal e pedra se levanta do lixo, pingando resíduo das mandíbulas, e a escarpa inteira se cala. Ela não tem pressa: tudo que cai ali acaba devorado.*
- 🦺 **Supervisor de Carga:** *Um bastão de ferro bate na palma da mão a cada passo, num ritmo que parece cobrar cada movimento seu. A figura se aproxima com a postura de quem já anotou tudo no livro de carga, inclusive você.*

### Confins do Véu

- 🐺 **Cão de Névoa:** *Um cão se desenha aos poucos na névoa, e só os olhos acesos denunciam o corpo. Cada passo parece levá-lo para longe. Ainda assim, ele está ao seu lado.*
- 🐦 **Gralha de Duas Sombras:** *Uma gralha grasna, e as duas sombras dela no chão se movem cada uma por conta própria. A ave pousa entre elas e encara você com olhos que não obedecem à luz.*
- 🚶 **Andarilho Repetido:** *Ele surge de novo, com o mesmo passo, na mesma curva do caminho. O corpo é idêntico ao de antes. Ainda assim, nunca esteve tão perto.*
- 🕷️ **Aranha de Limiar:** *Fios brilham na fronteira entre a trilha e a névoa. A aranha se firma no meio deles, quieta e atenta, medindo o limite entre os dois lados.*
- 🦌 **Cervo de Passo Duplo:** *Um cervo caminha, e cada pegada aparece duas vezes, uma atrás da outra. Ele se move em dois tempos, como se pisasse em dois lugares ao mesmo tempo.*
- 🪵 **Casca de Reflexo:** *A imagem chega antes do corpo: na poça, o reflexo de uma casca de madeira se mexe. Só depois a madeira de verdade se levanta, devagar, ao seu lado.*
- 🪱 **Sanguessuga Pálida:** *Um rastro claro surge na terra molhada. A sanguessuga se arrasta na sua direção, o corpo mole se contraindo a cada avanço, sem nenhuma pressa.*
- 🦋 **Mariposa sem Horizonte:** *Uma mariposa voa em círculos que não parecem ter fim. À volta dela, o ar perde o limite, e de repente o voo muda de rumo: vem na sua direção.*
- 🗿 **Vigia Desfasado:** *A figura aparece diante de você e, no mesmo instante, atrás de você. Dois pares de olhos vazios se fixam no seu corpo, e o caminho parece ter se dobrado em volta de vocês.*
- 🐾 **Predador de Duas Pegadas:** *Um rosnado baixo chega de dois lugares ao mesmo tempo. Marcas duplas surgem na terra, e o predador se mostra, enorme e calmo, como se cada palmo de {local} pertencesse a ele.*
- 🕷️ **Viúva de Intervalo:** *A aranha estica um fio de um instante ao outro e desce por ele, devagar, como se a pausa entre dois momentos fosse uma teia. Cada respiração sua parece alongar o tempo em volta dela.*
- 🕯️ **Custódio Desfasado:** *O guardião avança, e a sombra dele chega um instante depois do corpo. Cada passo ecoa em dois momentos diferentes, como se ele caminhasse em dois dias de uma vez.*
