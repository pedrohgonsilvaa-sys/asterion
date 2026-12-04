# Moldes da Fase C3: alterações pedidas na revisão

Revisão de 2026-12-04. Este arquivo traz **só** as telas que você pediu para mudar. O resto de `MOLDES_FASE_C3.md` já está aprovado. Depois da sua aprovação, as duas partes viram uma só e entram no código.

Os números foram conferidos no código: Despertar com máximo de 500; Ruptura às terças, quintas e sábados, às 12:00 e às 20:00, durando 60 minutos; Batalha de Guildas às quartas e domingos, às 21:00; virada do dia às 06:00.

---

## A. Aviso de erro: popup ou na tela?

**Regra:** quando aparece o aviso, a linha `✏️ Envie no chat...` some. A tela fica assim:

```
🔎 **Lojas**

*Cada aventureiro que monta uma loja recebe um código próprio, ...*

⚠️ Loja indisponível ou código inválido. Confira e tente de novo.
```

O jogo continua esperando o código. O jogador só precisa enviar de novo.

**Minha sugestão:**
- **Erro depois de algo digitado no chat** (código, nome, preço): o aviso fica **na tela**. O Telegram só mostra popup como resposta a um **botão**. Quando o jogador envia uma mensagem, não existe popup possível.
- **Erro depois de clicar num botão** (sem Coroas, item já vendido, sem permissão): **popup**, como já é hoje. Ele aparece no meio da tela e some ao tocar "OK", sem sujar a mensagem.

A regra vale para o jogo todo e entra no Guia de Estilo.

## B. Loja de outro aventureiro: Serviços junto com os itens

"Banca" vira "Loja" no título e na descrição. Os Serviços aparecem na mesma vitrine, depois dos itens. O botão separado `🛠️ Serviços` sai.

```
[asset: mercado]

🏪 **Loja de Cael**

*Uma loja organizada reúne o que este aventureiro trouxe da estrada e decidiu passar adiante.*

❤️‍🩹 **Poção de Cura** · `3`
🪙 **Valor** · `100 Coroas (un.)`

⚪ **Arma do Caminhante** · `1`
🪙 **Valor** · `250 Coroas (un.)`

⚪ **Arma do Caminhante**
⚔️ **Tipo** · `Espada`
🪙 **Preço** · `100 Coroas`
```

```
[❤️‍🩹 Poção de Cura]
[⚪ Arma do Caminhante]
[🛠️ Arma do Caminhante]   ← Serviço: o 🛠️ o diferencia do item à venda
[↩️ Retornar]
[🏠 Menu Principal]
```

Com o mesmo nome, o botão do Serviço começa com `🛠️` e o do item, com o emoji da raridade. Por coerência, a palavra "banca" também sai do resto do Mercado.

## C. Negociação: linha por item

Cada item que você pôs na mesa vira uma linha `[item] [✏️] [🚫]`: ✏️ muda a quantidade e 🚫 tira o item da troca. O botão `➖ Retirar` sai.

```
🤝 **Negociação**

*Cada lado põe os seus itens na mesa. A troca só acontece quando os dois confirmarem a mesma proposta.*

🛡️ **[RSN] Cael**
❤️‍🩹 **Poção de Cura** · `×2`

🗡️ **Lyra**
🚫 Vazio
```

```
[❤️‍🩹 Poção de Cura] [✏️] [🚫]
[➕ Adicionar] [🔄 Atualizar]
[✅ Confirmar] [❌ Cancelar]
[↩️ Retornar]
[🏠 Menu Principal]
```

- O botão com o nome do item abre o detalhe dele.
- ✏️ pede na mesma tela: `✏️ Envie no chat a nova quantidade. Você tem 4.`
- Itens do outro jogador não ganham botões.

## D. Arena da Vigília: botões

```
[⚔️ Entrar]
[🏆 Classificação]
[📜 Histórico]
[↩️ Retornar]
[🏠 Menu Principal]
```

## E. Combate PvP ranqueado

