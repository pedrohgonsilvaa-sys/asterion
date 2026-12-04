# Moldes da Fase C1: Personagem

Versão para aprovação (2026-12-03). Segue o `GUIA_DE_ESTILO.md`. Cada narração tem **1 versão
base**; as 3 variantes ficam para a Fase D.

Como ler:
- `**texto**` = negrito, `*texto*` = itálico, `` `texto` `` = monoespaçado.
- `[Botão]` = um botão. Cada botão fica numa linha, um abaixo do outro.
- Dados de exemplo (nomes, números) são só ilustração; o jogo mostra os dados reais.
- **Mudança** = o que muda em relação ao jogo de hoje.

Regra nova em todas as telas desta fase: os dois últimos botões passam a ser `↩️ Retornar` e
`🏠 Menu Principal`, nessa ordem.

As perguntas que dependem de você estão no fim (seção 11).

---

## 1. Equipamentos

**Mudanças:** 4 posições por página (2 páginas); no máximo 2 atributos por linha; vazio vira
`🚫 Vazio`; botões um abaixo do outro; narração nova.

### 1.1 Página 1

```
[asset: personagem]

🛡️ **Equipamentos**

*Cada peça que você carrega conta um pedaço da estrada: aço lascado, couro curtido pela
fuligem, um amuleto que ainda guarda calor. É isso que fica entre a sua pele e o que espreita
nas cinzas.*

📄 **Página** · `1/2`

✋ **Principal** · ⚪️ Cajado de Freixo
❤️ `+12 HP` · 🗡️ `+9 ATQ`
🎯 `+2% Precisão`

🤚 **Secundária** · 🚫 Vazio

🪖 **Cabeça** · 🔵 Elmo de Fuligem
❤️ `+20 HP` · 🛡️ `+6 DEF`

🥋 **Torso** · ⚪️ Gibão Remendado
❤️ `+30 HP` · 🛡️ `+8 DEF`
💨 `+1 AGI`
```

```
[✋ Principal]
[🤚 Secundária]
[🪖 Cabeça]
[🥋 Torso]
[▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 1.2 Página 2

Mesmo molde, com Mãos 🧤, Pés 🥾, Acessório 💍 e Artefato 🔮.
Botões: `[🧤 Mãos] [🥾 Pés] [💍 Acessório] [🔮 Artefato] [◀️ Anterior] [↩️ Retornar] [🏠 Menu Principal]`
(um abaixo do outro).

Posição travada por arma de 2 mãos:

```
🤚 **Secundária** · 🔒 Bloqueada pela arma de 2 mãos
```

### 1.3 Escolher equipamento (botão de uma posição)

**Mudança:** botões com o nome do item (hoje são números); atributos no máximo 2 por linha.

```
🛡️ **Equipamentos**

*Escolha a peça que vai ocupar esta posição. Só aparece o que cabe nela.*

📄 **Página** · `1/1`

⚪️ **Cajado de Freixo**
❤️ `+12 HP` · 🗡️ `+9 ATQ`
🎯 `+2% Precisão`

🔵 **Cetro de Brasa**
🗡️ `+14 ATQ` · 💥 `+3% Crítico`
```

```
[⚪️ Cajado de Freixo]
[🔵 Cetro de Brasa]
[↩️ Retornar]
[🏠 Menu Principal]
```

Sem nada para equipar:

```
🛡️ **Equipamentos**

*Nenhuma peça da sua bolsa serve nesta posição. Novas peças surgem pela estrada, nas
masmorras e nas mãos de quem forja.*
```

---

## 2. Detalhe do equipamento (ex.: Cajado)

**Mudanças:** descrição nova; atributos colados nas informações, sem linha em branco; Grau,
Raridade, Quantidade, Empunhadura, Proficiência e Vínculo num bloco só; botões um abaixo do
outro.

```
[asset: personagem]

🗡️ **Cajado de Freixo**

*Uma haste de madeira escura, polida pelas mãos de quem veio antes. Na ponta, o veio se
fecha num nó onde a vontade se acumula, e quem sabe escutar sente o cajado responder antes
do gesto.*

❤️ **HP** · `+12`
🗡️ **ATQ** · `+9`
🎯 **Precisão** · `+2%`
✨ **Grau** · `I`
⚪️ **Raridade** · `Comum`
📦 **Quantidade** · `1`
✋ **Empunhadura** · `2 Mãos`
🎓 **Proficiência** · `Cajado`
🔗 **Vínculo** · `Vinculado`

