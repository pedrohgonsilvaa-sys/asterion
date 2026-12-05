# Fase C3: alterações da 2ª revisão

Este arquivo tem só o que mudou desde `MOLDES_FASE_C3_ALTERACOES.md`. O resto continua aprovado.

---

## 1. Loja de outro aventureiro

Segue o seu molde. Itens mostram a quantidade ao lado do nome e o preço por unidade. O Serviço mostra Raridade, Tipo e Preço.

```
[asset: mercado]

🏪 **Loja de Cael**

*Uma loja organizada reúne o que este aventureiro trouxe da estrada e decidiu passar adiante.*

❤️‍🩹 **Poção de Cura** · `3`
🪙 **Valor** · `100 Coroas (un.)`

⚪ **Arma do Caminhante** · `1`
🪙 **Valor** · `250 Coroas (un.)`

🛠️ **Arma do Caminhante**
⚪ **Raridade** · `Comum`
⚔️ **Tipo** · `Espada`
🪙 **Preço** · `100 Coroas`
```

---

## 2. Arena: menu e Arena de Duelo

O menu da Arena fica só com duas entradas:

```
[🏆 Arena da Vigília]
[⚔️ Arena de Duelo]
[↩️ Retornar]
[🏠 Menu Principal]
```

O botão de entrar com código passa para dentro da tela da Arena de Duelo:

```
[asset: menu.arena_vigilia]

⚔️ **Arena de Duelo**

*Uma Arena de Duelo é um combate combinado entre aventureiros, longe da Classificação. Crie a sua e passe o código para quem vai lutar, ou entre com o código que recebeu.*
```

```
[⚔️ Criar Arena de Duelo]
[🔑 Entrar em Duelo]
[↩️ Retornar]
[🏠 Menu Principal]
```

Os botões ficam um abaixo do outro, por serem nomes longos.

---

## 3. Descrição da Guilda (sem descrição própria)

```
🥀 **[RSN] Rosas Negras**

*Mais uma bandeira erguida contra as cinzas de Asterion. O que ela guarda, só os seus Membros sabem. Para descobrir, peça para entrar ou procure o Líder.*

👑 **Líder** · `Cael`
👥 **Membros** · `8/10`
🚪 **Recrutamento** · `Aberto`
```

---

## 4. Calendário

A Batalha de Guildas começa às 21:00 e encerra às 22:00. O status muda ao longo do dia, seguindo os horários do código:

- 🟡 `Inscrições Abertas`: das 21:00 da véspera (24h antes) até 21:00.
- 🟢 `Em Andamento`: das 21:00 até 22:00.
- 🔴 `Fechada`: no resto do tempo.

```
[asset: world_events]   ← até você criar o do Calendário

📅 **Calendário**

*Os horários em que Asterion se move, no horário de Brasília. Quem chega na hora certa encontra a porta aberta.*

🌅 **Novo Dia**
🕕 `06:00`
🎁 `Dádiva, Vigor e Tarefas Diárias`

🕳️ **Ruptura do Véu**
🗓️ `Terça, Quinta e Sábado`
🕛 `12:00 às 13:00` · `🔴 Fechada`
🕗 `20:00 às 21:00` · `🔴 Fechada`

🏆 **Arena da Vigília**
🗓️ `Todos os Dias`
🕛 `12:00 às 13:00` · `🟢 Aberta`
🕖 `19:00 às 20:00` · `🔴 Fechada`

⚔️ **Batalha de Guildas**
🗓️ `Quarta e Domingo`
🕘 `21:00 às 22:00` · `🟡 Inscrições Abertas`
📝 `Inscrições até 21:00`
```

---

## 5. Paginação (regra geral)

Toda tela com mais de uma página mostra a linha `📄 **Página** · \`1/10\``. Vale para Bestiário, Classificação, Mercado, Loja, Ajuda e qualquer outra lista. A linha fica logo depois da descrição, antes da lista, como na Classificação. Com uma página só, ela não aparece.

---

## 6. Bestiário

### 6.1 Tela inicial