Há uma linha em branco entre o título do Histórico e a primeira linha, como nos outros combates.

```
⚔️ **Arena da Vigília** · 🌐 `Turno 3`

🗡️ **[RSN] Lyra**
🔥 `Brasa II`
❤️ `412/655`
🟩🟩🟩🟩🟩🟩⬜⬜⬜⬜

🛡️ **Cael**
🕯️ `Chama I`
❤️ `655/655`
🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩

📜 **Histórico** · 🌐 `Turno 2`

⚔️ Cael causou **84 de dano** em Lyra.
🛡️ Lyra **defendeu** o golpe.
```

## F. Sala PvP vira Arena de Duelo

O nome "Sala PvP" vira **Arena de Duelo** em todos os lugares: título da tela, avisos e textos de erro. Os botões da Arena também mudam:

```
[🏆 Arena da Vigília]
[⚔️ Criar Arena de Duelo]
[🔑 Entrar em Arena de Duelo]
[↩️ Retornar]
[🏠 Menu Principal]
```

1x1 com os dois lados cheios:

```
⚔️ **Arena de Duelo**

*Passe o código para quem vai lutar. Cada um escolhe o lado; quando os dois times estiverem cheios, o líder inicia o combate.*

🔑 **Código** · `QX4T`
🎮 **Formato** · `1x1`

🔴 **Time A** · `1/1`
🛡️ **Cael**

🔵 **Time B** · `1/1`
🗡️ **[RSN] Lyra**
```

```
[⚔️ Iniciar Combate]   ← só para o líder
[🔄 Trocar Lado]
[❌ Encerrar Arena]   ← só para o líder; os outros veem [🚪 Sair da Arena]
[↩️ Retornar]
[🏠 Menu Principal]
```

Pedido para entrar: `✏️ Envie no chat o código da Arena de Duelo.`

## G. Detalhe da Guilda

Todas as Guildas usam a mesma descrição base:

```
🥀 **[RSN] Rosas Negras**

*Uma Guilda de Asterion. Para saber mais, peça para entrar ou fale com o Líder.*

👑 **Líder** · `Cael`
👥 **Membros** · `8/10`
🚪 **Recrutamento** · `Aberto`
```

## H. Eventos: ordem dos botões

```
[📅 Calendário]
[🕳️ Ruptura do Véu]
[🔥 Despertar dos Flagelos]
[↩️ Retornar]
[🏠 Menu Principal]
```

## I. Tela do Flagelo

A linha do Despertar ganha o emoji `👁️` (o olho que se abre). O máximo é 500. Sai a linha de Nível.

```
[asset do Flagelo]

🔥 **Varkhenn, o Flagelo das Cinzas**

*Varkhenn não parece carregar cinzas. Parece ter sido construído por elas. ...*   ← texto do Bestiário, sem alteração

🗺️ **Região** · `Terras do Ocaso`

👁️ **Despertar** · `310/500`
🟪🟪🟪🟪🟪🟪⬜⬜⬜⬜ `62%`
```

Na lista do Despertar dos Flagelos, as barras também usam `310/500`.

## J. Combate do Flagelo (molde; a regra entra na Fase E3)

- Linha em branco depois do título do Histórico.
- O dano que o Flagelo causa aparece no Histórico, sem o nome do golpe.
- Descrição mais forte.
- Só Anteriores e Próximos ficam lado a lado; os outros botões ficam um abaixo do outro.

```
[asset do Flagelo]

🔥 *Varkhenn se ergue da cinza como uma muralha que aprendeu a andar. As placas do peito rangem, as brasas entre as fissuras acendem todas de uma vez, e o calor chega antes do golpe. Não é uma criatura que caça: é o desgaste de uma Região inteira tomando forma, e ele não vai embora enquanto houver alguém de pé.*

🔥 **Varkhenn, o Flagelo das Cinzas**
❤️ `17.442/63.108`
🟥🟥⬜⬜⬜⬜⬜⬜⬜⬜

🛡️ **Cael**
❤️ `655/655`
🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩

🗡️ **[RSN] Lyra**
❤️ `302/540`
🟩🟩🟩🟩🟩🟩⬜⬜⬜⬜

📜 **Histórico** · 🌐 `Turno 4`

⚔️ Cael causou **84 de dano** em Varkhenn.
🔥 Varkhenn causou **120 de dano** em todos.
🔥 Varkhenn causou **96 de dano** em Lyra.
```