🔷 **Runa** · `Runa da Precisão`
🎯 `+2% Precisão`
```

```
[🔄 Trocar]
[❌ Desequipar]        (só se estiver equipado)
[⭐ Favoritar]         (ou ⭐ Desfavoritar)
[↩️ Retornar]
[🏠 Menu Principal]
```

### 2.1 Descrições novas por tipo de arma

Valem quando o item não tem descrição própria.

| Arma | Descrição base |
|---|---|
| Adaga | Uma lâmina curta, leve o bastante para sumir na manga. Não pede força, pede pressa: o golpe certo chega antes que o outro perceba a distância. *(a de hoje foi aprovada em 2026-11-28; troque só se preferir esta)* |
| Espada | Aço reto, com o peso bem dividido entre o fio e o punho. É a arma de quem encara o inimigo de frente e responde a cada golpe com outro. |
| Machado | Uma lâmina larga presa a um cabo grosso, feita para abrir escudos e costelas. Cada golpe carrega o peso do aço e a vontade de quem não pretende recuar. |
| Martelo | Uma cabeça de ferro maciço que não corta, esmaga. Quando desce, a postura do inimigo cede junto com o osso. |
| Maça | Ferro reforçado com rebites, feito para amassar armaduras por dentro. Mesmo protegido, quem recebe a pancada sente o eco dela nos ossos. |
| Lança | Uma haste longa com ponta de ferro, feita para manter a ameaça a um passo de distância. Quem a empunha escolhe onde a luta começa. |
| Arco | Madeira curvada e corda tensa, silenciosas como a respiração de quem mira. Cada flecha pede calma; a pressa só acerta o vento. |
| Besta | Um mecanismo de trava firme que dispara virotes curtos e pesados. Não exige braço forte, só olho frio e o momento certo de soltar. |
| Cajado | Uma haste de madeira escura, polida pelas mãos de quem veio antes. Na ponta, o veio se fecha num nó onde a vontade se acumula, e quem sabe escutar sente o cajado responder antes do gesto. |
| Chakram | Um aro de aço com o fio voltado para fora, feito para girar no ar e voltar à mão. O corte vem de onde o inimigo não espera. |
| Lâmina Dupla | Duas lâminas presas a um mesmo punho, uma em cada ponta. Exigem ritmo: quem para no meio do movimento abre a própria guarda. |
| Alabarda | Uma haste longa que termina em lâmina de machado e gancho. Mantém o inimigo longe e, quando o alcança, o derruba. |
| Azagaia | Uma lança curta, equilibrada para o arremesso. Voa reta e rápida, e a ferida que deixa costuma ser a primeira de muitas. |
| Cetro | Uma haste curta e ornada, mais antiga que o nome de quem a forjou. Concentra a vontade como uma lente concentra a luz. |
| Orbe | Uma esfera de pedra polida que guarda um brilho fraco por dentro. Responde ao foco de quem a segura e se agita quando a concentração vacila. |
| Escudo | Madeira reforçada com ferro, marcada por golpes que não chegaram ao corpo. É a parede que você carrega quando não há outra. |

### 2.2 Descrições novas por posição (armaduras e acessórios)

| Posição | Descrição base |
|---|---|
| Cabeça | Uma proteção para a cabeça, feita para aguentar a pancada que você não viu chegar. Sob ela, o mundo fica mais estreito e mais seguro. |
| Torso | Uma peça que cobre o peito e as costas, onde os golpes mais pesados procuram abrigo. Pesa nos ombros, mas pesa menos que uma ferida aberta. |
| Mãos | Luvas grossas que firmam a empunhadura e guardam os dedos do fio alheio. Mãos protegidas não tremem quando a luta aperta. |
| Pés | Botas de sola grossa, feitas para estradas de pedra, lama e cinza. Quem tem os pés firmes não cai no primeiro empurrão. |
| Acessório | Um adorno pequeno, quase esquecido entre as roupas. Ainda assim, nos momentos que importam, ele pesa a seu favor. |
| Artefato | Um objeto antigo que guarda uma força própria, morna ao toque. Ninguém sabe ao certo quem o fez, só que ele ainda não terminou o que começou. |

---

## 3. Inventário

**Mudanças:** narração nova; filtro vazio com aviso em negrito e texto próprio de cada
filtro. Os botões de filtro continuam em 2 colunas (grade já aprovada no MD 02).

```
[asset: personagem]

💼 **Inventário**

*Tudo o que você carrega pela estrada: o aço, os frascos, as lascas de coisas mortas. A
bolsa tem fundo, mas não é infinita, e cada espaço ocupado é uma escolha.*

🔎 **Filtro** · `Todos`
🗳️ **Espaço** · `12/40`
📄 **Página** · `1/2`

