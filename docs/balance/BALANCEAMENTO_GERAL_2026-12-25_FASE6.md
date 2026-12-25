# Balanceamento geral, 6ª fase (2026-12-25)

**Situação:** implementado no ramo `feat/balanceamento-geral-5` (v1.135). Não publicado.
Continua `BALANCEAMENTO_GERAL_2026-12-25_FASE5.md` e já contém os PRs 488 a 494 (Poções v1.132, Refúgio, Ato 2 e itens de Flagelo).

## 1. O que mudou

**Removido:** dificuldades Fraturada e Ruptura das Masmorras. O banco do beta tinha 28 Masmorras e 1 sala, todas `stable`; a fila de Masmorra (`dungeon_match_queue`) não foi contada. O evento Ruptura do Véu continua.

**Efeitos Lendários:** a main os retirou do jogo (`docs/DECISIONS.md`, PR 490). Os ajustes desta fase neles foram descartados.

### Talentos (19)

| Talento | Antes | Depois |
|---|---|---|
| Instinto Rápido, Passo do Caçador, Passo Entre Fios, Passos do Destino, Clarão Ágil | +5% AGI | +8% AGI |
| Ritmo de Guarda | Retaliação dá +5% AGI até o próximo turno | +4% AGI fixo; Retaliação dá +10% por 2T |
| Guarda Preparada | próxima Barreira +6% | Defender que reduz Dano Direto dá Barreira de 4% do HP por 2T |
| Firme sob Impacto | +5% DEF por 1T | +10% DEF por 2T |
| Passos da Sombra, Ritmo Predatório, Alternância Fluida, Leitura dos Sinais | +5% AGI por 1T | +10% AGI por 2T |
| Alternância Radiante | +4% por 1T | +10% por 2T |
| Sequência Profética | +3% por 1T | +10% por 2T |
| Leitura de Movimento | +5% AGI por 1T | +4% AGI fixo; +10% por 2T ao reduzir a AGI do alvo |
| Recuo Instintivo | +8% DEF por 1T | +20% DEF por 3T |
| Ruptura Profunda | +5% de dano só contra dano contínuo | +3% sempre; +6% contra dano contínuo ou debuff |
| Cura Prudente | +10% de cura com HP em 40% ou menos | +15% com HP em 60% ou menos |
| Fluxo Restaurador | +4% DEF por 1T | +10% DEF por 2T |

### Artes (7)

| Arte | Antes | Depois |
|---|---|---|
| Ruptura da Trama | 80% em área | 80%, ou 120% contra um só inimigo |
| Voleio | 75% em área | 75%, ou 120% contra um só inimigo |
| Geada Tecida | 90% e −15% AGI | 105% e −20% AGI |
| Marca da Morte | 80%, recarga 4 | 120%, recarga 3 |
| Passo Velado | +15% Esquiva por 1T e +10% Crítico | +25% Esquiva por 2T e +25% Crítico |
| Selo da Penitência | 100% | 125% |
| Fixar Alvo | 100% | 115% |

### Raças

| Raça | Antes | Depois |
|---|---|---|
| Remanescente | +1,5% em HP, ATQ, DEF e AGI | +1% |
| Velado | estende buffs e encurta debuffs | o mesmo, e +2% de Esquiva |
| Cinéreo | Defender 52% | o mesmo, e +3% de DEF |
| Hemário | Vampirismo 12%, teto de 3% do HP | 10%, teto de 2,5% |
| Alvorano | sem mudança | sem mudança |

### Outros

| Assunto | Antes | Depois |
|---|---|---|
| Agilidade contra monstros | não mudava o dano | mais AGI que o comum do nível reduz o Dano Direto recebido, até −12%; menos AGI aumenta, até +6% |
| Barreira própria do Rúnico no PvP | 50% do valor | 30% |
| Antídoto e Purificação | só limpavam | também curam 10% do HP Máximo |
| Ruptura do Véu abaixo do Nv. 30 | sem ajuda | amparo por nível (`VEU_LOW_LEVEL_AID` 2,20) |
| Crônica I, 8 Encontros | nunca medidos | HP e ATQ próprios por Encontro (`CHRONICLE_ENCOUNTER`) e ATQ por nível (0,95 no Nv. 5, 1,15 no Nv. 10, 1 a partir do Nv. 30) |
| Arena, Caminhos | tabela da 5ª fase | refeita em 11 níveis |
| Batalha de Guildas | uma tabela para times | 1x1, 2x2 e 3x3 com tabela própria, e referência no Nv. 45 |
| PvPvE 1x1 | mesmo ajuste dos times | tabela própria em 7 níveis |

## 2. Medições

A validação usou sorteio diferente do da calibração. "Normal" joga de forma simples; "bom" escolhe a melhor ação.

**PvP, faixa das médias de vitória (%):**