Botões de Região um abaixo do outro, por serem nomes longos.

```
[asset: menu_codice_bestiario]

🐾 **Bestiário**

*Cada criatura que cruzou o seu caminho deixou alguma coisa para trás: um rastro, uma cicatriz, uma lição. Aqui fica o que você aprendeu sobre elas, Região por Região. Quanto mais você as enfrenta, mais as páginas se enchem: primeiro um vulto, depois o nome, os hábitos e, por fim, cada golpe que elas sabem dar.*
```

```
[🌘 Terras do Ocaso]
[🪢 Vales dos Enforcados]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 6.2 Região

Cada Região tem a sua descrição.

```
🌘 **Terras do Ocaso**

*Nas Terras do Ocaso, a fuligem cobre tudo, e o que vive ali aprendeu a caçar no escuro. Estas são as criaturas que você já encontrou entre as cinzas: algumas não passaram de vultos na fumaça, outras você já reconhece pelo cheiro antes mesmo de vê-las.*

📄 **Página** · `1/10`

🐺 **Cão Cinéreo** · `Dominado`
🦇 **Morcego de Fuligem** · `Estudado`
🪲 **Escaravelho de Brasa** · `Observado`
```

Descrição dos Vales dos Enforcados:

```
*Nos Vales dos Enforcados, o vento ainda balança cordas que ninguém lembra de ter atado. As criaturas daqui se acostumaram com os mortos e não têm pressa: esperam, observam e só se mostram quando a presa já está cansada.*
```

### 6.3 Criatura

```
[asset da criatura]

🐺 **Cão Cinéreo**

*Um cão de pelo cinza, costelas marcando a pele e focinho sujo de brasa. Caça em bando nas estradas queimadas e reconhece o cheiro de quem já o feriu.*

📖 **Registro** · `Dominado`
🗺️ **Região** · `Terras do Ocaso`

🏞️ **Habitat:**

📍 `Estrada das Cinzas`
📍 `Charneca da Fuligem`

🧱 **Materiais:**

🐗 `Couro Escoriado`
🦴 `Osso Cinéreo`

📓 **Notas de Campo:**

📝 `Mordida Rasgante`
📝 `Uivo do Bando`

🔀 **Variantes:**

🧬 `Cão Cinéreo Faminto`
```

---

## 7. Classificação

### 7.1 Tela inicial (antes dos botões)

```
[asset: menu_classificacao]

🏆 **Classificação**

*Asterion lembra de quem deixa marca. Aqui ficam os nomes que mais se destacaram: os que foram mais longe, os que mais venceram e os que enfrentaram o que ninguém mais ousou encarar. Escolha uma lista e descubra onde o seu nome está.*
```

```
[📈 Nível] [🛡️ Classe]
[🧝 Raça] [🏰 Guildas]
[🔥 Elo] [🐾 Abates]
[🐉 Flagelos] [🗝️ Masmorras]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 7.2 Títulos e descrições das listas

O título segue o seu modelo: "Classificação de Nível", "Classificação dos Sentinelas".