⚪️ **Cajado de Freixo** · `×1`
❤️‍🩹 **Poção de Cura** · `×3`
🧱 **Ferro de Fuligem** · `×14`
```

```
[⚪️ Cajado de Freixo]
[❤️‍🩹 Poção de Cura]
[🧱 Ferro de Fuligem]
[🛡️ Equipamentos] [🧪 Consumíveis]
[🧱 Materiais] [🔷 Runas]
[📦 Entregas] [🗄️ Armazém]
[▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 3.1 Filtro vazio (um aviso só, em negrito)

| Filtro | Aviso |
|---|---|
| Todos | ⚠️ **Sua bolsa está vazia. O que você encontrar pela estrada aparece aqui.** |
| Equipamentos | ⚠️ **Você não carrega nenhum Equipamento fora do corpo.** |
| Consumíveis | ⚠️ **Você não carrega nenhum Consumível agora.** |
| Materiais | ⚠️ **Você não carrega nenhum Material agora.** |
| Runas | ⚠️ **Você não carrega nenhuma Runa agora.** |

Observação: o guia diz que aviso não leva negrito; aqui sigo o seu pedido da Fase C1 (aviso em
negrito). Se preferir, deixo sem negrito.

---

## 4. Poção de Cura

**Mudanças:** emoji `❤️‍🩹` (aprovado na Fase B) na lista, no detalhe, no Mercado e no combate;
descrição nova; botões um abaixo do outro.

```
[asset: personagem]

❤️‍🩹 **Poção de Cura**

*Um frasco de vidro grosso, selado com cera escura. O líquido é vermelho e espesso, cheira a
ferro e erva amarga; desce queimando e, por um instante, a carne aberta lembra como se
fechar.*

❤️ **Cura** · `22% HP Máximo`
🎯 **Alvo** · `Próprio`
⚔️ **Uso** · `Somente em Combate PvE`
✨ **Grau** · `I`
📦 **Quantidade** · `3`
🧪 **Tipo** · `Consumível · Cura`
```

```
[🗑️ Descartar]
[↩️ Retornar]
[🏠 Menu Principal]
```

---

## 5. Artes

**Mudanças:** narração nova; botões com o nome completo, um abaixo do outro (hoje são
números); `📜 Artes Equipadas:` com `🚫 Vazio`; o detalhe ganha o bloco **Como funciona**.

### 5.1 Lista (página da Classe)

```
[asset: personagem]

🧿 **Artes**

*Uma Arte é um gesto treinado até virar instinto: o corpo lembra antes da cabeça. Você só
consegue manter algumas prontas de cada vez; escolha as que vão com você para a luta.*

📄 **Página** · `1/3`

🛡️ **Artes da Classe** · `Sentinela`

✅ **Golpe de Guarda** · `Nv. 1`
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
[✅ Golpe de Guarda]
[🌀 Quebra-Postura]
[✨ Muralha Breve]
[🔒 Impacto Resoluto]
[🔒 Firmeza]
[🔒 Golpe de Rechaço]
[▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

Páginas 2 e 3: Artes de cada Caminho (ex.: `🏰 Artes do Caminho · Bastião`), mesmo molde.

### 5.2 Detalhe da Arte

O bloco **Como funciona** é montado pelo jogo a partir dos números da Arte, em frase simples.
Assim ele nunca fica desatualizado quando o balanceamento muda.

```
[asset: personagem]

🌀 **Quebra-Postura**

📘 **Como funciona:**
Você golpeia 1 inimigo com 90% do seu ATQ e enfraquece a defesa dele em 10% por 2 turnos.
Depois de usada, a Arte precisa de 3 rodadas para ficar pronta de novo.

⚔️ **Dano** · `90% ATQ`
🌀 **Efeito** · `−10% DEF · 2T`
🎯 **Alvo** · `1 Inimigo`
⏳ **Recarga** · `3 Rodadas`
📑 **Status** · `Desbloqueada`
🔓 **Desbloqueio** · `Nv. 4`
```

```
[1️⃣ Equipar no Espaço 1]
[2️⃣ Equipar no Espaço 2]
[❌ Desequipar do Espaço 3]   (no espaço onde ela já está)
[↩️ Retornar]
[🏠 Menu Principal]
```

Exemplos de frase do **Como funciona**:
- Golpe de Guarda: *Você golpeia 1 inimigo com 110% do seu ATQ. Depois de usada, a Arte
  precisa de 2 rodadas para ficar pronta de novo.*
- Firmeza: *Você firma a guarda e ganha 12% de DEF por 2 turnos. Depois de usada, a Arte
  precisa de 3 rodadas para ficar pronta de novo.*

Arte com descrição própria (hoje só Golpe de Guarda e Corte Veloz) mostra a descrição em
itálico logo abaixo do título, antes do **Como funciona**.

---

## 6. Talentos

**Mudanças:** narração nova; 6 por página (2 faixas de nível); botões com o nome, um abaixo
do outro; botão `🌿 Redistribuição de Talentos`; detalhe reorganizado.

### 6.1 Lista

```
[asset: personagem]

🌳 **Talentos**

*Cada luta deixa alguma coisa no corpo: um reflexo mais rápido, uma pele mais dura, um
hábito que salva a vida. Talentos são essas marcas, e uma vez escolhidos passam a ser parte
de quem você é.*

🌿 **Pontos de Talento** · `1`
📄 **Página** · `1/3`

✅ **Aço Desperto** · `Adquirido`
✨ **Carne de Pedra** · `Disponível`
✨ **Ritmo de Guarda** · `Disponível`

🔒 **Ponta Revidada** · `Nv. 15`
🔒 **Placas Internas** · `Nv. 15`
🔒 **Guarda Preparada** · `Nv. 15`
```

```
[✅ Aço Desperto]
[✨ Carne de Pedra]
[✨ Ritmo de Guarda]
[🔒 Ponta Revidada]
[🔒 Placas Internas]
[🔒 Guarda Preparada]
[▶️ Próxima]
[🌿 Redistribuição de Talentos]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 6.2 Detalhe do Talento

```
[asset: personagem]

🎋 **Aço Desperto**

*A experiência de combate desperta uma força que já estava presente no corpo. O Sentinela
transforma firmeza e presença em golpes mais seguros e pesados.*

⚔️ **Efeito** · `+1% ATQ`
🎋 **Categoria** · `Pressão`
🔓 **Requisito** · `Nv. 5`
✨ **Status** · `Disponível`
```

```
[🌿 Adquirir]          (só se Disponível)
[↩️ Retornar]
[🏠 Menu Principal]
```

Mudança: o título usa o emoji da categoria (🎋 Pressão, 🌾 Resistência, 🎍 Técnica) no lugar
de 🌳, para o jogador ver a categoria de cara.

### 6.3 Redistribuição de Talentos

```
🌿 **Redistribuição de Talentos**

*Desaprender custa caro. Você esquece o que o corpo aprendeu e recupera os pontos para
escolher de novo, mas a estrada cobra pela segunda chance.*

🌿 **Pontos Recuperados** · `3`
🪙 **Custo** · `5.000 Coroas`
```

```
[✅ Confirmar]
[❌ Cancelar]
[↩️ Retornar]
[🏠 Menu Principal]
```

Se não der para confirmar, um aviso só, por exemplo `⚠️ Você não tem Coroas suficientes.`

---

## 7. Doutrinas

**Mudanças:** narração nova; botões com o nome da Doutrina, um abaixo do outro; a Doutrina
passa a ter 3 páginas (1 Equipamentos, 2 Artes, 3 Talentos), com os moldes das seções 1, 5 e 6.

### 7.1 Lista

```
[asset: personagem]

🗂️ **Doutrinas**

*Ninguém enfrenta uma cripta como enfrenta a arena. Uma Doutrina guarda um jeito de lutar,
com as armas, as Artes e os Talentos certos, pronta para quando a estrada pedir.*

📜 **Lista de Doutrinas:**
✅ **Muralha** · `Ativada`
⛔️ **Caçada**
```

```
[✅ Muralha]
[⛔️ Caçada]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 7.2 Detalhe, página 1: Equipamentos

```
🗂️ **Muralha**

*Uma maneira de lutar guardada para quando for preciso. Ative-a para vesti-la inteira de uma
vez, ou ajuste cada parte antes.*

✅ **Status** · `Ativada`
📄 **Página** · `1/3`

🛡️ **Equipamentos:**

✋ **Principal** · ⚪️ Cajado de Freixo
❤️ `+12 HP` · 🗡️ `+9 ATQ`
🎯 `+2% Precisão`

🤚 **Secundária** · 🚫 Vazio

(… as 8 posições, mesmo molde da seção 1)
```

### 7.3 Detalhe, página 2: Artes

```
📄 **Página** · `2/3`

📜 **Artes Equipadas:**
⚔️ Golpe de Guarda
🌀 Quebra-Postura
🚫 Vazio
```

### 7.4 Detalhe, página 3: Talentos

```
📄 **Página** · `3/3`

🌳 **Talentos:**
🎋 Aço Desperto
🎍 Guarda Preparada
🚫 Vazio
```

Botões do detalhe (todas as páginas):

```
[✅ Ativar]            (só se inativa)
[✏️ Editar]
[◀️ Anterior] [▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 7.5 Editar Doutrina

Mesmas 3 páginas, título `✏️ **Editar Muralha**` e narração:
*Mude o que precisar. O que você escolher aqui fica guardado nesta Doutrina.*

```
[🛡️ Equipamentos]
[🧿 Artes]
[🌳 Talentos]
[◀️ Anterior] [▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

---

## 8. História

**Mudanças:** mostra a história escrita; botão para divulgar; textos novos; pedido no padrão
`✏️ Envie no chat…`; um aviso só, quando passa de 1.200 caracteres.

### 8.1 Tela da História

```
[asset: personagem]

📖 **História**

*Toda estrada tem quem a lembre. Escreva quem você era antes das cinzas, o que perdeu no
caminho e o que ainda procura em Asterion.*

📜 **A Filha do Ferreiro**
┃ Nasci entre o martelo e a brasa, numa vila que não existe mais…
```

Sem história escrita:

```
📖 **História**

*(mesma narração)*

🚫 Nenhuma história escrita ainda.
```

```
[✍️ Escrever História]     (vira ✍️ Reescrever História se já existir)
[📣 Divulgar História]     (só se já existir)
[↩️ Retornar]
[🏠 Menu Principal]
```

### 8.2 Escrever: título

```
✍️ **Escrever História**

*Toda história começa por um nome. Escolha o título que vai abrir o relato do seu
personagem.*

✏️ Envie no chat o título da sua história. Use de 5 a 16 caracteres.
```

### 8.3 Escrever: texto

```
✍️ **Escrever História**

*Agora conte o resto: de onde você veio, o que as cinzas levaram e o que ainda mantém você de
pé.*

✏️ Envie no chat a sua história. Use até 1.200 caracteres.
```

Texto longo demais (um aviso só, acima do pedido):

```
⚠️ Sua história passou de 1.200 caracteres. Encurte e envie de novo.
```

Botões das telas de escrita: `[↩️ Retornar] [🏠 Menu Principal]`.

### 8.4 Divulgar: mensagem publicada

```
📖 **A Filha do Ferreiro**
✍️ **Aldren** · Sentinela · Nv. 12

┃ Nasci entre o martelo e a brasa, numa vila que não existe mais…
```

Na tela da História, depois de divulgar: `📣 História divulgada no Chat Global.`
(Onde publicar e de quanto em quanto tempo: pergunta 3.)

---

## 9. Cosméticos

**Mudanças:** formato pedido; Aparências com o emoji da skin e `✅ Equipada`; descrições
novas das Aparências.

### 9.1 Tela inicial

```
[asset: personagem]

🎨 **Cosméticos**

*Antes do nome, as pessoas veem a roupa; antes da roupa, a fama. Escolha como Asterion vai
enxergar você na estrada: o traje, o título que o precede e a moldura que guarda o seu
retrato.*

👘 **Aparência:**
⚪️ Viajante de Asterion

🎖️ **Título:**
⚪️ Caminhante das Cinzas

🖼️ **Moldura:**
🚫 Nenhuma
```

```
[👘 Aparências]
[🎖️ Títulos]
[🖼️ Molduras]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 9.2 Aparências

```
👘 **Aparências**

*O que você veste conta onde você esteve. Escolha o traje que vai acompanhar seu personagem
pelos caminhos de Asterion.*

📄 **Página** · `1/1`

🌒 Viajante de Asterion · ✅ Equipada
🧍 Sobrevivente de Nareth
🌫️ Errante das Cinzas
```

```
[🌒 Viajante de Asterion]
[🧍 Sobrevivente de Nareth]
[🌫️ Errante das Cinzas]
[↩️ Retornar]
[🏠 Menu Principal]
```

Títulos e Molduras seguem o mesmo molde (`🎖️ Nome · ✅ Equipado`, `🖼️ Nome · ✅ Equipado`).
Sem Moldura: `🚫 Você ainda não conquistou nenhuma Moldura.`

### 9.3 Detalhe da Aparência

```
🧍 **Sobrevivente de Nareth**

*Tecido cru queimado pelo sol das planícies, remendado com o que havia por perto. Quem o
veste aprendeu a andar sem norte e a voltar mesmo assim.*

🔵 **Raridade** · `Raro`
🌐 **Origem** · `Feito · Horizonte sem Norte`
✨ **Status** · `Desbloqueada`
```

```
[👘 Equipar]          (só se não estiver equipada)
[↩️ Retornar]
[🏠 Menu Principal]
```

### 9.4 Descrições novas das Aparências

| Aparência | Descrição base |
|---|---|
| 🌒 Viajante de Asterion | Capa gasta, botas cobertas de pó e uma bolsa que já foi de outra pessoa. É a roupa de quem ainda não pertence a lugar nenhum, só à estrada. |
| 🧍 Sobrevivente de Nareth | Tecido cru queimado pelo sol das planícies, remendado com o que havia por perto. Quem o veste aprendeu a andar sem norte e a voltar mesmo assim. |
| 🌫️ Errante das Cinzas | Um manto cinzento que nunca fica limpo, não importa quantas vezes seja lavado. A fuligem se agarra a ele como se o reconhecesse. |
| 🏞️ Sobrevivente dos Vales | Couro rasgado por galhos e manchado de seiva escura. Cheira a mata fechada e a corda velha, lembrança dos Vales dos Enforcados. |
| 🌊 Sobrevivente das Várzeas | Roupas endurecidas pelo sal e tingidas pela lama vermelha das Várzeas Carmesins. Secam devagar, como se a água não quisesse soltá-las. |
| ⚓ Capa do Porto da Salmoura | Uma capa pesada de lã encerada, feita para o vento dos cais. Os pescadores do Porto da Salmoura reconhecem de longe quem a usa. |
| 🕸️ Viajante do Véu | Um traje atravessado por fios pálidos que parecem se mexer sozinhos. Quem volta dos Confins do Véu nunca volta inteiro, e a roupa é a prova. |
| 🪽 Arauto de Asterion | Vestes claras com asas bordadas nos ombros, feitas para serem vistas de longe. Quem as usa leva o chamado de Asterion aonde ninguém mais vai. |
| 🧥 Manto de Quem Respondeu | Um manto simples, sem brasão nem enfeite. Só quem estava lá sabe o peso de ter respondido ao chamado quando poucos responderam. |
| 🎒 Vestes do Itinerante dos Ecos | Roupas de viagem gastas nos joelhos e nos cotovelos, cheias de bolsos costurados à mão. Cada remendo marca uma estrada que os ecos percorreram. |
| 📝 Traje do Registrador de Campo | Um casaco de muitos bolsos, manchado de tinta e cera de vela. Quem o usa anota tudo, porque sabe que o que não se escreve some nas cinzas. |
| 📖 Manto da Última Leitura | Um manto escuro com as bordas cobertas de letras que ninguém mais sabe ler. É vestido por quem chegou à última página e fechou o que os ecos abriram. |
| 👑 Manto do Patrono | Um manto nobre, de tecido pesado e fecho de metal escuro. Reservado a quem sustentou Asterion quando a estrada ainda estava sendo aberta. |

---

## 10. Feitos

**Mudanças:** narrações novas (tela inicial e cada categoria); botões um abaixo do outro; o
detalhe mostra Status e um bloco `🎁 Recompensas:` com XP, materiais e cosmético.

### 10.1 Tela inicial

```
[asset: feitos]

🏆 **Feitos**

*Algumas coisas a estrada não deixa esquecer. Aqui ficam registrados os passos que mudaram a
sua jornada: os lugares que você alcançou, o que derrotou e o que descobriu quando ninguém
olhava.*
```

```
[🧭 Exploração]
[⚔️ Combate]
[🏰 Guilda]
[🏟️ Arena]
[🌌 Eventos]
[⛓️ PvE]
[⚒️ Ofícios]
[📖 Crônicas]
[🐾 Bestiário]
[👁️ Segredos]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 10.2 Categoria

```
🧭 **Feitos de Exploração**

*Cada terra nova cobra um preço para ser atravessada. Estes Feitos lembram os caminhos que
você abriu.*

📄 **Página** · `1/4`

🧭 **Cinzas na Estrada** · `✅ Concluído`
🧭 **Andarilho das Cinzas** · `⏳ Pendente`
```

```
[🧭 Cinzas na Estrada]
[🧭 Andarilho das Cinzas]
[▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

Narração de cada categoria:

| Categoria | Narração base |
|---|---|
| 🧭 Exploração | Cada terra nova cobra um preço para ser atravessada. Estes Feitos lembram os caminhos que você abriu. |
| ⚔️ Combate | Alguns inimigos não caem duas vezes. Estes Feitos guardam as lutas que deixaram marca. |
| 🏰 Guilda | Ninguém sobrevive sozinho por muito tempo. Estes Feitos lembram o que você construiu ao lado dos seus. |
| 🏟️ Arena | Na arena, o adversário também sangra e também aprende. Estes Feitos guardam as vitórias contra outros aventureiros. |
| 🌌 Eventos | Há noites em que o mundo inteiro estremece. Estes Feitos lembram onde você estava quando isso aconteceu. |
| ⛓️ PvE | Masmorras guardam o que a superfície esqueceu. Estes Feitos lembram quem desceu e voltou. |
| ⚒️ Ofícios | Nem toda conquista se faz com a lâmina. Estes Feitos guardam o trabalho das suas mãos. |
| 📖 Crônicas | A história de Asterion ainda está sendo escrita. Estes Feitos lembram as páginas em que você esteve. |
| 🐾 Bestiário | Conhecer a fera é metade da caçada. Estes Feitos registram o que você aprendeu sobre as criaturas. |
| 👁️ Segredos | Algumas verdades só aparecem para quem insiste. Estes Feitos guardam o que estava escondido. |

### 10.3 Detalhe do Feito

```
⚔️ **A Última Guarda**

*Você enfrentou o Vigia Partido e o derrubou pela primeira vez. A última guarda do Ocaso
caiu, e o caminho que ela protegia agora é seu.*

🌐 **Origem** · `Terras do Ocaso`
✅ **Status** · `Concluído`

🎁 **Recompensas:**
✨ `? XP`
🧱 `? Material`
🎖️ `Vigia das Cinzas`
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

Os valores de XP e materiais **não existem** hoje no jogo (pergunta 1). Até você decidir, a
tela mostra só o cosmético; Feito sem recompensa não mostra o bloco.

### 10.4 Todos os Feitos (descrição nova)

Recompensa = a de hoje (só cosmético). XP e materiais aguardam a pergunta 1.

| # | Categoria | Feito | Recompensa de hoje | Descrição base |
|---|---|---|---|---|
| 1 | 🧭 | Cinzas na Estrada | — | Você atravessou a estrada coberta de cinzas, enfrentou o que surgiu entre as ruínas e achou o primeiro caminho adiante. |
| 2 | 🧭 | Andarilho das Cinzas | 🎖️ Andarilho das Cinzas | Você deixou para trás as primeiras cinzas da jornada e provou que segue em frente mesmo sem saber onde a estrada termina. |
| 3 | 👁️ | Sob a Superfície | — | Você desceu abaixo das Terras do Ocaso e viu o que as cinzas escondiam. |
| 4 | ⚔️ | A Última Guarda | 🎖️ Vigia das Cinzas | Você enfrentou o Vigia Partido e o derrubou pela primeira vez. A última guarda do Ocaso caiu. |
| 5 | ⛓️ | Silêncio entre os Nomes | — | Você atravessou a Cripta do Ocaso até o fim pela primeira vez. |
| 6 | ⛓️ | A Ordem Interrompida | — | Você percorreu as Galerias do Vigia até o fim pela primeira vez. |
| 7 | ⛓️ | Cinzas Fraturadas | 🖼️ Pedra Fraturada | Você venceu a Cripta e as Galerias em sua forma mais dura. *(ver pergunta 2)* |
| 8 | 🐾 | Caçador do Ocaso | 🎖️ Caçador do Ocaso | Você aprendeu tudo o que havia para saber sobre as criaturas comuns das Terras do Ocaso. |
| 9 | 👁️ | Entre Aquilo que Caça | 👘 Errante das Cinzas | Você conheceu as criaturas do Ocaso e achou as formas estranhas que elas assumem em cada canto. |
| 10 | 🐾 | Testemunha dos Guardiões | — | Você estudou os guardiões conhecidos das Terras do Ocaso. |
| 11 | 👁️ | Nomes sob a Cinza | 🎖️ Nome Apagado | Você reuniu o que restou dos registros sobre a rota dos Peregrinos. |
| 12 | 👁️ | A Ordem Ainda Permanece | 🖼️ Vigília Antiga | Você juntou os registros sobre o Primeiro Selo e a Âncora. |
| 13 | 🧭 | Terras do Ocaso | 🖼️ Ocaso | Você concluiu a jornada principal das Terras do Ocaso. |
| 14 | 🧭 | Primeiro Meridiano | — | Você concluiu Linhas no Horizonte e viu Nareth se abrir à sua frente. |
| 15 | 🧭 | Andarilho de Nareth | 🎖️ Andarilho de Nareth | Você descobriu os cinco Locais e os cinco Braseiros de Nareth. |
| 16 | 👁️ | Sob o Mesmo Eixo | — | Você descobriu as Galerias do Meridiano e o Observatório Afundado. |
| 17 | ⚔️ | A Câmara se Cala | 🎖️ Sobrevivente do Eixo | Você derrotou o Arconte Invertido pela primeira vez. |
| 18 | ⛓️ | O Que Retorna | — | Você percorreu as Galerias do Meridiano até o fim pela primeira vez. |
| 19 | ⛓️ | Referência Afundada | — | Você atravessou o Observatório Afundado até o fim pela primeira vez. |
| 20 | ⛓️ | Eixos Fraturados | 🖼️ Eixo Fraturado | Você venceu as duas Masmorras de Nareth em sua forma mais dura. *(pergunta 2)* |
| 21 | 🐾 | Caçador de Nareth | 🎖️ Caçador de Nareth | Você aprendeu tudo sobre as nove criaturas comuns de Nareth. |
| 22 | 👁️ | Horizonte sem Norte | 👘 Sobrevivente de Nareth | Você conheceu as criaturas de Nareth e achou cinco das formas estranhas que elas assumem. |
| 23 | 🐾 | A Medida que Permanece | — | Você estudou os cinco guardiões de Nareth. |
| 24 | 👁️ | Os Caminhos que Não Coincidem | 🎖️ Sem Norte | Você seguiu as Rotas e a Cartografia de Nareth até onde elas não batem mais. |
| 25 | 👁️ | A Rede Mede Ainda | 🖼️ Meridiano Antigo | Você voltou ao Observatório Afundado sabendo o que procurar e reuniu os registros da rede. |
| 26 | 🧭 | Planícies de Nareth | 🖼️ Planícies de Nareth | Você concluiu a jornada de Nareth e descobriu seus cinco Locais. |
| 27 | ⚔️ | O Berço Silencia | 🎖️ Sobrevivente do Berço | Você derrotou a Matriarca das Raízes pela primeira vez. |
| 28 | ⛓️ | Aquilo que Pende | — | Você percorreu o Fosso das Raízes até o fim pela primeira vez. |
| 29 | 👁️ | Sob as Raízes | — | Você descobriu o Fosso das Raízes e o Santuário do Nó Antigo. |
| 30 | ⛓️ | O Nó Antigo | — | Você atravessou o Santuário do Nó Antigo até o fim pela primeira vez. |
| 31 | ⛓️ | Raízes Fraturadas | 🖼️ Raiz Fraturada | Você venceu o Fosso e o Santuário em sua forma mais dura. *(pergunta 2)* |
| 32 | 🐾 | A Pedra que Ainda Guarda | — | Você estudou o Vigia Enraizado, o Custódio, o Prelado e o Guardião do Nó Antigo. |
| 33 | 🧭 | Vales dos Enforcados | 🖼️ Vales dos Enforcados | Você concluiu a jornada dos Vales e descobriu seus cinco Locais. |
| 34 | 👁️ | A Rede Não Dorme | 🖼️ Pedra Enlaçada | Você voltou ao Santuário sabendo o que a rede escondia. |
| 35 | 👁️ | Nomes Presos à Madeira | 🎖️ Nome Entalhado | Você reuniu os nomes que os Vales tentaram apagar. |
| 36 | 🧭 | Água de Ferro | — | Você concluiu Águas de Ferro. |
| 37 | 🧭 | Entre os Diques | — | Você descobriu tudo o que os Diques Rubros tinham para mostrar. |
| 38 | 🧭 | O Pulso sob a Lama | — | Você concluiu O Pulso sob a Lama. |
| 39 | 🧭 | Hortos Vazios | — | Você concluiu Os Hortos Vazios. |
| 40 | 📖 | Nome Recuperado | — | Você registrou o Projeto Hemaris no Códice. |
| 41 | 📖 | Transferência | — | Você concluiu Transferência. |
| 42 | ⛓️ | Sem Paciente | — | Você atravessou a Enfermaria Afundada até o fim pela primeira vez. |
| 43 | ⛓️ | Fluxo Contido | — | Você atravessou a Cisterna de Transferência até o fim pela primeira vez. |
| 44 | 📖 | Persistência tem Preço | — | Você concluiu O Custo da Persistência. |
| 45 | ⛓️ | Quarentena Encerrada | — | Você concluiu A Porta de Quarentena. |
| 46 | ⚔️ | Matriz Silenciada | — | Você concluiu A Matriz Rubra. |
| 47 | 🐾 | Naturalista das Várzeas | — | Você aprendeu tudo sobre as nove criaturas comuns das Várzeas Carmesins. |
| 48 | 🧭 | Cartógrafo Carmesim | — | Você descobriu tudo o que o Desbravar das Várzeas Carmesins tinha para mostrar. |
| 49 | 🧭 | Ordens de Emergência | — | Você concluiu Ordens de Emergência. |
| 50 | 🧭 | Continuidade a Qualquer Custo | — | Você concluiu A Continuidade a Qualquer Custo. |
| 51 | 🧭 | Os Desvelados | — | Você concluiu Os Desvelados. |
| 52 | 🧭 | Fora do Arquivo | — | Você concluiu Cartas de Emergência e guardou os três trechos das cartas. |
| 53 | 🧭 | Dizer Não | — | Você concluiu Os que Disseram Não. |
| 54 | 📖 | A Ordem que Restou | — | Você concluiu A Ordem que Restou. |
| 55 | 📖 | Antes da Convergência | — | Você concluiu Antes da Convergência. |
| 56 | ⚔️ | O Peso Pode Cessar | — | Você venceu o Colosso Cinéreo pela primeira vez e encerrou a jornada dos Altos. |
| 57 | 🧭 | Altos Cinéreos | — | Você concluiu a jornada dos Altos Cinéreos e descobriu seus seis Locais. |
| 58 | 🧭 | Cartógrafo do Peso | — | Você descobriu os 11 segredos do Desbravar dos Altos Cinéreos. |
| 59 | ⛓️ | Peso em Movimento | — | Você atravessou a Pedreira do Contrapeso até o fim pela primeira vez. |
| 60 | 🧭 | Primeira Marcha | 🎖️ Testemunha de Rota | Você concluiu Onde o Véu Afina. |
| 61 | 🧭 | O Nome da Fratura | — | Você concluiu A Fratura. |
| 62 | 🧭 | Nomear sem Dominar | 🎖️ Leitor de Incoerências | Você concluiu O Avesso. |
| 63 | 🧭 | Nó Não é Fonte | — | Você concluiu A Âncora Central. |
| 64 | 📖 | A Noite Reconstruída | 🖼️ Arquivo Duplo | Você concluiu A Noite da Convergência. |
| 65 | ⛓️ | Encerrar sem Curar | 🖼️ Última Referência | Você venceu o Regente Fraturado pela primeira vez. |
| 66 | 📖 | Depois da Ordem | 🎖️ Guardião de Testemunhas | Você concluiu Depois da Última Ordem. |
| 67 | 🧭 | Confins do Véu | 👘 Viajante do Véu | Você concluiu a jornada dos Confins do Véu e descobriu seus seis Locais. |
| 68 | ⛓️ | Versões Preservadas | — | Você atravessou a Câmara das Contradições até o fim pela primeira vez. |
| 69 | 📖 | Multidão Repetida | — | Você venceu a Multidão Repetida pela primeira vez. |
| 70 | 📖 | Escriba Repetido | — | Você venceu o Escriba Repetido pela primeira vez. |
| 71 | 📖 | Fim de Turno | — | Você venceu o Mestre de Turno pela primeira vez. |
| 72 | 📖 | Sem Resposta | — | Você venceu O Que Aguarda Resposta pela primeira vez. |
| 73 | 📖 | Respondeu ao Eco | — | Você deu seu voto na Resposta da Crônica I. |

(O catálogo tem 73 Feitos visíveis; a 74ª entrada é vazia e não aparece.)

Mudanças nas descrições: saem os códigos `P13`, `S16`, `Nv.30` e o "dificuldade Estável",
que o jogador não vê em lugar nenhum; ficam o nome da missão e "até o fim pela primeira vez".

---

## 11. Perguntas para você

1. **Recompensas dos Feitos (XP e materiais).** Hoje nenhum Feito dá XP nem material; só
   alguns dão cosmético. Não posso inventar esses números. Opções:
   a) você me passa os valores (por Feito ou por tipo de Feito);
   b) entrego agora só o molde com o cosmético e os valores entram depois (recomendo).
2. **Feitos de "dificuldade Fraturada"** (nº 7, 20 e 31). As Masmorras v1.0 não têm mais
   dificuldade, então esses 3 Feitos não podem ser concluídos. Mantenho como estão, escondo,
   ou mudo a condição?
3. **Divulgar História.** Onde publicar (sugestão: no Chat Global, como o Divulgar do
   Mercado) e de quanto em quanto tempo o jogador pode divulgar?
4. **Mínimo de 600 caracteres da História.** O Apêndice A diz que ele sai na Fase E1. Tiro
   agora, junto com o aviso novo, ou espero a E1?
5. **Descrição própria das Artes.** Só 2 das 84 Artes têm descrição. O **Como funciona**
   resolve a explicação; as descrições de clima das outras 82 ficam para a Fase D?
6. **Aviso em negrito no Inventário vazio** (seção 3.1) contra a regra do guia (aviso sem
   negrito). Fico com o negrito, como você pediu?
7. **Possível bug visto ao montar os moldes:** Muralha Breve (Arte de Suporte com Barreira)
   mostra `🎯 Alvo · 1 Inimigo`. Parece errado (deveria ser você ou um aliado). Corrijo o
   rótulo nesta fase?