(Até 5 jogadores por página.)

```
[⚔️ Atacar]
[🛡️ Defender]
[✨ Golpe de Brasa]   ← Artes pelo nome, uma por linha
[🧪 Consumíveis]
[◀️ Anteriores] [▶️ Próximos]
[🚪 Sair do Combate]
```

## K. Ruptura do Véu

A descrição explica como a Ruptura funciona. Os números vêm do código. Não existe hoje outra tela de descrição ligada à Ruptura, então ficam só os dois botões finais.

```
[asset: menu_ruptura_do_veu]

🕳️ **Ruptura do Véu**

*Em horas marcadas, o Véu que separa Asterion do que existe por trás dele se rasga. A fenda fica aberta por uma hora e se divide em três Fases; em cada Fase, três Núcleos de Ruptura precisam ser contidos, e quando dois deles caem, a fenda avança para a Fase seguinte. Os aventureiros entram juntos, cada ação custa Vigor e as decisões são rápidas: o Véu não espera quem hesita. Quem cai pode voltar à luta depois de dois minutos, e quem ajuda a conter pelo menos duas Fases leva a sua parte da recompensa. Se a hora acabar antes, a Ruptura se fecha sozinha, e o que atravessou fica por aqui.*
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

Confira se "quem ajuda a conter pelo menos duas Fases" está claro. No código, a recompensa pede participar de 2 Fases e fazer 8 ações.

## L. Calendário (molde; a regra entra na Fase E4)

Só eventos com horário (o Despertar sai). Ruptura com início e fim. Batalha de Guildas e virada do dia com os horários reais.

```
[asset: world_events]   ← até você criar o do Calendário

📅 **Calendário**

*Os horários em que Asterion se move, no horário de Brasília. Quem chega na hora certa encontra a porta aberta.*

🌅 **Novo Dia**
🕕 `06:00` · `Dádiva, Vigor e tarefas diárias renovam`

🕳️ **Ruptura do Véu** · `Terça, Quinta e Sábado`
🕛 `12:00 às 13:00` · `🔴 Fechada`
🕗 `20:00 às 21:00` · `🔴 Fechada`

🏆 **Arena da Vigília** · `Todos os dias`
🕛 `12:00 às 13:00` · `🟢 Aberta`
🕖 `19:00 às 20:00` · `🔴 Fechada`

⚔️ **Batalha de Guildas** · `Quarta e Domingo`
🕘 `21:00` · `Inscrições até 20:30`
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

- O estado (`🟢 Aberta` / `🔴 Fechada`) é o do momento em que a tela abre.
- A Batalha de Guildas não tem hora de fim no código (ela termina quando a luta acaba). Por isso aparece só o início e o fim das inscrições.

## M. Códice: Regiões

O título continua `🗺️ **Regiões e Locais**`. Só o botão muda para `🗺️ Regiões`.

## N. Bestiário (tela inteira)

```
[asset: menu_codice_bestiario]

🐾 **Bestiário**

*Cada criatura que cruzou o seu caminho deixou alguma coisa para trás: um rastro, uma cicatriz, uma lição. Aqui fica o que você aprendeu sobre elas, Região por Região. Quanto mais você as enfrenta, mais as páginas se enchem: primeiro um vulto, depois o nome, os hábitos e, por fim, cada golpe que elas sabem dar.*

🌘 **Terras do Ocaso** · `12 Criaturas`
🪢 **Vales dos Enforcados** · `4 Criaturas`
```

```
[🌘 Terras do Ocaso] [🪢 Vales dos Enforcados]   ← regra par/ímpar
[↩️ Retornar]
[🏠 Menu Principal]
```

