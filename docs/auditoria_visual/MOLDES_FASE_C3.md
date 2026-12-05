# Moldes da Fase C3: Mercado, Arena, Guilda, Eventos e menus

Versão para aprovação (2026-12-04). Segue o `GUIA_DE_ESTILO.md` e as regras da C2. Cada descrição tem **1 versão base**; as 3 variantes ficam para a Fase D.

Como ler:
- `**texto**` = negrito, `*texto*` = itálico, `` `texto` `` = monoespaçado.
- `[Botão]` = um botão. `[A] [B]` na mesma linha = dois botões lado a lado.
- Botões de opção (regra da C2): quantidade **par** fica em pares lado a lado; **ímpar** fica um abaixo do outro. O jogo aplica a regra pela quantidade que sobrar na tela.
- Descrições e narrações são sempre um parágrafo inteiro, sem quebra de linha no meio.
- Dados de exemplo (nomes, números, códigos) são só ilustração; o jogo mostra os dados reais.
- **Mudança** = o que muda em relação ao jogo de hoje.
- Toda tela é **editada** na mesma mensagem. Nenhuma tela desta fase abre mensagem nova.

Regra em todas as telas desta fase: os dois últimos botões são `↩️ Retornar` e `🏠 Menu Principal`, nessa ordem. Nos moldes abaixo eles aparecem só como `[↩️ Retornar]` `[🏠 Menu Principal]` no fim.

**Divisão em PRs** (proposta):
- **PR 1, Mercado:** seções 1 a 12 (inclui as correções que sobraram da Fase A).
- **PR 2, Arena, Guilda e Eventos:** seções 13 a 22 (Combate do Flagelo e Calendário só como molde).
- **PR 3, menus:** seções 23 a 36 (Classificação só como molde).

As perguntas que dependem de você estão no fim (seção 37).

---

# PR 1: Mercado

## 1. Mercado (raiz)

**Mudanças:** botão "Lojas do Mercado" vira `🔎 Lojas`; os dois parágrafos viram um só; `🏠 Menu Principal` no fim.

```
[asset: menu_mercado]

🏪 **Mercado**

*O comércio de Asterion acontece entre aventureiros: bancas montadas com o que sobrou da estrada, trocas feitas olho no olho e artesãos que vendem o próprio ofício. Ninguém garante o negócio além de quem o fecha, então confira o item, compare os preços e só então confirme.*
```

```
[🔎 Lojas]
[🏪 Loja Pessoal]
[🤝 Negociação]
[↩️ Retornar]
[🏠 Menu Principal]
```

## 2. Lojas (busca pelo código)

**Mudanças:** título "Lojas" (antes "Lojas do Mercado"); um parágrafo só, sem pedido dentro da narração; pedido padrão na última linha.

```
[asset: mercado]

🔎 **Lojas**

*Cada aventureiro que monta uma banca recebe um código próprio, que nunca muda. Com ele você encontra a Loja de quem quiser, veja ela divulgada no Chat Global ou passada de mão em mão.*

⚠️ Loja indisponível ou código inválido. Confira e tente de novo.   ← só depois de um código errado

✏️ Envie no chat o código da Loja.
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

## 3. Loja de outro aventureiro

**Mudanças:** vitrine no mesmo formato da Loja Pessoal (seção 7); botões dos itens com o emoji do item; `🏠 Menu Principal`.

```
[asset: mercado]

🏪 **Banca de Cael**

*Uma banca organizada reúne o que este aventureiro trouxe da estrada e decidiu passar adiante.*

❤️‍🩹 **Poção de Cura** · `3`
🪙 **Valor** · `100 Coroas (un.)`

⚪ **Arma do Caminhante** · `1`
🪙 **Valor** · `250 Coroas (un.)`
```

```
[❤️‍🩹 Poção de Cura]
[⚪ Arma do Caminhante]
[🛠️ Serviços]
[↩️ Retornar]
[🏠 Menu Principal]
```

Vitrine vazia: no lugar dos itens, `🚫 Nenhum item à venda.`

### 3.1 Item à venda (visão do comprador)

**Mudanças:** tela formatada (hoje é texto simples); sem data de validade (a validade sai na Fase E1).

```
[asset: mercado]

🛒 **Poção de Cura**

*Um frasco de vidro grosso, lacrado com cera escura. O vendedor deixou três sobre a banca.*   ← descrição do item, a mesma da Mochila

❤️‍🩹 **Poção de Cura** · `3`
🪙 **Valor** · `100 Coroas (un.)`
```

Equipamento mostra também as linhas de atributo, como na Mochila.

```
[🛒 Comprar]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 3.2 Quantidade da compra (correção da Fase A)

**Mudança:** hoje, comprar algo com mais de 1 unidade abre uma **mensagem nova** pedindo a quantidade. Passa a pedir na **mesma tela**: o número enviado no chat edita esta mensagem e leva à Confirmação.

```
🛒 **Comprar**

❤️‍🩹 **Poção de Cura** · `3`
🪙 **Valor** · `100 Coroas (un.)`

⚠️ Quantidade inválida.   ← só depois de um número errado

✏️ Envie no chat a quantidade desejada. Há 3 à venda.
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

### 3.3 Confirmar Compra

**Mudanças:** formatado; botões com emoji.

```
🧾 **Confirmar Compra**

*Confira o valor antes de fechar o negócio. As Coroas saem da sua carteira na hora.*

❤️‍🩹 **Poção de Cura** · `2`
🪙 **Valor** · `100 Coroas (un.)`
💰 **Total** · `200 Coroas`
👛 **Sua Carteira** · `1.250 Coroas`
```

```
[✅ Confirmar] [❌ Cancelar]
[↩️ Retornar]
[🏠 Menu Principal]
```

Item Mítico: aparece antes a tela `⚠️ **Item Mítico**` com `⚠️ Esta é a confirmação final da compra de um item Mítico.` e os mesmos botões.

### 3.4 Compra Concluída

```
✅ **Compra Concluída**