| Modo | Antes | Depois | Amostra |
|---|---|---|---|
| Arena Nv. 15 | não medido | 44 a 55 | 1.056 lutas |
| Arena Nv. 30 | 43 a 56 | 42 a 57 | 1.056 |
| Arena Nv. 45 | não medido | 40 a 59 | 1.056 |
| Arena Nv. 60 | 39 a 58 | 41 a 55 | 1.056 |
| Arena Nv. 60, Épico +6 | 35 a 65 | 40 a 64 | 792 |
| Rúnico contra Bastião, Nv. 60 | 81 a 94 | 54 | 100 |
| Guildas 1x1, Nv. 25, 45 e 60 | 40 a 59 | 37 a 64 | 660 por nível |
| Guildas 2x2, Nv. 20, 30, 45 e 60 | 37 a 59 | 38 a 58 | 400 a 500 por nível |
| Guildas 3x3, Nv. 20, 30, 45 e 60 | 41 a 64 | 41 a 62 | 400 a 500 por nível |
| Conjurador no Nv. 30, 2x2 e 3x3 | 37 e 64 | 46 e 49 | 151 e 235 lutas dele |
| PvPvE 1x1, Nv. 15 | 38 a 66 | 41 a 60 | 400 |
| PvPvE 1x1, Nv. 30, 45 e 60 | 38 a 66 | 38 a 61 | 600 por nível |
| PvPvE 2x2, Nv. 30 e 60 | não separado | 43 a 62 | 400 por nível |
| PvPvE 3x3, Nv. 15, 30 e 60 | não medido | 39 a 67 | 300 por nível |
| PvPvE 4x4, Nv. 30 e 60 | não medido | 35 a 57 | 200 por nível |

Pares: 14 suspeitos da Arena e 9 do duelo das Guildas foram repetidos com 100 lutas cada; o maior deu 65%. Os demais pares têm só 10 a 16 lutas (erro de 12 a 16 pontos). Com Épico +6, 5 pares suspeitos repetidos com 100 lutas: o maior deu 73% (Bastião contra Inquisidor).

**Raças na Arena, contra o Velado (144 lutas por Raça e nível):** Nv. 30, de +4 a +10 pontos; Nv. 60, de 0 a +2 (antes, até +17).

**Talentos no PvE (Nv. 60, 48 lutas):** os 19 rendem de +0,3 a +4,8 pontos de vida que sobra (antes, 0). Fluxo Restaurador, Recuo Instintivo e Cura Prudente (+0,3 a +0,5) ainda rendem pouco.

**Artes no PvE (Nv. 60, 32 lutas; vida que sobra contra o trio usual, com o erro):** Passo Velado +6,1 (2,6) no Carrasco e +10,6 (2,6) no Sabotador; Voleio +8,0 (1,7) no Rastreador e −0,6 (0,9) no Atirador; Selo da Penitência +6,0 (1,9); Ruptura da Trama +3,0 (1,7) e +2,5 (3,4); Geada Tecida +1,9 (2,4) e +2,6 (3,6); Fixar Alvo +0,9 (1,2); Marca da Morte −0,8 (2,0).

**Crônica I, sozinho, vitórias normal/bom:** Nv. 5, 86/97 (192 lutas); Nv. 10, 80/96 (192); Nv. 30 e 60, 81/97 (192 ao todo). Chefes no Nv. 10 com 2, 3 e 4 jogadores (32 lutas cada): 62/94, 94/100 e 94/97. Antes, 7 Encontros davam 100% e o Encontro 4 dava 0% sozinho. O Encontro 6 é o mais duro (Nv. 10: 50/92; Nv. 20: 50/100).

**Prólogo:** 100% (24 lutas). **Chefes de campanha das Regiões:** 100%, 8 a 14 rodadas (12 lutas); hoje nenhuma luta do jogo os usa.

**Eventos mundiais (8 lutas por caso; 1, 3, 5 e 10 jogadores):** 100% de vitória, 1 a 2 quedas por jogador.

**Ruptura do Véu (4 grupos por caso), Nv. 10 a 30:** 5 jogadores, 97 para 47 min; 3, 52; 8, 46; 20, 56.

**Flagelos:** 5 jogadores, 12 a 15 min; 3, 21 a 27; 8, 10 a 12; 20, 8 a 11.

**Antídoto e Purificação:** o dano contínuo pendente valia 5 a 9% do HP (160 lutas por nível, 6 níveis), menos que um turno. Daí a cura de 10%.

**Remedição do PvE, antes e depois, com o mesmo sorteio (normal/bom):**

