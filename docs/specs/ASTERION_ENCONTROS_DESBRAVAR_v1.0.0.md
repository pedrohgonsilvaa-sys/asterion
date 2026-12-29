# Encontros do Desbravar e XP perdido na derrota

**Data:** 2026-12-28. **Direção:** aprovada pelo Pedro em 2026-12-28, que delegou frequência, repetição, punição e números.
Valores marcados com (D) foram definidos nessa delegação e podem ser ajustados depois do beta.

## 1. O que é um Encontro

Cena com três escolhas, achada no Desbravar solo, no lugar do resultado normal. Gasta 1 Vigor.
Ordem do Desbravar: história principal, Secundária, Contratos, **Encontro**, Desbravar normal.

- Chance: 15% por Desbravar, garantido no 10º sem Encontro (D).
- 20 Encontros por Região, 120 no total, com a mesma composição em todas:

| Tipo (`kind`) | Por Região | Peso no sorteio | Repete |
|---|---|---|---|
| `viajante` | 6 (o 6º é um reencontro) | 35 | Sim, menos o reencontro |
| `tesouro` | 4 | 20 | Sim |
| `perigo` | 3 | 15 | Sim |
| `memoria` | 3 | 15 | Não |
| `mercador` | 2 | 10 | Sim |
| `raro` | 2 | 5 | Não |

- Um Encontro que repete não volta enquanto estiver entre os 8 últimos vistos naquela Região (D).
- Tipo sem Encontro disponível sai do sorteio, e os outros dividem o peso dele.

## 2. Duas verdades

Encontro que repete tem duas versões (`truths`). A abertura é a mesma; muda a **pista**, um
detalhe concreto no meio da narração, sem lupa nem marca, e muda o resultado das escolhas. Quem lê a pista decide melhor. Quem decorou o
Encontro não ganha sempre. `memoria`, `raro` e o reencontro têm uma versão só.

## 3. Resultados das escolhas (D)

XP(n) é o XP do nível n; C(n) = 10 + 1,5n.

| `type` | Efeito |
|---|---|
| `calm` | 2% de XP(n) |
| `small` | 3% de XP(n), 0,25 C(n), 1 material básico da Região |
| `medium` | 4% de XP(n), 0,40 C(n), 2 materiais, 5% de chance de 1 equipamento da Região |
| `great` | 6% de XP(n), 0,75 C(n), 3 materiais, 15% de chance de 1 equipamento da Região |
| `fight` | Luta normal da Região, com a recompensa normal dela |
| `toll` | Perde 0,25 C(n), nunca mais do que tem |
| `hurt` | Perde 10% do HP máximo; nunca derruba, sobra pelo menos 1 |
| `codex` | 4% de XP(n) e um trecho do Códice |
| `buy_potion` | Compra 1 Poção de Cura da Região |
| `buy_materials` | Compra 2 materiais básicos da Região |
| `buy_mystery` | Paga 0,40 C(n) por uma caixa fechada; o resultado vem da verdade |

Nenhuma escolha tira item. Vigor zerado reduz XP, Coroas e chance de queda pela regra normal.

### Telas (Pedro, 2026-12-28)

- Perda de HP ou de Coroas é contada na própria narração, em itálico e sem emoji: "Você perdeu 20 de HP."
- `mercador` usa o molde da loja dos NPCs: banca com Coroas, Quantidade e Valor; tocar na mercadoria abre a confirmação, e só
  ✅ Confirmar cobra. Sair sem comprar é a terceira escolha da cena.
- Nível novo e XP recuperado entram na lista de Recompensas: "Recuperou 42 XP" e "Subiu de Nível 5!".
- XP perdido vira um parágrafo em itálico, sem emoji nem negrito, na Derrota, no Flagelo e na Ruptura do Véu.

### Detalhes

- XP(n) e C(n) usam o nível do personagem, sem passar do máximo da Região.
- Abrir a luta encerra o Encontro: perder ou fugir não prende o jogador na mesma cena.
- A caixa fechada (`buy_mystery`) não perde valor por falta de Vigor.
- Trecho do Códice que o jogador já tem não se repete; o XP vale.
- Arte: `assets/encontros/<regiao>_<tipo>_<numero>.v01.jpg`, uma por cena; sem ela, vale a imagem do lugar.

### Fugir (2026-12-28)

Toda luta que tira XP tem 🏃 Fugir, e fugir nunca tira XP. Muda a spec de penalidade de morte v0.2.0:

- **Desbravar e Caçada solo:** o golpe de despedida continua (só de inimigo mais ágil, reduzido em 50%), mas deixa pelo menos
  1 HP. Substitui F1 e §6.1.4.
- **Caçada em Grupo:** só quem foge sai, com o HP que tem e sem golpe; o grupo segue. Se ninguém de pé sobrar, o grupo perde.
- **Flagelo, Ruptura do Véu e Evento Mundial:** quem foge espera a mesma recarga de quem cai (`REENTRY_DELAY`).
- **Masmorra:** no meio da luta, Abandonar se chama Fugir. Encerra a incursão de quem foge.

## 4. Derrota em PvE

Substitui, na `ASTERION_SPEC_PENALIDADE_MORTE_PVE_v0.2.0_FINAL.md`, a quantidade perdida (D1 e §7.1):
a derrota tira **10% do XP acumulado no nível atual** (D), arredondado para cima, e não todo ele.
O resto da especificação vale: não cai de nível, recupera tudo vencendo no mesmo lugar, a segunda
derrota antes disso apaga o valor anterior, PvP não conta e Fugir não tira XP.
No Flagelo, na Ruptura do Véu e no Evento Mundial, onde se cai e volta várias vezes, só a primeira queda de cada
ocorrência tira XP (substitui B8), e ele volta se o evento for vencido e o jogador for elegível ao prêmio.
A tela da derrota diz quanto XP caiu, e onde e como recuperar. A vitória que recupera mostra o valor. A Ajuda explica a regra.

## 5. Subida de nível

Subir de nível recupera todo o HP e todo o Vigor, com o máximo já do nível novo.