| Lista | Título | Descrição |
|---|---|---|
| Nível | 📈 **Classificação de Nível** | *Os aventureiros que mais longe chegaram na estrada. Cada nível aqui custou noites mal dormidas, feridas mal fechadas e muita cinza no caminho. Os nomes do topo são os que o Refúgio mais ouve contar.* |
| Sentinela | 🛡️ **Classificação dos Sentinelas** | *Os Sentinelas que mais longe chegaram na estrada. Ficaram de pé quando tudo à volta caiu, e cada nível foi pago com o escudo erguido.* |
| Errante | 🗡️ **Classificação dos Errantes** | *Os Errantes que mais longe chegaram na estrada. Ninguém sabe ao certo de onde vieram, mas todos sabem até onde chegaram.* |
| Vigia | 🏹 **Classificação dos Vigias** | *Os Vigias que mais longe chegaram na estrada. Viram o perigo antes de todos e acertaram antes que ele chegasse perto.* |
| Tecelão | 🪄 **Classificação dos Tecelões** | *Os Tecelões que mais longe chegaram na estrada. Puxaram os fios certos nas horas certas e ainda estão de pé para contar.* |
| Oráculo | 🔮 **Classificação dos Oráculos** | *Os Oráculos que mais longe chegaram na estrada. Leram os sinais antes dos outros e seguiram por onde poucos enxergavam caminho.* |
| Luminar | ☀️ **Classificação dos Luminares** | *Os Luminares que mais longe chegaram na estrada. Levaram a luz mais longe do que qualquer outro, mesmo quando a escuridão apertava.* |
| Remanescente | 🧝 **Classificação dos Remanescentes** | *Os Remanescentes que mais longe chegaram na estrada. O povo que sobreviveu a tudo continua provando que ainda não acabou.* |
| Velado | 🧝 **Classificação dos Velados** | *Os Velados que mais longe chegaram na estrada. Carregam o Véu no sangue e o levaram mais fundo que qualquer outro povo.* |
| Cinéreo | 🧝 **Classificação dos Cinéreos** | *Os Cinéreos que mais longe chegaram na estrada. Nasceram das cinzas e não têm medo de voltar a elas.* |
| Hemário | 🧝 **Classificação dos Hemários** | *Os Hemários que mais longe chegaram na estrada. A fome que os move não diminuiu com os níveis: só ficou mais paciente.* |
| Alvorano | 🧝 **Classificação dos Alvoranos** | *Os Alvoranos que mais longe chegaram na estrada. Trazem consigo o primeiro clarão do dia, e ninguém ainda conseguiu apagá-lo.* |
| Guildas | 🏰 **Classificação das Guildas** | *As Guildas que mais cresceram em Asterion. Uma bandeira só sobe até aqui quando muita gente decide carregá-la junto, e cada nível conta batalhas vencidas lado a lado.* |
| Elo | 🔥 **Classificação de Elo** | *Os nomes mais temidos da Arena da Vigília. Aqui não conta quanto tempo você passou na estrada, só quantas vezes saiu de pé diante de outro aventureiro.* |
| Abates | 🐾 **Classificação de Abates** | *Os caçadores mais incansáveis de Asterion. Cada número aqui é uma criatura a menos rondando as estradas, e o Refúgio dorme um pouco mais tranquilo por causa deles.* |
| Flagelos | 🐉 **Classificação de Flagelos** | *Os poucos que encararam os Flagelos e viveram para contar. Quando um desses horrores desperta, são estes os nomes que as Regiões chamam.* |
| Masmorras | 🗝️ **Classificação de Masmorras** | *Os que mais desceram ao escuro e voltaram com algo nas mãos. Toda Masmorra cobra um preço, e estes aventureiros pagaram mais vezes que ninguém.* |

Os emojis de Classe no título são os mesmos da linha de cada jogador na lista.

### 7.3 Exemplo completo

```
[asset: menu_classificacao]

📈 **Classificação de Nível**

*Os aventureiros que mais longe chegaram na estrada. Cada nível aqui custou noites mal dormidas, feridas mal fechadas e muita cinza no caminho. Os nomes do topo são os que o Refúgio mais ouve contar.*

📄 **Página** · `1/10`
📍 **Sua Posição** · `#42`

**#1** · 🛡️ **[RSN] Cael**
📈 `Nv. 34`
✨ `412.880 XP`

**#2** · 🗡️ **Lyra**
📈 `Nv. 33`
✨ `398.120 XP`

**#3** · 🏹 **Doran**
📈 `Nv. 31`
✨ `350.004 XP`
```

---

## 8. Apoiar Asterion

Segue o seu molde: `🏷️` antes dos dias, e o emoji do tipo de recompensa dentro do valor.

```
[asset: menu_patrono]

🕯️ **Apoiar Asterion**

*Asterion é feito por pouca gente e se mantém com o apoio de quem joga. Apoiar não compra poder: nada aqui dá XP, Coroas, itens ou vantagem em combate. O que você recebe é aparência e reconhecimento.*

👑 **Patrono de Asterion**