Vazio: `🚫 Nenhuma criatura registrada ainda.` e só os dois botões finais.

### N.1 Região do Bestiário

```
🌘 **Terras do Ocaso**

*As criaturas que você conheceu nas Terras do Ocaso.*

🐺 **Cão Cinéreo** · `Dominado`
🦇 **Morcego de Fuligem** · `Estudado`
🪲 **Escaravelho de Brasa** · `Observado`
```

```
[🐺 Cão Cinéreo]
[🦇 Morcego de Fuligem]
[🪲 Escaravelho de Brasa]
[◀️ Anterior] [▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

### N.2 Criatura

Hoje a tela é texto simples, com marcadores `•`. Proposta:

```
[asset da criatura]

🐺 **Cão Cinéreo**

*Um cão de pelo cinza, costelas marcando a pele e focinho sujo de brasa. Caça em bando nas estradas queimadas e reconhece o cheiro de quem já o feriu.*   ← nota do registro, a que já existe

📖 **Registro** · `Dominado`
🗺️ **Região** · `Terras do Ocaso`

🏞️ **Habitat**
`Estrada das Cinzas`
`Charneca da Fuligem`

🧱 **Materiais**
🐗 `Couro Escoriado`
🦴 `Osso Cinéreo`

📓 **Notas de Campo**
`Mordida Rasgante`
`Uivo do Bando`

🔀 **Variantes**
`Cão Cinéreo Faminto`
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

O que aparece depende do Registro, como já é hoje:
- **Observado:** nome, Região e Habitat.
- **Conhecido:** mais Materiais.
- **Estudado:** mais `📓 Artes Observadas`.
- **Dominado:** o título vira `📓 Notas de Campo`.

## O. Classificação

Botões:

```
[📈 Nível] [🛡️ Classe]
[🧝 Raça] [🏰 Guildas]
[🔥 Elo] [🐾 Abates]
[🐉 Flagelos] [🗝️ Masmorras]
[↩️ Retornar]
[🏠 Menu Principal]
```

Todas as listas seguem o molde do Salão da Vigília: posição e nome numa linha, valores embaixo, um bloco por pessoa, 5 por página.

### O.1 Nível

