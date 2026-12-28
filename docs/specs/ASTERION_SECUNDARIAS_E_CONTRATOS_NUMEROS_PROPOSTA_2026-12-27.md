# Contratos novos e Missões Secundárias: números

**Data:** 2026-12-27. **Status:** PROPOSTA, espera a aprovação do Pedro. Nada foi programado.
**Base:** commit `9a906e3d` (main).

Cada número traz a origem:

- **Medido:** simulação com o código real (sorteio do Desbravar ou motor de combate).
- **Calculado:** conta direta com as fórmulas do jogo.
- **Proposta:** número novo, que hoje não existe em nenhuma fonte.

Termos usados:

- **XP(n):** XP para subir do nível n. **C(n):** unidade de Coroas do nível n (10 + 1,5n).
- **Rastro:** parte das lutas que traz a criatura do contrato.
- **Garantia:** número de tentativas depois do qual o resultado sai com certeza.
- **P95 (percentil 95):** pior caso razoável; só 5 em cada 100 jogadores demoram mais.

## 1. Como foi medido

- Desbravar na vila, sorteando entre os 4 Locais da Região, com `select_exploration_result`, `eligible_creature_weights`, `weighted_choice` e a regra do Rastro de `_contract_track`. 1.200 contratos por tipo e nível (800 nos testes de Elite e de três contratos juntos).
- Jogador antigo: eventos únicos já vistos. Ficaram de fora Passagem, descobertas do hub, PvPvE e eventos da Crônica.
- Derrota por categoria (Comum, Incomum, Elite): motor real, personagem típico de `scripts/sim_jogador_real.py`, 12 Caminhos, média dos estilos "normal" e "bom".
- Progressão: `scripts/sim_progressao.py`, com derrota de 15%.

## 2. Tipos de contrato

### 2.1 Regras de quantidade e chance (proposta)

| Tipo | Pede | Rastro ou chance |
|---|---|---|
| Caça (atual) | 3 Comuns ou 2 Incomuns | Rastro 50% (vigente) |
| Caça mista de duas espécies | 2 de uma espécie e 2 de outra, sem Elite | Rastro 50%, só para a espécie que ainda falta |
| Caça mista livre | 8 vitórias contra qualquer criatura da Região | Sem Rastro |
| Busca | 2 achados no Desbravar | 20% por Desbravar, garantido no 10º |
| Caça de Elite | 1 Elite | Rastro 20%, e depois de 12 Desbravares a próxima luta é a Elite |
| Narrativo curto | 2 cenas no Desbravar e entrega | 25% por Desbravar, garantido no 8º |

O achado (Busca) e a cena (Narrativo) **tomam o lugar** do resultado daquele Desbravar.

### 2.2 Desbravares até concluir (medido)

Média / P95. Cada contrato sozinho.

| Tipo | Nv.5 | Nv.15 | Nv.25 | Nv.35 | Nv.45 | Nv.55 |
|---|---|---|---|---|---|---|
| Caça | 6,9 / 13 | 6,7 / 12 | 6,4 / 12 | 6,1 / 11 | 6,2 / 11 | 9,2 / 18 |
| Mista duas | 9,8 / 18 | 9,0 / 16 | 8,9 / 15 | 8,4 / 15 | 8,3 / 14 | 13,2 / 24 |
| Mista livre (8) | 11,1 / 15 | 10,7 / 14 | 10,4 / 14 | 9,6 / 12 | 9,8 / 13 | 15,9 / 21 |
| Busca | 8,9 / 17 | 9,1 / 16 | 9,0 / 17 | 9,0 / 17 | 8,7 / 16 | 9,0 / 17 |
| Elite | 8,1 / 21 | 5,9 / 15 | 5,5 / 15 | 5,6 / 14 | 7,0 / 19 | 8,6 / 23 |
| Narrativo | 7,1 / 13 | 7,0 / 13 | 7,2 / 14 | 7,4 / 14 | 7,1 / 13 | 7,3 / 14 |

Nas Regiões de Nv.55 há menos lutas por Desbravar, por isso as caças demoram mais lá.

Médias dos seis níveis:

| Tipo | Desbravares | Lutas | Derrotas |
|---|---|---|---|
| Caça | 6,9 | 5,6 | 0,6 |
| Mista duas | 9,6 | 7,7 | 0,9 |
| Mista livre | 11,3 | 9,0 | 1,0 |
| Busca | 9,0 | 5,7 | 0,6 |
| Elite | 6,8 | 5,5 | 0,7 |
| Narrativo | 7,2 | 4,3 | 0,5 |