| Sistema | Antes | Depois | Amostra |
|---|---|---|---|
| Desbravar solo, derrotas | 9 a 25% / 3 a 12% | 9 a 23% / 3 a 10% | 192 lutas por nível, 8 níveis |
| Desbravar com 2 jogadores, vitórias | 84/88 | 81/90 | 96 lutas |
| Desbravar com 3 jogadores | 81/90 | 84/89 | 96 |
| Desbravar com 4 jogadores | 82/92 | 84/91 | 96 |
| Expedição, 3 e 4 jogadores | 58 a 83 / 79 a 100 | 62 a 83 / 71 a 100 | 24 por caso |
| Juramento, 3 jogadores | 58/79 | 56/75 | 96 |
| Juramento, 4 jogadores | 59/78 | 57/77 | 96 |
| Covil Nv. 8, sozinho | 89/100 | 89/100 | 96 |
| Covil Nv. 8, em dupla | 70/91 | 61/95 | 96 |

Expedição e Juramento com 4 jogadores, covil no Nv. 10 e Desbravar em grupo foram medidos antes do conserto do arredondamento da Agilidade, que só tira dano de golpes pequenos: hoje podem estar um pouco mais fáceis, nunca mais difíceis.

**Erro achado e corrigido nesta remedição:** a Agilidade arredondava o golpe do monstro sempre para cima. Com golpes pequenos, +2% virava +12%, e a Masmorra 1 sozinho caía de 71% para 8% de vitória. Agora arredonda para o valor mais próximo.

**Matriarca do Berço (Ato 2, chefe novo da main; 32 lutas por caso):** igual à main. Nv. 18 sozinho, 66/94 para 62/94; com 2, 78/91 para 84/88; com 4, 97/88 para 97/94. No Nv. 20, 100% nos dois.

**Provação de Classe (12 lutas por caso):** normal 58 a 100%, bom 83 a 100%.

**Eventos da Crônica (`compasso`, 12 eventos, 1 e 5 jogadores, 6 lutas por caso):** 100% de vitória, cerca de 1 queda por jogador.

**Masmorras, 12, com 1 a 4 jogadores (24 lutas por caso, mesmo sorteio):** a dificuldade ficou como antes. Médias de vitória sozinho, normal/bom: 41/83 para 43/86. A 3ª foi repetida com 96 lutas: sozinho 26/73 para 27/71, em dupla 55/76 para 45/76, com 3 jogadores 79/90 para 60/88.

## 3. Tudo que tem número de combate

| Sistema | Marcação |
|---|---|
| Agilidade | medido e mudado |
| Bloqueio, Precisão, Crítico, Esquiva, Dano Crítico, mitigação | medido na 5ª fase; sem mudança |
| Runas e Encantamentos | medido na 5ª fase; sem mudança |
| Raças | medido e mudado (Alvorano só medido) |
| Talentos | 19 medidos e mudados; os demais medidos na 5ª fase |
| Artes | 7 medidas e mudadas; as demais medidas na 5ª fase |
| Efeitos Lendários | retirados do jogo |
| Aprimoramento e raridade | medido na 5ª fase; a tabela de raridade não mudou |
| Desbravar solo | medido |
| Desbravar em grupo | medido |
| Masmorras, 1 a 4 jogadores | medido; sem mudança própria |
| Dificuldades Fraturada e Ruptura | removidas |
| PvPvE 1x1 | medido e mudado |
| PvPvE 2x2, 3x3 e 4x4 | medido |
| Arena e Duelo, Caminhos | medido e mudado |
| Arena, Classe sem Caminho | não remedido nesta fase (medido na 5ª) |
| Batalha de Guildas 1x1, 2x2 e 3x3 | medido e mudado |
| Flagelos | medido |
| Ruptura do Véu | medido e mudado |
| Eventos mundiais comuns | medido |
| Eventos mundiais, versão da Crônica (`compasso`) | medido |
| Expedição, Juramento, covil da história e Matriarca do Berço | medido |
| Provação de Classe | medido |
| Lutas da Crônica I | medido e mudado |
| Chefes de campanha das Regiões | medido; nenhuma luta do jogo os usa hoje |
| Prólogo | medido |
| Missões em dupla | medido pelo covil e pelos Chefes da Crônica; não há outra luta em dupla ligada |
| Antídoto e Purificação | medido e mudado |
| Poções | não mexido (outra conversa) |
| Curas por dano, status base das Classes e Caminhos | medido na 5ª fase |
| Marcas de Legado | sem efeito de combate |

## 4. Limites

- Várias médias de PvP ainda saem de 45 a 55%: Arena de 40 a 59, Épico +6 de 40 a 64, PvPvE de 35 a 67.
- Marca da Morte, Fixar Alvo e Voleio no Atirador empatam com o trio usual contra monstros.
- Fluxo Restaurador, Recuo Instintivo e Cura Prudente rendem pouco.
- Na Arena do Nv. 30, Remanescente e Alvorano ainda vencem 10 pontos a mais que o Velado.
- Masmorra 3 com 3 jogadores comuns ficou mais dura (79% para 60%); para quem joga bem, igual.
- São simulações: falta sentir o jogo no bot beta.