```
[asset: menu_classificacao]

📈 **Classificação · Nível**

*Os aventureiros que mais longe chegaram na estrada.*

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

```
[◀️ Anterior] [▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

### O.2 Classe

Antes, um botão por Classe (6 = 3 pares). Lista:

```
🛡️ **Classificação · Sentinela**

*Os Sentinelas que mais longe chegaram na estrada.*

📄 **Página** · `1/4`
📍 **Sua Posição** · `#7`

**#1** · 🛡️ **[RSN] Cael**
📈 `Nv. 34`
✨ `412.880 XP`
```

### O.3 Raça

Igual à Classe, com um botão por Raça (regra par/ímpar). Linha do nome: `**#1** · 🛡️ **[RSN] Cael**` (o emoji continua sendo o da Classe).

### O.4 Guildas

```
🏰 **Classificação · Guildas**

*As Guildas que mais cresceram em Asterion.*

📄 **Página** · `1/3`
📍 **Sua Guilda** · `#5`

**#1** · 🥀 **[RSN] Rosas Negras**
📈 `Nv. 4`
👥 `18 Membros`
```

### O.5 Elo

Igual à Classificação da Vigília de hoje:

```
**#1** · 🛡️ **[RSN] Cael**
🔥 `Brasa II`
⭐ `1.240 Renome`
```

### O.6 Abates

```
**#1** · 🗡️ **Lyra**
🐾 `1.204 Abates`
📈 `Nv. 33`
```

### O.7 Flagelos

```
**#1** · 🛡️ **[RSN] Cael**
🐉 `7 Flagelos`
📈 `Nv. 34`
```

### O.8 Masmorras

```
**#1** · 🪄 **Mira**
🗝️ `23 Masmorras`
📈 `Nv. 30`
```

Abates, Flagelos e Masmorras usam o Nível como segunda linha e como desempate. A regra completa entra na Fase E4.

## P. Apoiar Asterion

Linha em branco entre o título de cada bloco e o texto. O preço do Patrono entra na frase. Cada Prestígio mostra o emoji do tipo dentro do valor: título `🏷️`, moldura `🖼️`, aparência `🧥`.

```
[asset: menu_patrono]

🕯️ **Apoiar Asterion**

*Asterion é feito por pouca gente e se mantém com o apoio de quem joga. Apoiar não compra poder: nada aqui dá XP, Coroas, itens ou vantagem em combate. O que você recebe é aparência e reconhecimento.*

👑 **Patrono de Asterion**

*Skin exclusiva, o título Patrono das Cinzas e a moldura Vigília do Patrono enquanto o apoio estiver ativo. No valor de R$ 19,90 por 30 dias.*

🏅 **Prestígio**

*Recompensas que ficam para sempre, conforme os dias de apoio somados:*

🏅 **30 dias** · `🏷️ Aliado do Refúgio`
🏅 **90 dias** · `🏷️ Guardião da Chama`
🏅 **180 dias** · `🖼️ Luz do Refúgio`
🏅 **270 dias** · `🖼️ Chama Perene`
🏅 **360 dias** · `🧥 Manto do Patrono`

📜 **Passe da Crônica**

*Libera a camada Premium da Trilha desta Crônica, inclusive nos Marcos já alcançados.*
```

Observação: no código, Chama Perene (270 dias) é **moldura**, não título. Por isso leva `🖼️`.

## Q. Termos do Patrono

Linha em branco entre o título de cada bloco e o texto; botão Cancelar com emoji.

```
📄 **Termos do Patrono de Asterion**

💰 **Valor** · `R$ 19,90`
⏳ **Duração** · `30 dias`

🎁 **Benefícios**

*Skin, título e moldura exclusivos enquanto o apoio estiver ativo, e o Prestígio permanente conforme os dias somados. Não concede XP, Coroas, itens, combate nem progressão, e não pode ser trocado nem vendido no Mercado.*

💳 **Pagamento**

*Por Pix ou cartão, numa página de pagamento fora do Telegram. Assim que o pagamento é confirmado, o benefício é liberado sozinho.*

🔄 **Reembolso**

*Você pode pedir reembolso em até 7 dias após o pagamento, pelo suporte do jogo.*
```

```
[✅ Aceitar] [❌ Cancelar]
[↩️ Retornar]
[🏠 Menu Principal]
```

## R. Comunidade

```
[💬 Chat Global]   ← https://t.me/c/3918371529/3
[📸 Instagram]   ← link pendente
[🐦 Twitter]   ← link pendente
[👽 Reddit]   ← link pendente
[↩️ Retornar]
[🏠 Menu Principal]
```

Um botão sem link não aparece até o link ser configurado. Cada link fica numa variável do `.env` (`COMMUNITY_INSTAGRAM_URL`, `COMMUNITY_TWITTER_URL`, `COMMUNITY_REDDIT_URL`). Quando você criar os perfis, é só preencher. Não precisa mudar o código.

## S. Notificações

```
[asset: menu_configuracoes]

🔔 **Notificações**

*Escolha o que Asterion pode avisar no privado. Avisos de algo que você mesmo começou, como uma compra ou uma luta, sempre chegam.*

✅ 🌌 **Eventos** · `Ativas`
✅ 🏆 **Competitivo** · `Ativas`
🚫 🏰 **Guilda** · `Silenciadas`
✅ 🏪 **Mercado** · `Ativas`
✅ 📜 **Crônica** · `Ativas`
```

```
[🔕 Eventos]
[🔕 Competitivo]
[🔔 Guilda]
[🔕 Mercado]
[🔕 Crônica]
[↩️ Retornar]
[🏠 Menu Principal]
```

Cada aviso passa a respeitar a sua categoria (decisão sua):

| Categoria | Avisos |
|---|---|
| Eventos | Ruptura (10 e 5 min antes), Flagelo desperto |
| Competitivo | Desafio de Duelo, fila da Vigília, Batalha de Guildas, encontro PvPvE |
| Guilda | Convite, inscrição aceita ou recusada |
| Mercado | Venda na sua Loja, pedido de Serviço, convite e mudanças de Negociação |
| Crônica | Avisos da Crônica |

"Sempre chegam" vale para a resposta direta a algo que o jogador está fazendo naquele momento, por exemplo a mudança na Negociação aberta por ele. Isso é decidido aviso por aviso na implementação.

## T. Ajuda (wiki): formato das páginas

Cada página tem título, descrição e um bloco por assunto: subtítulo em negrito, linha em branco e texto em itálico com o máximo de informação. Página longa ganha paginação (`📄 **Página** · \`1/2\`` e `[◀️ Anterior] [▶️ Próxima]`). Fica no PR 4.