Alternativas testadas:

- Mista duas com 3 + 3: 12 a 20 Desbravares. Longa demais.
- Mista livre com 6: 7 a 12. Com 4: 5 a 7.
- Elite **sem Rastro**: média de 88 a 223 Desbravares. Inviável, porque Elite é só 0,7% a 2,2% das criaturas.
- Elite com Rastro 50% e sem garantia: 2,4 a 3,4. Fácil demais.

**Sem Elite elegível** nos Nv. 11, 12, 21, 22, 31, 32, 41, 42, 51, 52 e 53 (medido): o quadro não deve oferecer contrato de Elite nesses níveis.

### 2.3 Recompensa (proposta; valores calculados)

| Tipo | XP | Coroas | XP mínimo |
|---|---|---|---|
| Caça | 8% de XP(n) | 0,75 × C(n) | 23 (vigente) |
| Mista duas | 10% | 0,95 × C(n) | 29 |
| Mista livre | 8% | 0,75 × C(n) | 23 |
| Busca | 9% | 0,85 × C(n) | 26 |
| Elite | 9% | 0,90 × C(n) | 26 |
| Narrativo | 8% | 0,75 × C(n) | 23 |

- O mínimo segue a proporção: 23 × percentual ÷ 8, com `round_half_up` (arredonda 0,5 para cima). Sem isso, no Nv.5 todos pagariam os mesmos 23 XP.
- Vale a regra atual: nível fixado no aceite e limitado ao máximo da Região.
- Sem item e sem material.

XP / Coroas por contrato:

| Tipo | Nv.5 | Nv.15 | Nv.25 | Nv.35 | Nv.45 | Nv.55 |
|---|---|---|---|---|---|---|
| Caça | 23 / 13 | 26 / 24 | 38 / 36 | 50 / 47 | 62 / 58 | 74 / 69 |
| Mista duas | 29 / 17 | 33 / 31 | 48 / 45 | 63 / 59 | 78 / 74 | 93 / 88 |
| Mista livre | 23 / 13 | 26 / 24 | 38 / 36 | 50 / 47 | 62 / 58 | 74 / 69 |
| Busca | 26 / 15 | 30 / 28 | 43 / 40 | 57 / 53 | 70 / 66 | 84 / 79 |
| Elite | 26 / 16 | 30 / 29 | 43 / 43 | 57 / 56 | 70 / 70 | 84 / 83 |
| Narrativo | 23 / 13 | 26 / 24 | 38 / 36 | 50 / 47 | 62 / 58 | 74 / 69 |

### 2.4 Equilíbrio: XP das lutas do caminho somado ao contrato (medido)

XP total por Desbravar. A Elite ainda pode soltar mais saque, que não entra na conta.

| Tipo | Nv.5 | Nv.15 | Nv.25 | Nv.35 | Nv.45 | Nv.55 | Média | XP total por contrato (média) |
|---|---|---|---|---|---|---|---|---|
| Caça | 9,3 | 10,6 | 13,0 | 16,3 | 17,5 | 13,2 | 13,3 | 92 |
| Mista duas | 8,9 | 10,4 | 12,6 | 15,5 | 17,1 | 12,0 | 12,7 | 120 |
| Mista livre | 8,0 | 9,3 | 11,0 | 13,4 | 14,0 | 9,6 | 10,9 | 120 |
| Busca | 7,5 | 8,5 | 10,4 | 12,7 | 13,9 | 13,4 | 11,1 | 99 |
| Elite | 10,3 | 14,1 | 17,4 | 20,8 | 19,1 | 16,5 | 16,4 | 109 |
| Narrativo | 7,5 | 8,5 | 10,5 | 12,8 | 14,3 | 14,1 | 11,3 | 81 |

Leitura:

- **Melhor por Desbravar:** Elite. Em troca, tem o P95 mais longo, pede até 3 Poções por luta e só há 1 por dia.
- **Melhor por vaga do dia:** Mista duas e Mista livre.
- **Caça** continua a segunda melhor por Desbravar e é a mais curta.
- **Busca e Narrativo** nunca lideram em número. A vantagem deles é ter menos lutas, menos derrotas e menos gasto de Poção e Vigor.
- Nenhum tipo é o melhor nas duas medidas ao mesmo tempo.