❤️‍🩹 **Poção de Cura** · `2`
💰 **Total Pago** · `200 Coroas`
```

```
[🏪 Voltar à Loja]
[↩️ Retornar]
[🏠 Menu Principal]
```

Aviso ao vendedor (mensagem privada, não muda de lugar): `🪙 Venda na sua Loja: Poção de Cura × 2. Recebido 190 Coroas (taxa de 10 Coroas, 5%).`

## 4. Vender (novo anúncio)

**Mudanças:** "Vender" abre uma tela no mesmo formato da de Serviços, com o **filtro de itens da Mochila**; botões com emoji; "nenhum item" e "escolha o item" refeitas.

```
[asset: mercado]

📦 **Vender**

*Escolha o que vai para a banca. O item sai da sua bolsa e fica guardado na Loja enquanto o anúncio existir; se ninguém comprar, você o recebe de volta ao remover.*

🔎 **Filtro** · `Todos`
📦 **Anúncios** · `2/6`
📄 **Página** · `1/2`

⚪ **Arma do Caminhante**
❤️‍🩹 **Poção de Cura** · `4`
⛓️ **Ferro de Fuligem** · `12`
```

```
[⚪ Arma do Caminhante]
[❤️‍🩹 Poção de Cura]
[⛓️ Ferro de Fuligem]
[🛡️ Equipamentos] [🧪 Consumíveis]
[🧱 Materiais] [🔷 Runas]
[◀️ Anterior] [▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

- Os filtros seguem a Mochila: o filtro ativo some e os outros ficam em pares (`📋 Todos` aparece quando outro filtro está ativo). Entregas e Armazém **não** aparecem aqui.
- Só entram itens negociáveis. Se algum ficou de fora, uma linha `⚠️ 3 itens equipados, vinculados ou travados não aparecem.` antes da lista.
- **Nenhum item** no filtro: no lugar da lista, `⚠️ Você não tem nenhum item negociável neste filtro.`

## 5. Novo Anúncio (quantidade e preço)

**Mudanças:** linhas formatadas (negrito e monoespaçado); valor por unidade; sem validade.

```
📋 **Novo Anúncio**

*Defina quanto do item vai para a banca e quanto cobra por cada unidade. A quantidade escolhida fica reservada na Loja quando você confirmar.*

❤️‍🩹 **Poção de Cura**
📦 **Disponível** · `4`

✏️ Envie no chat a quantidade desejada.
```

Depois da quantidade, a mesma mensagem vira:

```
❤️‍🩹 **Poção de Cura**
📦 **Quantidade** · `2`

✏️ Envie no chat o preço por unidade, em Coroas.
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

## 6. Confirmar Anúncio

**Mudanças:** formatado; `🪙 **Valor** · \`100 Coroas (un.)\``; sem validade; botões com emoji.

```
📋 **Confirmar Anúncio**

*Confira os termos antes de pôr o item à venda. Ao confirmar, a quantidade fica reservada na sua Loja até ser vendida ou removida.*

❤️‍🩹 **Poção de Cura**
📦 **Quantidade** · `2`
🪙 **Valor** · `100 Coroas (un.)`
```

```
[✅ Confirmar] [❌ Cancelar]
[↩️ Retornar]
[🏠 Menu Principal]
```

## 7. Loja Pessoal

**Mudanças:** sem "✅ Oferta criada." no topo (a confirmação vira um aviso rápido no topo da tela do Telegram, que some sozinho); anúncio no formato pedido; `Divulgar` sai daqui e vai para Anúncios; novo `✏️ Editar Loja`.

```
[asset: menu_loja_pessoal]

🏪 **Loja Pessoal**

*Esta é a sua banca no Mercado. Tudo o que você pôs à venda e todo ofício que oferece aparecem aqui, do jeito que os outros aventureiros veem.*

🏷️ **Código** · `K7M2Q9`
📦 **Itens** · `2/6`
🛠️ **Serviços** · `1/3`

❤️‍🩹 **Poção de Cura** · `2`
🪙 **Valor** · `100 Coroas (un.)`

⚪ **Arma do Caminhante** · `1`
🪙 **Valor** · `250 Coroas (un.)`

⚪ **Arma do Caminhante**
⚔️ **Tipo** · `Espada`
🪙 **Preço** · `100 Coroas`
```

O último bloco é um Serviço (formato da seção 9.4).

```
[📦 Vender] [🛠️ Serviços]
[📋 Anúncios] [✏️ Editar Loja]
[↩️ Retornar]
[🏠 Menu Principal]
```

## 8. Anúncios

**Mudanças:** cada anúncio vira uma linha de 3 botões `[item] [✏️] [🚫]`; `📣 Divulgar` entra aqui.

```
📋 **Anúncios**

*Os itens que estão na sua banca agora. Toque no item para vê-lo como o comprador vê, no lápis para mudar o preço ou no 🚫 para tirá-lo da Loja.*

📦 **Itens** · `2/6`
```

```
[❤️‍🩹 Poção de Cura] [✏️] [🚫]
[⚪ Arma do Caminhante] [✏️] [🚫]
[📣 Divulgar]
[↩️ Retornar]
[🏠 Menu Principal]
```

- Item: abre a visão do comprador (seção 3.1), com `↩️ Retornar` para Anúncios.
- Nenhum anúncio: `🚫 Nenhum item à venda.` e só `📣 Divulgar`, Retornar e Menu Principal.

### 8.1 Editar Preço (correção da Fase A)

**Mudança:** hoje abre uma **mensagem nova**. Passa a usar a mesma tela.

```
✏️ **Editar Preço**

*O novo preço vale na hora. Quem estava prestes a comprar pelo preço antigo precisa abrir o item de novo.*

❤️‍🩹 **Poção de Cura** · `2`
🪙 **Valor Atual** · `100 Coroas (un.)`

✏️ Envie no chat o novo preço por unidade, em Coroas.
```

Depois do preço válido, volta para Anúncios.

### 8.2 Remover Anúncio

```
🚫 **Remover Anúncio**

❤️‍🩹 **Poção de Cura** · `2`

⚠️ As 2 unidades voltam para a sua bolsa.
```

```
[✅ Remover] [❌ Cancelar]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 8.3 Divulgar

Sem mudança no texto publicado no Chat Global. A tela de cópia (quando o canal não está configurado) ganha o padrão:

```
📣 **Divulgar Loja**

*Copie o texto abaixo e publique no Chat Global.*

🛒 Banca de Cael
De Cael
Código · K7M2Q9
Ofertas disponíveis · 2
```

## 9. Editar Loja (correção da Fase A)

**Mudanças:** tela formatada; Editar Nome e Editar Descrição passam a pedir na **mesma tela** (hoje abrem mensagem nova); botões com emoji.

```
✏️ **Editar Loja**

*O nome e a descrição aparecem para quem visita a sua banca. O código da Loja nunca muda.*

🏷️ **Nome** · `Banca de Cael`
📜 **Descrição** · `Ferro bom, preço justo.`
```

```
[✏️ Editar Nome] [🗑️ Remover Nome]
[📜 Editar Descrição] [🗑️ Remover Descrição]
[↩️ Retornar]
[🏠 Menu Principal]
```

Pedidos (na mesma tela, abaixo das linhas):
- `✏️ Envie no chat o nome da Loja. Use até 36 caracteres.`
- `✏️ Envie no chat a descrição da Loja. Use até 240 caracteres, sem links.`

(Os limites vêm do código, `SHOP_NAME_MAX` e `SHOP_DESCRIPTION_MAX`.)

## 10. Serviços Pessoais

**Mudanças:** texto melhor quando não há Serviço; anúncio no formato pedido; cada Serviço na linha `[item] [✏️] [🚫]`; sem "Serviço publicado por 7 dias" no topo.

```
🛠️ **Serviços**

*Aqui você vende o seu ofício, não os seus itens. O cliente traz os materiais e paga o seu preço; você executa a Receita sem sair do lugar e recebe as Coroas e a experiência do trabalho.*

🛠️ **Serviços** · `1/3`

⚪ **Arma do Caminhante**
⚔️ **Tipo** · `Espada`
🪙 **Preço** · `100 Coroas`
```

```
[⚪ Arma do Caminhante] [✏️] [🚫]
[➕ Oferecer Serviço]
[↩️ Retornar]
[🏠 Menu Principal]
```

Nenhum Serviço: no lugar dos blocos, `🚫 Você ainda não oferece nenhum Serviço. Escolha uma Receita que conhece e defina o preço do seu trabalho.`

### 10.1 Oferecer Serviço (escolher o Ofício)

```
➕ **Oferecer Serviço**

*Escolha o Ofício do trabalho que vai oferecer. Só aparecem as Receitas que você já conhece e que o seu nível de Ofício permite fazer.*
```

```
[⚒️ Ferreiro] [🧵 Curteiro]   ← regra par/ímpar
[↩️ Retornar]
[🏠 Menu Principal]
```

### 10.2 Tela do Ofício

**Mudanças:** título só com o nome do Ofício; descrição; botões com o emoji do item.

```
⚒️ **Ferreiro**

*Escolha a Receita que vai oferecer. O cliente vê o mesmo item que você faria para si.*

⚠️ 2 Receitas acima do seu nível de Ofício não aparecem.   ← só se houver
```

```
[⚪ Arma do Caminhante]
[⚪ Escudo do Caminhante]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 10.3 Detalhe da Receita e preço

**Mudança:** clicar na Receita abre o detalhe do item (atributos, como na Forja); daí o botão leva ao preço.

```
⚪ **Arma do Caminhante**

⚔️ **Tipo** · `Espada`
🗡️ **Dano** · `12`
⭐ **Grau** · `I`
```

```
[🪙 Definir Preço]
[↩️ Retornar]
[🏠 Menu Principal]
```

Depois de `🪙 Definir Preço`, a mesma tela ganha a descrição e o pedido:

```
*A taxa da Receita não entra neste preço: o cliente paga à parte.*

✏️ Envie no chat o preço em Coroas.
```

### 10.4 Formato do Serviço (em todas as telas)

```
⚪ **Arma do Caminhante**
⚔️ **Tipo** · `Espada`
🪙 **Preço** · `100 Coroas`
```

O primeiro emoji é o da raridade; o do Tipo é o do tipo de arma/armadura (o mesmo da Mochila). Serviço suspenso ganha a linha `⏸️ **Suspenso** · \`Nível de Ofício insuficiente\``.

## 11. Serviços de outra Loja (visão do cliente)

**Mudanças:** formatado; mesmo bloco da seção 10.4; botões com emoji do item.

```
🛠️ **Serviços · Banca de Cael**

*Você traz os materiais; o artesão executa a Receita para você e cobra pelo trabalho.*

⚪ **Arma do Caminhante**
⚔️ **Tipo** · `Espada`
🪙 **Preço** · `100 Coroas`
```

```
[⚪ Arma do Caminhante]
[↩️ Retornar]
[🏠 Menu Principal]
```

## 12. Negociação

**Mudanças:** descrição melhor; aviso dos 5 minutos em cima; embaixo só o pedido.

```
[asset: mercado]

🤝 **Negociação**

*A troca direta é feita de mão em mão: cada lado põe os seus itens na mesa e nada muda de dono até os dois confirmarem a mesma proposta. Coroas não entram na Negociação, só itens negociáveis.*

⚠️ O convite fica aberto por 5 minutos e depois é encerrado sozinho.

✏️ Envie no chat o nome do jogador.
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

Mesa da troca (sem mudança de leiaute; só `🚫 Vazio` no lugar de `➖ Vazio` e os dois botões finais):

```
🤝 **Negociação**

*Cada lado põe os seus itens na mesa. A troca só acontece quando os dois confirmarem a mesma proposta.*

🛡️ **[RSN] Cael**
❤️‍🩹 **Poção de Cura** · `×2`

🗡️ **Lyra**
🚫 Vazio
```

```
[➕ Adicionar] [🔄 Atualizar]
[➖ Retirar]
[✅ Confirmar] [❌ Cancelar]
[↩️ Retornar]
[🏠 Menu Principal]
```

Escolher o item para a troca usa a mesma tela de filtros da seção 4 (título `➕ **Adicionar à Troca**`). A quantidade (quando há mais de 1) passa a ser pedida **na mesma tela** (`✏️ Envie no chat a quantidade desejada. Você tem 4.`), e não numa mensagem nova.

---

# PR 2: Arena, Guilda e Eventos

## 13. Arena

**Mudanças:** descrição melhor; asset `menu_arena_vigilia`; `🏠 Menu Principal`.

```
[asset: menu_arena_vigilia]

🏟️ **Arena**

*Na Arena não há criatura para culpar: do outro lado está alguém que treinou tanto quanto você. A Vigília mede o seu nome contra o dos outros em lutas que contam para a Classificação; as Salas reúnem amigos e rivais em duelos e combates por times, sem nada em jogo além do orgulho.*
```

```
[🏆 Arena da Vigília]
[⚔️ Criar Sala]
[🔑 Entrar em Sala]
[↩️ Retornar]
[🏠 Menu Principal]
```

## 14. Arena da Vigília

**Mudanças:** descrição melhor; sem "Próxima Janela" (horários vão para o Calendário, seção 22).

```
[asset: menu_arena_vigilia]

🏆 **Arena da Vigília**

*A Vigília só acende as tochas em certas horas do dia, e quem entra luta pelo próprio nome. Cada vitória soma Renome e cada derrota cobra o seu preço; o Elo mostra onde você está entre os que ainda estão de pé.*

🔥 **Elo** · `Brasa II`
⭐ **Renome** · `1.240`
📈 **Posição** · `#18`

⚔️ **Partidas** · `30`
🏆 **Vitórias** · `18`
💀 **Derrotas** · `12`
📈 **Aproveitamento** · `60%`
```

```
[⚔️ Entrar]
[🏆 Classificação] [📜 Histórico]
[↩️ Retornar]
[🏠 Menu Principal]
```

Fora da janela, o `⚔️ Entrar` continua e responde com o aviso `A Arena da Vigília está fechada agora. Veja os horários no Calendário.`

### 14.1 Combate PvP ranqueado (molde)

Mesmo HUD do combate comum (C1/C2), com o Elo de cada lado:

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

Botões de ação iguais aos do combate comum (Atacar, Defender, Artes pelo nome, Consumíveis, Render-se a partir da Rodada 5).

## 15. Sala PvP

**Mudanças:** Time A / Time B desde a criação, com `🚫 Vazio` nas vagas; botões novos.

```
⚔️ **Sala PvP**

*Passe o código para quem vai lutar. Cada um escolhe o lado; quando os dois times estiverem cheios, o líder da sala inicia o combate.*

🔑 **Código** · `QX4T`
🎮 **Formato** · `2x2`

🔴 **Time A** · `1/2`
🛡️ **Cael**
🚫 Vazio

🔵 **Time B** · `1/2`
🗡️ **[RSN] Lyra**
🚫 Vazio
```

Líder:

```
[⚔️ Iniciar Combate]   ← só com os dois times completos
[🔄 Trocar Lado]
[❌ Encerrar Sala]
[↩️ Retornar]
[🏠 Menu Principal]
```

Outros participantes:

```
[🔄 Trocar Lado]
[🚪 Sair da Sala]
[↩️ Retornar]
[🏠 Menu Principal]
```

- Sai o passo "Pronto" separado: entrar na sala já põe o jogador no time com vaga.
- Entrar em Sala: `✏️ Envie no chat o código da sala.` (padrão).
- Duelo: `✏️ Envie no chat o nome do personagem que deseja desafiar.`

## 16. Guilda (sem Guilda)

**Mudanças:** descrição melhor; `🏠 Menu Principal`.

```
[asset: menu_guilda]

🏰 **Guilda**

*Ninguém atravessa as Terras do Ocaso sozinho por muito tempo. Uma Guilda junta aventureiros sob um nome e um brasão, divide a Tesouraria, ergue Obras no Refúgio e marcha junta para as Expedições e as Batalhas de Guildas.*
```

```
[👑 Fundar] [🏰 Guildas]
[📝 Inscrições] [✉️ Convites]
[↩️ Retornar]
[🏠 Menu Principal]
```

Com Guilda: mesmas linhas de hoje, mais `🏠 Menu Principal`.

## 17. Fundar Guilda

**Mudanças:** aviso com `⚠️`; `👥 **Capacidade Inicial** · \`5 Membros\``; botão `👑 Iniciar Fundação` (não "Definir Nome").

```
👑 **Fundar Guilda**

*Fundar uma Guilda é pôr o seu nome à frente de outros. Você será o Líder: decide quem entra, cuida da Tesouraria e escolhe as Obras que a Guilda vai erguer.*

📈 **Nível Inicial** · `Nv. 1`
👥 **Capacidade Inicial** · `5 Membros`
🪙 **Custo** · `5.000 Coroas`

⚠️ O custo é cobrado só na confirmação, depois de escolher nome, acrônimo e brasão.
```

```
[👑 Iniciar Fundação]
[↩️ Retornar]
[🏠 Menu Principal]
```

Pedidos dos passos seguintes (padrão):
- `✏️ Envie no chat o nome da Guilda. Use de 3 a 16 letras, de A a Z, sem espaços, números ou acentos.`
- `✏️ Envie no chat o acrônimo da Guilda. Use exatamente 3 letras, de A a Z.`

## 18. Inscrições

**Mudanças:** cada inscrição ganha `Status`; inscrições recusadas também aparecem.

```
📝 **Inscrições**

*As Guildas para as quais você pediu para entrar. Uma resposta chega quando o Líder ou um Oficial decidir.*

🥀 **[RSN] Rosas Negras**
👥 **Membros** · `8/10`
⏳ **Status** · `Aguardando`

🐺 **[LBO] Lobos de Brasa**
👥 **Membros** · `5/5`
❌ **Status** · `Recusada`
```

```
[🥀 Rosas Negras]
[🐺 Lobos de Brasa]
[↩️ Retornar]
[🏠 Menu Principal]
```

Recusadas ficam visíveis por 7 dias e depois somem da lista (ver pergunta 3).

## 19. Detalhe da Guilda (visão pública)

**Mudança:** ganha descrição (ver pergunta 2) e Recrutamento.

```
🥀 **[RSN] Rosas Negras**

*Uma Guilda das Terras do Ocaso. Para saber mais, peça para entrar ou fale com o Líder.*

👑 **Líder** · `Cael`
👥 **Membros** · `8/10`
🚪 **Recrutamento** · `Aberto`
```

```
[📨 Solicitar Entrada]
[↩️ Retornar]
[🏠 Menu Principal]
```

## 20. Eventos

**Mudanças:** botões com o nome completo, um abaixo do outro; novo `📅 Calendário`.

```
[asset: world_events]

🌌 **Eventos**

*Há dias em que Asterion não espera por ninguém. Flagelos despertam quando uma Região é pisada demais, e o Véu se rasga em horas marcadas. Quem estiver por perto decide se luta ou se assiste.*
```

```
[🔥 Despertar dos Flagelos]
[🕳️ Ruptura do Véu]
[📅 Calendário]
[↩️ Retornar]
[🏠 Menu Principal]
```

## 21. Despertar dos Flagelos

**Mudanças:** descrição do que são os Flagelos; cada barra com o emoji e o nome do Flagelo; sem o bloco do Flagelo ativo no fim; um botão por Flagelo com o nome completo.

```
[asset: menu_despertar_dos_flagelos]

🔥 **Despertar dos Flagelos**

*Os Flagelos dormem sob as Regiões e acordam com o peso de quem passa por elas. Cada luta, cada caçada e cada passo na estrada enchem a barra; quando ela chega ao fim, a criatura sobe à superfície e só cai se muitos aventureiros a enfrentarem juntos.*

🔥 **Varkhenn** · `620/1.000`
🟪🟪🟪🟪🟪🟪⬜⬜⬜⬜ `62%`

🐍 **Nharvek** · `1.000/1.000`
🟥🟥🟥🟥🟥🟥🟥🟥🟥🟥 `100%`
```

(Uma barra por Flagelo das Regiões abertas.)

```
[🔥 Varkhenn, o Flagelo das Cinzas]
[🐍 Nharvek, o Flagelo dos Laços]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 21.1 Tela do Flagelo

```
[asset do Flagelo]

🔥 **Varkhenn, o Flagelo das Cinzas**

*Varkhenn não parece carregar cinzas. Parece ter sido construído por elas. ...*   ← texto do Bestiário (`flagelo_lore.py`), sem alteração

🗺️ **Região** · `Terras do Ocaso`
📈 **Nível** · `10`
🔥 **Despertar** · `620/1.000`
🟪🟪🟪🟪🟪🟪⬜⬜⬜⬜ `62%`
```

```
[⚔️ Enfrentar]   ← só com o Flagelo desperto (100%)
[↩️ Retornar]
[🏠 Menu Principal]
```

Último resultado (Classificação do último Flagelo e "Sua recompensa") passa a ficar nesta tela, abaixo da barra, quando houver.

### 21.2 Combate do Flagelo (molde; a regra entra na Fase E3)

```
[asset do Flagelo]

🔥 *O ar fica pesado de fuligem. Varkhenn ergue o braço de placas rachadas e o chão sob os seus pés começa a brilhar.*

🔥 **Varkhenn, o Flagelo das Cinzas**
❤️ `17.442/63.108`
🟥🟥⬜⬜⬜⬜⬜⬜⬜⬜

🛡️ **Cael**
❤️ `655/655`
🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩

🗡️ **[RSN] Lyra**
❤️ `302/540`
🟩🟩🟩🟩🟩🟩⬜⬜⬜⬜

(até 5 jogadores por página; com mais, aparece [▶️ Próximos])

📜 **Histórico** · 🌐 `Turno 4`
⚔️ Cael causou **84 de dano** em Varkhenn.
🔥 Varkhenn atingiu todos com **Sopro de Fuligem**.
```

```
[⚔️ Atacar] [🛡️ Defender]
[✨ Golpe de Brasa]   ← Artes pelo nome
[🧪 Consumíveis]
[◀️ Anteriores] [▶️ Próximos]
[🚪 Sair do Combate]
```

Turno de 30 s; quem não age pula o turno (decisão da memória). Regra completa na E3.

## 22. Ruptura do Véu e Calendário

### 22.1 Ruptura do Véu

**Mudanças:** descrição melhor; sem "Próxima Ruptura" (vai para o Calendário); um parágrafo só.

```
[asset: menu_ruptura_do_veu]

🕳️ **Ruptura do Véu**

*Em horas marcadas, o Véu que separa Asterion do que existe por trás dele se rasga. Por um tempo curto, coisas que não deveriam andar por aqui atravessam a fenda, e quem estiver por perto pode fechá-la ou ser arrastado com ela. Os horários ficam no Calendário.*
```

```
[📅 Calendário]
[↩️ Retornar]
[🏠 Menu Principal]
```

Durante a Ruptura, a tela de combate não muda nesta fase.

### 22.2 Calendário (molde; a regra entra na Fase E4)

```
[asset: (pedir ao autor; ver pergunta 6)]

📅 **Calendário**

*Os horários em que Asterion se move, no horário de Brasília. Quem chega na hora certa encontra a porta aberta.*

🕳️ **Ruptura do Véu**
🕛 `12:00` · `20:00`

🏆 **Arena da Vigília**
🕛 `12:00 às 13:00` · `🟢 Aberta`
🕖 `19:00 às 20:00` · `🔴 Fechada`

🔥 **Despertar dos Flagelos**
`Sem horário fixo: desperta quando a barra da Região chega a 100%.`

⚔️ **Batalha de Guildas**
`21:00 às 22:00 · Inscrições até 21:00 (ver MOLDES_FASE_C3_ALTERACOES_2.md §4)`
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

---

# PR 3: menus

## 23. Códice

**Mudanças:** descrição melhor; asset `menu_codice`; descrições dos botões melhores; Crônicas e Bestiário lado a lado; `🗺️ Locais` vira `🗺️ Regiões`; emoji de Terras do Ocaso corrigido (`🌑` vira `🌘`, o mesmo do Refúgio); Regiões sem nível.

```
[asset: menu_codice]

📖 **Códice de Asterion**

*Tudo o que você aprende pelo caminho fica escrito aqui, com a sua letra. O Códice não guarda o que você não viu: cada página nasce de um lugar pisado, de uma conversa ouvida ou de uma criatura que você enfrentou e sobreviveu para contar.*
```

```
[🌌 Mundo] [🗺️ Regiões]
[👥 Povos] [👤 Figuras]
[📜 História] [🌀 Mistérios]
[📖 Crônicas] [🐾 Bestiário]
[↩️ Retornar]
[🏠 Menu Principal]
```

Descrições das categorias (título em negrito, descrição em itálico):

| Botão | Título | Descrição |
|---|---|---|
| 🌌 Mundo | 🌌 **Mundo e Cosmologia** | *O que se sabe sobre Asterion, o Véu e as leis que mantêm o mundo de pé, ou que um dia mantiveram.* |
| 🗺️ Regiões | 🗺️ **Regiões** | *As terras que você atravessou, com os lugares que encontrou e o que aprendeu em cada um deles.* |
| 👥 Povos | 👥 **Povos e Facções** | *Gente que vive, resiste ou conspira em Asterion: os povos, as ordens e as facções que cruzaram o seu caminho.* |
| 👤 Figuras | 👤 **Figuras** | *Nomes que pesam. Pessoas cuja história você ouviu, ou ajudou a escrever.* |
| 📜 História | 📜 **História e Acontecimentos** | *O que aconteceu antes de você chegar e o que acontece agora, com as causas e o preço de cada coisa.* |
| 🌀 Mistérios | 🌀 **Mistérios e Fenômenos** | *O que não tem explicação simples: fenômenos, sinais e verdades que você descobriu por conta própria.* |
| 📖 Crônicas | 📖 **Crônicas** | *O que ficou das Crônicas que você viveu: os acontecimentos que agora fazem parte da sua história.* |
| 🐾 Bestiário | 🐾 **Bestiário** | *As criaturas que você enfrentou ou observou, Região por Região.* |

Regiões (botões):

```
[🌘 Terras do Ocaso]
[🪢 Vales dos Enforcados]
...
[↩️ Retornar]
[🏠 Menu Principal]
```

Bestiário (raiz):

```
🐾 **Bestiário**

*As criaturas que você enfrentou ou observou, Região por Região.*

🌘 **Terras do Ocaso** · `12 Criaturas`
🪢 **Vales dos Enforcados** · `4 Criaturas`
```

Vazio: `🚫 Nenhuma criatura registrada ainda.`

## 24. Classificação (molde; a regra entra na Fase E4)

```
[asset: menu_classificacao]

🏆 **Classificação**

*Os nomes que mais pesam em Asterion, medidos de várias formas. Escolha o que quer comparar.*
```

```
[📈 Nível Geral] [🛡️ Por Classe]
[🧝 Por Raça] [🏰 Guildas]
[🔥 Elo] [🐾 Abates em Caçadas]
[🐉 Flagelos Derrotados] [🗝️ Masmorras Completadas]
[↩️ Retornar]
[🏠 Menu Principal]
```

Molde de cada lista (10 por página):

```
📈 **Nível Geral**

📄 **Página** · `1/5`
📍 **Sua Posição** · `#42`

🥇 🛡️ **[RSN] Cael** · `Nv. 34`
🥈 🗡️ **Lyra** · `Nv. 33`
🥉 🏹 **Doran** · `Nv. 31`
4️⃣ 🪄 **Mira** · `Nv. 30`
...
```

| Lista | Valor de cada linha | Filtro extra |
|---|---|---|
| 📈 Nível Geral | `Nv. 34` | — |
| 🛡️ Por Classe | `Nv. 34` | 6 botões de Classe (par: 3x2) |
| 🧝 Por Raça | `Nv. 34` | botões de Raça (regra par/ímpar) |
| 🏰 Guildas | `Nv. 3 · 18 Membros` (linha com brasão e TAG) | — |
| 🔥 Elo | `Brasa II · 1.240 Renome` | — |
| 🐾 Abates em Caçadas | `1.204 Abates` | — |
| 🐉 Flagelos Derrotados | `7 Flagelos` | — |
| 🗝️ Masmorras Completadas | `23 Masmorras` | — |

```
[◀️ Anterior] [▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

## 25. Benefícios

**Mudanças:** descrição melhor; asset `menu_beneficios`; botões em pares.

```
[asset: menu_beneficios]

🎁 **Benefícios**

*O que Asterion dá de volta a quem volta todo dia, traz gente nova para a estrada ou guarda um código especial. Nada aqui é comprado com sangue: é só aparecer.*
```

```
[🎁 Dádiva] [📣 Chamado]
[🎟️ Códigos] [🔱 Patrono]   ← Patrono só com a loja aberta; sem ele, Códigos fica sozinho
[↩️ Retornar]
[🏠 Menu Principal]
```

## 26. Dádiva Diária

**Mudanças:** descrição; um dia por bloco; nomes exatos dos materiais e do Pó de Têmpera da Região atual.

```
[asset: menu_dadiva]

🎁 **Dádiva Diária**

*Todo dia o Refúgio separa alguma coisa para quem continua voltando. São sete dias seguidos; o sétimo é o melhor, e depois a roda começa de novo.*

✅ **Dia 1**
🪙 `100 Coroas`

✅ **Dia 2**
⛓️ `1 Ferro de Fuligem`
🐗 `1 Couro Escoriado`

❌ **Dia 3**
🪨 `1 Pó de Têmpera I`

❌ **Dia 4**
🪙 `150 Coroas`

❌ **Dia 5**
⛓️ `1 Ferro de Fuligem`
🐗 `1 Couro Escoriado`
🌾 `1 Erva Cinzenta`
🌫️ `1 Resíduo do Ocaso`

❌ **Dia 6**
🪨 `2 Pó de Têmpera I`

❌ **Dia 7**
🪙 `250 Coroas`
🪨 `2 Pó de Têmpera I`
```

```
[🎁 Resgatar]   ← só se ainda não resgatou hoje
[↩️ Retornar]
[🏠 Menu Principal]
```

Os materiais e o Pó de Têmpera mudam com a Região atual (ex.: nos Vales, os básicos dos Vales e Pó de Têmpera II). A divisão dos básicos segue o código de hoje (rodízio Metal, Couro, Reagente, Essência).

## 27. Chamado

**Mudanças:** explicar como e por que se ganham Coroas; marcos `🪙 Nv. 10 · 100 Coroas`.

```
[asset: menu_chamado]

📣 **Chamado de Asterion**

*Traga alguém novo para a estrada e o Refúgio paga pela companhia. Passe o seu código a quem ainda não começou: quando essa pessoa chegar a certos níveis, você recebe Coroas por cada marco. O código precisa ser usado nas primeiras 72 horas do personagem novo, antes do Nv. 10, e quem convida precisa estar no Nv. 10 ou acima.*

🎟️ **Código** · `7KQ2M9XA`
🔗 **Link** · `https://t.me/...`
👥 **Recrutas** · `3`

🪙 **Nv. 10** · `100 Coroas`
🪙 **Nv. 30** · `200 Coroas`
🪙 **Nv. 60** · `300 Coroas`

🪙 **Disponível** · `300 Coroas`   ← só se houver
```

```
[🪙 Resgatar]   ← só se houver
[🎟️ Usar Código]   ← só para quem ainda pode ser recrutado
[↩️ Retornar]
[🏠 Menu Principal]
```

### 27.1 Usar código de convite

```
🎟️ **Código de Convite**

*Se alguém trouxe você até aqui, use o código dessa pessoa. Ela recebe Coroas quando você alcançar os marcos; você não perde nada.*

⚠️ Este código de Chamado não existe.   ← só depois de um erro

✏️ Envie no chat o código de quem convidou você.
```

## 28. Códigos

**Mudanças:** descrição melhor; pedido padrão.

```
[asset: menu_codigos]

🎟️ **Códigos de Asterion**

*De vez em quando, Asterion espalha códigos em eventos, na Comunidade e em datas especiais. Cada código vale uma vez por personagem e pode ter prazo.*

⚠️ Código inválido.   ← só depois de um erro

✏️ Envie no chat o Código de Asterion.
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

Resgatado: `✅ **Código Resgatado**` + `🎁 **Recompensas:**` no padrão `reward_line`.

## 29. Apoiar Asterion

**Mudanças:** descrição mais informativa; explica os reconhecimentos permanentes; botões um abaixo do outro.

```
[asset: menu_patrono]

🕯️ **Apoiar Asterion**

*Asterion é feito por pouca gente e se mantém com o apoio de quem joga. Apoiar não compra poder: nada aqui dá XP, Coroas, itens ou vantagem em combate. O que você recebe é aparência e reconhecimento.*

👑 **Patrono de Asterion**
💰 `R$ 19,90` · `30 dias`
*Skin exclusiva, o título Patrono das Cinzas e a moldura Vigília do Patrono enquanto o apoio estiver ativo.*

🏅 **Prestígio**
*Recompensas que ficam para sempre, conforme os dias de apoio somados:*
🏷️ **30 dias** · `Título Aliado do Refúgio`
🏷️ **90 dias** · `Título Guardião da Chama`
🖼️ **180 dias** · `Moldura Luz do Refúgio`
🖼️ **270 dias** · `Moldura Chama Perene`
🧥 **360 dias** · `Aparência Manto do Patrono`

📜 **Passe da Crônica**
*Libera a camada Premium da Trilha desta Crônica, inclusive nos Marcos já alcançados.*
```

```
[👑 Patrono de Asterion]
[📜 Passe da Crônica]
[🧾 Meus Pedidos]
[↩️ Retornar]
[🏠 Menu Principal]
```

(Preço de exemplo; o jogo mostra o preço configurado.)

## 30. Termos do Patrono

**Mudanças:** descrições mais claras; sem linha em branco dentro dos blocos.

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
[✅ Aceitar]
[↩️ Retornar]
[🏠 Menu Principal]
```

## 31. Meus Pedidos

**Mudanças:** emoji antes da data; descrição.

```
🧾 **Meus Pedidos**

*Suas compras e o andamento de cada uma. Dúvidas ou reembolso: fale com o suporte do jogo.*

📅 **03/12/2026, 21:14**
👑 **Patrono de Asterion**
💰 `R$ 19,90` · ✅ **Pago**

📅 **01/12/2026, 10:02**
📜 **Passe da Crônica**
💰 `R$ 9,90` · ⏳ **Expirado**
```

Vazio: `🚫 Nenhum pedido ainda.`

```
[💳 Pagar]   ← só com pedido aguardando pagamento
[↩️ Retornar]
[🏠 Menu Principal]
```

## 32. Comunidade

**Mudanças:** descrição; botões Chat Global e Instagram.

```
[asset: menu_comunidade]

🌐 **Comunidade**

*Fora da estrada também há fogueira. No Chat Global os aventureiros trocam notícias, divulgam Lojas, formam Guildas e avisam quando um Flagelo desperta.*
```

```
[💬 Chat Global]   ← link https://t.me/c/3918371529/3
[📸 Instagram]   ← entra quando você mandar o link
[↩️ Retornar]
[🏠 Menu Principal]
```

## 33. Configurações

**Mudanças:** descrição melhor; botões um abaixo do outro.

```
[asset: menu_configuracoes]

⚙️ **Configurações**

*Os ajustes da sua conta: o que Asterion avisa no privado, as explicações de cada sistema e a identidade do seu personagem.*
```

```
[🔔 Notificações]
[🆘 Ajuda]
[👤 Conta]
[↩️ Retornar]
[🏠 Menu Principal]
```

## 34. Notificações

Levantamento (o que o jogo envia no privado hoje):

| Aviso | Respeita a preferência? |
|---|---|
| Venda na sua Loja | não |
| Pedido de Serviço (artesão) | sim (categoria Mercado) |
| Convite e mudanças de Negociação | não |
| Convite de Guilda, inscrição aceita/recusada | não |
| Batalha de Guildas | sim (Competitivo / Essenciais) |
| Desafio de Duelo, fila da Vigília | não |
| Encontro PvPvE no Desbravar | não |
| Aviso da Ruptura (10 e 5 min) | não |

O banco já guarda 6 categorias (Essenciais, Eventos, Competitivo, Guilda, Mercado, Crônica), mas a tela só mostra Essenciais. Proposta: mostrar as 5 que fazem sentido e ligar cada aviso à sua categoria (ver pergunta 7).

```
[asset: menu_configuracoes]

🔔 **Notificações**

*Escolha o que Asterion pode avisar no privado. Avisos de algo que você mesmo começou, como uma compra ou uma luta, sempre chegam.*

🌌 **Eventos** · `Ativas`
🏆 **Competitivo** · `Ativas`
🏰 **Guilda** · `Silenciadas`
🏪 **Mercado** · `Ativas`
📜 **Crônica** · `Ativas`
```

```
[🔕 Eventos] [🔕 Competitivo]
[🔔 Guilda] [🔕 Mercado]
[🔕 Crônica]
[↩️ Retornar]
[🏠 Menu Principal]
```

(O botão mostra a ação: `🔕` silencia, `🔔` ativa.)

## 35. Ajuda (wiki)

**Mudanças:** explicação detalhada de cada sistema, com os cálculos. Os textos são longos, então cada assunto vira uma tela própria com título, descrição e linhas de regra. Estrutura proposta e 1 exemplo:

```
🆘 **Ajuda**

*As regras de Asterion, uma por página. Os números aqui são os mesmos que o jogo usa.*
```

Botões (20 assuntos, pares): Tutorial, Combate, Desbravar, Masmorras, Personagem, Atributos, Equipamentos, Artes, Talentos, Caminho, Proficiências, Ofícios, Mercado, Guilda, Arena, Eventos, Grupo, Benefícios, Códice, Conta.

Exemplo (Mercado):

```
🏪 **Mercado**

*O Mercado é feito pelos jogadores. Você vende itens na sua Loja, oferece o seu Ofício como Serviço e troca itens direto com outro aventureiro.*

📦 **Anúncios** · `até 6 por Loja`
🛠️ **Serviços** · `até 3 por Loja`
💸 **Taxa de venda** · `5% do valor, paga pelo vendedor`
🤝 **Negociação** · `só itens, sem Coroas; convite de 5 minutos`
```

Os números de cada página serão lidos do código (nada inventado). Ver pergunta 8 sobre o tamanho deste item.

## 36. Conta, Renomear e Apagar Personagem

**Mudanças:** descrições melhores; botões um abaixo do outro; pedido padrão.

```
[asset: menu_configuracoes]

👤 **Conta**

*Aqui você cuida da identidade do personagem: o nome pelo qual Asterion o conhece e, se for o caso, o fim da sua jornada.*
```

```
[✏️ Renomear]
[🗑️ Apagar Personagem]
[↩️ Retornar]
[🏠 Menu Principal]
```

Renomear:

```
✏️ **Renomear**

*Um nome novo não apaga o que foi feito com o antigo, mas é ele que os outros vão ler daqui em diante.*

🏷️ **Nome Atual** · `Cael`
🪙 **Custo** · `2.500 Coroas`
⏳ **Recarga** · `30 dias`

⚠️ O nome antigo fica reservado por 30 dias.

✏️ Envie no chat o novo nome do personagem.
```

Apagar Personagem:

```
🗑️ **Apagar Personagem**

*Apagar o personagem encerra a jornada dele em Asterion. Durante 7 dias você ainda pode voltar atrás; depois disso, tudo se perde: itens, Coroas, Guilda e progresso.*

⚠️ Essa ação não pode ser desfeita depois dos 7 dias.
```

```
[🗑️ Apagar] [❌ Cancelar]
[↩️ Retornar]
[🏠 Menu Principal]
```

---

## 37. Perguntas para você

1. **Nome da tela de Lojas:** `🔎 Lojas` (proposta) ou `🔎 Lojas de Asterion`?
2. **Descrição da Guilda:** hoje a Guilda não tem campo de descrição. Proponho um texto padrão (seção 19) agora e deixar a descrição escrita pelo Líder para depois. Ou quer o campo já (é regra nova, iria para a Fase E1)?
3. **Inscrições recusadas:** ficam visíveis por quanto tempo? Proposta: 7 dias.
4. **Sala PvP sem "Pronto":** tudo bem tirar o passo "Pronto" (entrar já põe no time com vaga)?
5. **Preços do Patrono e do Passe** nos moldes 29 a 31 são exemplos: o jogo mostra o preço configurado (ainda em aberto, ver Monetização).
6. **Asset do Calendário:** não existe `menu_calendario`. Uso o de Eventos até você criar um?
7. **Notificações:** mostrar as 5 categorias e ligar cada aviso à sua categoria (alguns avisos que hoje sempre chegam passariam a respeitar a escolha)? Ou manter só Essenciais nesta fase?
8. **Ajuda (wiki):** é o maior item da fase (20 páginas com cálculos). Proponho fazer a estrutura e os textos num **PR 4 separado**, depois dos três primeiros. Pode ser?
9. **Divulgar** dentro de Anúncios: confirmado que sai da Loja Pessoal?
10. **Editar Loja** entra na Loja Pessoal no lugar de Divulgar (hoje a tela existe, mas não tem botão para ela). Ok?