```
🏪 **Mercado**

*O Mercado é feito pelos jogadores. Você vende itens na sua Loja, oferece o seu Ofício como Serviço e troca itens direto com outro aventureiro.*

📦 **Anúncios**

*Cada Loja tem até 6 anúncios ao mesmo tempo. Ao anunciar, você escolhe quantas unidades vender e o preço de cada uma; essa quantidade sai da sua bolsa e fica guardada na Loja. O comprador pode levar só uma parte. Você pode mudar o preço quando quiser, e quem estava prestes a comprar pelo preço antigo precisa abrir o item de novo. Para mudar a quantidade, remova o anúncio e crie outro: o que não foi vendido volta para a bolsa, ou para Entregas Pendentes se a bolsa estiver cheia. Itens equipados, vinculados ou travados não podem ser anunciados.*

🛠️ **Serviços**

*Cada Loja oferece até 3 Serviços. Um Serviço é uma Receita que você conhece, vendida como trabalho: o cliente traz os materiais e paga o seu preço mais a taxa da Receita, e você ganha as Coroas e a experiência de Ofício. Se o seu nível de Ofício cair abaixo do exigido, o Serviço fica suspenso até você voltar a atender.*

💸 **Taxa de venda**

*Cada venda cobra 5% do valor, pago pelo vendedor e descontado do que ele recebe. Numa venda de 200 Coroas, o vendedor recebe 190. O comprador paga só o preço anunciado.*

🤝 **Negociação**

*A troca direta acontece entre dois aventureiros, só com itens: Coroas não entram. O convite fica aberto por 5 minutos. Cada lado põe os seus itens na mesa e a troca só acontece quando os dois confirmarem a mesma proposta; qualquer mudança obriga a confirmar de novo. Se faltar espaço na bolsa de um dos dois, a troca espera até que ele libere espaço.*
```

## U. Renomear

O nome antigo deixa de ficar reservado: quem troca de nome perde o antigo na hora, e ele fica livre para outro jogador. **Isso muda o código** (`NAME_RESERVATION_PERIOD` sai). O aviso também sai.

```
✏️ **Renomear**

*Um nome novo não apaga o que foi feito com o antigo, mas é ele que os outros vão ler daqui em diante.*

🏷️ **Nome Atual** · `Cael`
🪙 **Custo** · `2.500 Coroas`
⏳ **Recarga** · `30 dias`

✏️ Envie no chat o novo nome do personagem.
```

## V. Respostas às perguntas (registradas)

1. Lojas: `🔎 Lojas`.
2. Guilda: a mesma descrição base para todas (seção G).
3. Inscrições recusadas visíveis por 7 dias.
4. Sem o passo "Pronto" na Arena de Duelo.
5. Preços do Patrono e do Passe: o jogo mostra o preço configurado.
6. Calendário usa o asset de Eventos até existir um próprio.
7. Cada aviso respeita a sua categoria (seção S).
8. Ajuda no PR 4, completa.
9. Divulgar vai para Anúncios.
10. Editar Loja entra na Loja Pessoal.