### 2.5 Travas propostas contra abuso

1. No máximo **1 contrato de Elite** e **1 de Mista livre** por dia.
2. A Mista livre avança junto com os outros (cada vitória conta para todos, como o código já faz). Por isso ela quase não pede esforço extra quando há outra caça ativa, e paga só 8%.
3. O Rastro da Elite acaba na primeira Elite vencida, então não dá para repetir Elites com o mesmo contrato.
4. Achados e cenas usam esta ordem: história principal, depois Secundária, depois contrato. No máximo um por Desbravar.
5. Abandonar hoje libera a vaga (o código conta só contratos aceitos, em andamento, concluídos e resgatados). A garantia zera ao abandonar, o que só prejudica o jogador.

### 2.6 Três contratos juntos (medido)

Média / P95 de Desbravares para terminar os três.

| Combinação | Nv.5 | Nv.25 | Nv.55 |
|---|---|---|---|
| 3 Caças | 16,9 / 26 | 15,7 / 24 | 23,0 / 35 |
| 2 Caças + Livre | 13,4 / 21 | 12,4 / 19 | 18,2 / 28 |
| Mista duas + Livre + Elite | 13,7 / 23 | 11,6 / 17 | 18,3 / 28 |
| Mista duas + Busca + Elite | 15,2 / 25 | 13,3 / 19 | 18,5 / 29 |
| Caça + Busca + Narrativo | 13,1 / 20 | 12,9 / 19 | 14,7 / 22 |
| Livre + Busca + Narrativo | 15,5 / 19 | 15,1 / 19 | 20,0 / 25 |

## 3. Impacto de 3 contratos por dia (calculado)

"Hoje" são 3 Caças. "Médio" é a média simples dos 6 tipos. "Melhor" é Mista duas + Elite + Busca.

O "médio" ignora as travas de 1 por dia. No "melhor", com 1 Elite e Mista duas repetida, o total é o mesmo ou 1 ponto maior (até 29%).

| | Hoje | Médio | Melhor |
|---|---|---|---|
| XP do dia, em % de XP(n) | 24% | 26% | 28% a 29% |
| Coroas do dia | 2,25 × C(n) | 2,48 × C(n) | 2,70 a 2,80 × C(n) |
| Coroas no Nv.5 | 39 | 43 | 45 a 50 |
| Coroas no Nv.25 | 108 | 118 | 130 a 133 |
| Coroas no Nv.55 | 207 | 229 | 249 a 259 |

A linha de XP em % não vale abaixo do Nv.13, onde o XP mínimo manda.

Dias até o Nv.60. O cenário "melhor" foi simulado com 29 pontos e 2,80 × C(n), o teto.

| Perfil | Hoje | Médio | Melhor |
|---|---|---|---|
| Casual | 140,0 | 134,6 (−4%) | 127,3 (−9%) |
| Ativo | 53,5 | 52,4 (−2%) | 50,7 (−5%) |
| Dedicado | 21,1 | 20,9 (−1%) | 20,5 (−3%) |

- A renda total de Coroas até o Nv.60 muda pouco (+0,5% a +1,4%), porque o jogador também sobe mais rápido e joga menos dias. **A renda por dia** dos contratos sobe até 24%.
- O simulador supõe 2 contratos por dia para o casual, com 10 lutas. Com contratos mais longos ele pode não terminar os 2, então o ganho dele tende a ser menor.
- `SOURCE_AUTHORITY.md` registra que os 8% dos Contratos foram mantidos pelas fases de balanceamento. A Caça continua em 8%; os percentuais acima de 8% são mudança nova.

## 4. Elite: vitória solo (medido)

96 lutas por nível e estilo, personagem típico, 3 Poções.

| Nível | Estilo "normal" | Estilo "bom" |
|---|---|---|
| 5 | 62% | 78% |
| 15 | 91% | 96% |
| 25 | 92% | 96% |
| 35 | 90% | 99% |
| 45 | 46% | 91% |
| 55 | 64% | 98% |

"Normal" ataca, usa Arte de dano e Poção. "Bom" escolhe a melhor ação a cada vez. A amostra é pequena (margem de cerca de 10 pontos) e não substitui teste com jogadores. No Nv.45 a Elite é dura para quem joga no automático. No Nv.5 a Incomum (50% a 69%) saiu mais difícil que a Elite, com 48 lutas; vale conferir à parte.