*Skin exclusiva, o título Patrono das Cinzas e a moldura Vigília do Patrono enquanto o apoio estiver ativo. No valor de R$ 19,90 por 30 dias.*

🏅 **Prestígio**

*Recompensas que ficam para sempre, conforme os dias de apoio somados:*

🏷️ **30 dias** · `🏅 Aliado do Refúgio`
🏷️ **90 dias** · `🏅 Guardião da Chama`
🏷️ **180 dias** · `🖼️ Luz do Refúgio`
🏷️ **270 dias** · `🖼️ Chama Perene`
🏷️ **360 dias** · `🧥 Manto do Patrono`

📜 **Passe da Crônica**

*Libera a camada Premium da Trilha desta Crônica, inclusive nos Marcos já alcançados.*
```

---

## 9. Renomear

Sem a linha de reserva do nome antigo.

```
✏️ **Renomear**

*Um nome novo não apaga o que foi feito com o antigo, mas é ele que os outros vão ler daqui em diante.*

🏷️ **Nome Atual** · `Cael`
🪙 **Custo** · `2.500 Coroas`
⏳ **Recarga** · `30 Dias`

✏️ Envie no chat o novo nome do personagem.
```

---

## 10. 3ª revisão (substitui as seções 2, 4, 6.2 e 8 onde houver conflito)

### 10.1 Arena de Duelo: botões

```
[⚔️ Criar Duelo]
[🔑 Entrar em Duelo]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 10.2 Calendário

```
[asset: world_events]

📅 **Calendário**

*Os horários em que Asterion se move, no horário de Brasília. Quem chega na hora certa encontra a porta aberta.*

🌅 **Novo Dia**
🕕 `06:00`
🎁 `Dádiva, Vigor e Tarefas Diárias`

🕳️ **Ruptura do Véu** · `TER, QUI e SÁB`
🕛 12:00 às 13:00 · `🔴 Fechada`
🕗 20:00 às 21:00 · `🔴 Fechada`

🏆 **Arena da Vigília** · `Diariamente`
🕛 12:00 às 13:00 · `🟢 Aberta`
🕖 19:00 às 20:00 · `🔴 Fechada`

⚔️ **Batalha de Guildas** · `QUA e DOM`
🕘 21:00 até 22:00
📝 Inscrições · `🟡 Abertas`
```

Decisão do autor (2026-12-04), regra de jogo, PR próprio:
- A Confirmação de Entrada sai do código.
- Inscrições abrem 24h antes e fecham às 21:00. O pareamento acontece às 21:00.
- A batalha encerra às 22:00. Combate ainda ativo às 22:00 é decidido pelo % de HP do time; empate de HP é empate (decisão do autor, 2026-12-05).
- Frentes ainda empatadas às 22:00 ou depois viram empate, sem luta de Campeão (decisão do autor, 2026-12-05).
- Reservas: "ok" do autor, opção ainda não registrada (pendente).

### 10.3 Bestiário: lista da Região

Uma criatura por bloco, com o estágio do Registro embaixo.

```
🌘 **Terras do Ocaso**

*Nas Terras do Ocaso, a fuligem cobre tudo, e o que vive ali aprendeu a caçar no escuro. Estas são as criaturas que você já encontrou entre as cinzas: algumas não passaram de vultos na fumaça, outras você já reconhece pelo cheiro antes mesmo de vê-las.*

📄 **Página** · `1/10`

🐺 **Cão Cinéreo**
👑 `Dominado`

🦇 **Morcego de Fuligem**
🔬 `Estudado`

🪲 **Escaravelho de Brasa**
👁️ `Observado`
```

Emojis dos estágios: 👁️ Observado, 📘 Conhecido, 🔬 Estudado, 👑 Dominado.

### 10.4 Apoiar: Prestígio

```
🏅 **30 dias** · `Aliado do Refúgio`
🏅 **90 dias** · `Guardião da Chama`
🖼️ **180 dias** · `Luz do Refúgio`
🖼️ **270 dias** · `Chama Perene`
🧥 **360 dias** · `Manto do Patrono`
```