## 5. Missões Secundárias

### 5.1 Chance de achar a cena (calculado)

| Regra | 1 cena: média / P95 | 2 cenas: média / P95 |
|---|---|---|
| 10%, sem garantia | 10,0 / 29 | 20,0 / 46 |
| 10%, garantida na 15ª | 7,9 / 15 | 15,9 / 30 |
| 20%, garantida na 10ª | 4,5 / 10 | 8,9 / 17 |
| **25%, garantida na 8ª (proposta)** | **3,6 / 8** | **7,2 / 13** |

Os 10% do roteiro **não servem**: sem garantia, 1 em cada 20 jogadores passaria de 29 Desbravares por uma cena. A proposta usa a mesma regra da história principal.

Para não atrasar a história: primeiro rola a história. A Secundária só rola se a história não apareceu naquele Desbravar. Só uma Secundária procura cena por vez.

### 5.2 Recompensa por missão (calculado)

25% de XP(n) e 0,5 × C(n), decisão do Pedro. O nível de referência segue `domain/story.py`: 10 × (Região − 1) + 1, 7 ou 10 (essa escolha de nível é proposta). Arredondamento igual ao da história (para cima).

| Região | Missão 1 | Missão 2 | Missão 3 |
|---|---|---|---|
| 1 | Nv.1: 30 XP, 6 | Nv.7: 53 XP, 11 | Nv.10: 63 XP, 13 |
| 2 | Nv.11: 68 XP, 14 | Nv.17: 90 XP, 18 | Nv.20: 100 XP, 20 |
| 3 | Nv.21: 105 XP, 21 | Nv.27: 128 XP, 26 | Nv.30: 138 XP, 28 |
| 4 | Nv.31: 143 XP, 29 | Nv.37: 165 XP, 33 | Nv.40: 175 XP, 35 |
| 5 | Nv.41: 180 XP, 36 | Nv.47: 203 XP, 41 | Nv.50: 213 XP, 43 |
| 6 | Nv.51: 218 XP, 44 | Nv.57: 240 XP, 48 | Nv.60: 250 XP, 50 |

O segundo número de cada célula são as Coroas.

**As 18 somam 2.562 XP e 516 Coroas.** São 7,9% dos 32.600 XP do Nv.1 ao 60. Para comparar, a história principal soma 6.615 XP (20,3%) e 1.485 Coroas.

Efeito nos dias até o Nv.60, fazendo as 18:

| Perfil | Hoje | Com as 18 | Contratos no "melhor" e as 18 |
|---|---|---|---|
| Casual | 140,0 | 129,0 (−8%) | 117,3 (−16%) |
| Ativo | 53,5 | 48,9 (−9%) | 46,4 (−13%) |
| Dedicado | 21,1 | 19,1 (−9%) | 18,6 (−12%) |

## 6. Perguntas para o Pedro

1. **Recompensas por tipo.** (a) A tabela da seção 2.3, até 10% (**recomendado**). (b) Todos em 8%: não muda o ritmo, mas os tipos longos ficam piores. (c) Mesma tabela com 1 ponto a menos em cada tipo novo (mínimo 8%), se o ritmo de nível preocupar.
2. **Travas de 1 Elite e 1 Mista livre por dia.** (a) Sim (**recomendado**). (b) Sem trava.
3. **Chance da Secundária.** (a) 25% com garantia na 8ª (**recomendado**). (b) 20% com garantia na 10ª. (c) 10% do roteiro (não recomendado).
4. **Cenas do Narrativo curto.** (a) 2 cenas, 8% (**recomendado**). (b) 1 cena: cai para 3,6 Desbravares, e a recompensa precisaria cair para cerca de 4% a 5%.

## 7. Incertezas

- Os tempos supõem jogador que já viu os eventos únicos. Quem é novo na Região tem resultados um pouco diferentes.
- O Narrativo foi medido sem luta nas escolhas. Uma escolha com luta soma cerca de 1 luta.
- Se as regras finais mudarem a quantidade de cenas ou achados, as recompensas precisam ser revistas.
- A progressão é uma conta média com premissas do simulador, não dados de jogadores.
- As 516 Coroas das Secundárias não entraram na simulação de renda (são cerca de 2% dela).
