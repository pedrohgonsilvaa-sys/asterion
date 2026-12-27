# Balanceamento geral, 7ª fase (2026-12-26)

**Situação:** implementado no ramo `feat/balanceamento-geral-6` (v1.139). Não publicado.
Continua `BALANCEAMENTO_GERAL_2026-12-25_FASE6.md` e já contém a main com os Atos 3, 4 e 5 da história.

## 1. O que mudou

### Talentos e Artes

| Nome | Antes | Depois |
|---|---|---|
| Recuo Instintivo | HP em 40% ou menos: +20% DEF por 3T | HP em 60% ou menos: +30% DEF por 4T |
| Cura Prudente | +15% de cura | +25% de cura |
| Fluxo Restaurador | dispara ao curar | dispara também com Barreira que consome Fulgor |
| Marca da Morte | 120% | 145% |
| Fixar Alvo | 115% | 130% |
| Voleio | 75% em área, 120% contra um só | 80% em área, 130% contra um só |

### Masmorras (HP / ATQ do Chefe)

| Masmorra | Antes | Depois |
|---|---|---|
| Todas, com 4 jogadores | 1,20 / 1,28 | 1,16 / 1,23 |
| 3ª, com 3 | 1 / 1 | 0,97 / 0,97 |
| 6ª, com 3 | 1 / 1 | 0,90 / 0,92 |
| 6ª, com 4 | 1 / 1 | 0,93 / 0,93 |
| 7ª, sozinho | 1 / 1 | 0,87 / 0,88 |

Os ajustes por Masmorra ficam em `DUNGEON_BOSS_TUNING` e multiplicam a tabela geral.

### Tabelas de PvP

Todas refeitas: Arena (Caminho e Classe sem Caminho), Guildas 1x1, 2x2 e 3x3, PvPvE 1x1, 2x2 e 3x3/4x4. O PvPvE em time tinha um número único por Caminho e passa a ter um por nível. As tabelas da Arena e do duelo das Guildas têm 17 níveis, com degraus onde uma Arte nova abre (12 e 22).

### Dois erros corrigidos

- **Escudo dos 6 Flagelos** nascia com os números de Foco (ATQ 6, DEF 4). Agora nasce com os de escudo (HP 16, DEF 6). Peças que já caíram mantêm os números gravados.
- **Alfa Cinéreo em caçada de grupo** quebrava a luta ao procurar um jogador que só existe na luta solo.

## 2. Medições

A validação usou sorteio diferente do da calibração. "Normal" joga de forma simples; "bom" escolhe a melhor ação.

### PvP

**Mudança no medidor.** Até a 6ª fase, cada Caminho lutava sempre com as mesmas peças e o mesmo trio de Artes. As tabelas ficavam certas só para aquele personagem. Agora cada luta sorteia as peças (24 conjuntos), o estilo de Talento (3) e o trio de Artes (os 4 que mais rendem). Por isso os números "antes" da 6ª fase não são comparáveis um a um: com peças sorteadas, a Arena da 6ª fase ia de 31 a 65%.

| Modo | 6ª fase (relatório) | 6ª fase, com peças sorteadas | 7ª fase | Médias entre 40 e 60% | Amostra |
|---|---|---|---|---|---|
| Arena | 40 a 59 | 31 a 65 | 37 a 63 | 98% | 43.560 lutas, 33 níveis |
| Arena, Épico +6 | 40 a 64 | 36 a 61 (Nv. 60) | 34 a 61 | 98% | 43.560, 33 níveis |
| Guildas 1x1 | 37 a 64 | 32 a 69 | 39 a 60 | 100% (1 em 39) | 27.720, 21 níveis |
| Guildas 2x2 | 38 a 58 | 33 a 66 | 39 a 60 | 99% | 9.000, 10 níveis |
| Guildas 3x3 | 41 a 62 | não medido | 41 a 63 | 98% | 7.000, 10 níveis |
| PvPvE 1x1 | 38 a 61 | 38 a 67 | 38 a 60 | 99% | 14.520, 11 níveis |
| PvPvE 2x2 | 43 a 62 | 42 a 61 | 42 a 58 | 100% | 7.200, 8 níveis |
| PvPvE 3x3 | 39 a 67 | 43 a 60 | 42 a 58 | 100% | 5.600, 8 níveis |
| PvPvE 4x4 | 35 a 57 | não medido | 42 a 58 | 100% | 3.000, 6 níveis |

- De 80 a 93% das médias estão entre 45 e 55%. Cada média tem erro de cerca de 3 pontos, então parte do que sai dessa faixa é sorte.
- Somando todos os níveis, nenhum Caminho sai de 47 a 54% em nenhum modo.
- **Pares da Arena:** os 56 que chegaram a 85% com 20 lutas, e Bastião contra Inquisidor, foram repetidos com 100. Os que deram 80% (cerca de 2 desvios de sorte acima de 60%) não foram repetidos. O maior deu 69% (Bastião contra Agoureiro, Nv. 10, Épico +6). Bastião contra Inquisidor no Nv. 60 com Épico +6 foi de 73% para 50%.

**Arena sem Caminho (900 lutas por nível, 13 níveis):** antes, 26 a 80% no Nv. 10, 21 a 89% no Nv. 9 e 18 a 74% no Nv. 20. Depois, 41 a 58%, menos no Nv. 9 (40 a 57, com um par em 77%) e no Nv. 12 (42 a 61).

**Raças na Arena, contra o Velado:** todas de 46 a 51% (720 lutas por Raça no Nv. 30, erro de 1,9 ponto; 480 no Nv. 15 e no 60). Os 10 pontos da 6ª fase eram sorte. Nada mudou.

### Masmorras (vitória normal/bom)

| Caso | Antes | Depois | Lutas por caso |
|---|---|---|---|
| 3ª, com 3 | 54 a 57 / 77 a 79 | 78 / 87 a 90 | 120 |
| 6ª, com 3 | 8 / 50 | 78 / 92 | 120 |
| 7ª, sozinho | 8 a 17 / 60 a 67 | 43 / 80 | 120 |
| 12 Masmorras, com 4 | 5ª e 6ª em 0% no jogo normal | média 59 / 89 | 24 |
| 1ª a 3ª, sozinho | sem mudança | 100/100, 77/97, 48/90 | 60 |
| 1ª a 3ª, em dupla | sem mudança | 98/100, 50/88, 50/70 | 60 |

A montagem agora usa a função real do jogo (fases, Pressão e apoios), por isso o "antes" difere do relatório da 6ª fase.

### Talentos e Artes contra monstros (Nv. 60, 96 lutas; pontos de vida que sobram, com o erro)

| Nome | Antes | Depois |
|---|---|---|
| Recuo Instintivo | +0,3 a +0,5 | +0,5 (0,2) no Atirador, +2,0 (0,3) no Rastreador |
| Cura Prudente | +0,3 a +0,5 | +1,9 e +2,1 (0,8) |
| Fluxo Restaurador | +0,1 a +0,3 no Guardião, +0,2 a +1,8 no Inquisidor | +0,4 (0,2) e +1,9 (0,4) |
| Marca da Morte, contra o trio comum | −2,2 | +1,0 (1,1) |
| Fixar Alvo | empatava | entra no melhor trio |
| Voleio no Rastreador | já era bom | +3,9 (1,2) |
| Voleio no Atirador | −0,6 (0,9) na 6ª fase | +1,2 (1,4): ainda empata |

### Runas, Encantamentos, aprimoramento e raridade

- **Runas e Encantamentos** (Raro completo, 576 lutas): contra monstros, de +0,8 a +4,9 pontos de vida; na Arena, de +6 a +13 pontos de vitória. Nenhum é inútil nem obrigatório.
- **Aprimoramento e raridade**, contra Raro +3: +0 perde 8 a 18 pontos na Arena; +10 ganha 25 a 29; Comum perde 11 a 24; Épico ganha 10 a 13; Lendário, 22 a 24; Mítico, 27. A subida é gradual. Nada mudou.

### Itens de Flagelo

252 modelos e 5.904 comparações: depois do conserto do Escudo, os números são os mesmos das peças comuns de mesmo nível e raridade. Não há bônus de conjunto. A vantagem é a raridade que cai (20% Raro, 60% Épico, 19% Lendário, 1% Mítico).

### Outros modos (vitória normal/bom, salvo indicação)

| Modo | Resultado | Amostra |
|---|---|---|
| Desbravar solo, Nv. 5 a 15, derrotas | comum 12/4, incomum 31/13, elite 28/12 | cerca de 11.500 lutas |
| Desbravar com 2, 3 e 4 | 85/85, 90/98, 86/98 | 384 por tamanho |
| Juramento com 4 | 58/80 | 96 |
| Expedição com 4 | 72/93 | 96 |
| Covil do Ato 1 no Nv. 10 | 100% em todos os tamanhos (o covil é feito para o Nv. 8) | 96 |
| Covil do Ato 3 no Nv. 28, com 1, 2, 3 e 4 | 54/100, 46/83, 38/88, 21/75 | 24 por caso |
| Covil do Ato 4 no Nv. 38, com 1, 2, 3 e 4 | 54/100, 46/79, 62/83, 58/96 | 24 por caso |
| Covil do Ato 5 no Nv. 48, com 1, 2, 3 e 4 | 29/92, 21/79, 4/96, 0/79 | 24 por caso |

### Moedas e preços (nada mudou)

- **Exploração:** nenhuma das 2.686 combinações de receita e nível dá lucro; comprar e desmontar sempre perde. 972 combinações não têm preço de venda e ficaram de fora.
- **Caro:** na 1ª Região (Nv. 1 a 10), o jogador completa só 14 a 27% do pacote de compras. Depois disso chega perto de 100% (73% nos Confins para o jogador casual).
- **Poções:** o casual gasta perto de metade da renda nelas, e mesmo assim fica sem Poção em 7 a 32% das vezes em que queria uma. O ativo, em 42 a 70%; o dedicado, em 46 a 77%.

### Fila de Masmorra no beta (só leitura, 2026-12-25)

`dungeon_match_queue` vazia. `dungeon_runs` com 28 registros e `dungeon_lobbies` com 1, todos `stable`. Nada com Fraturada ou Ruptura. Nada foi apagado.

## 3. Tudo que tem número de combate

| Sistema | Marcação |
|---|---|
| Arena e Duelo, Caminhos | medido e mudado |
| Arena, Classe sem Caminho | medido e mudado |
| Batalha de Guildas 1x1, 2x2 e 3x3 | medido e mudado |
| PvPvE 1x1, 2x2, 3x3 e 4x4 | medido e mudado |
| Raças | medido; sem mudança |
| Talentos | 3 medidos e mudados; os demais medidos na 5ª e na 6ª fase |
| Artes | 3 medidas e mudadas; as demais medidas na 5ª e na 6ª fase |
| Runas e Encantamentos | medido; sem mudança |
| Aprimoramento e raridade | medido; sem mudança |
| Itens de Flagelo | medido; Escudo corrigido |
| Masmorras, 1 a 4 jogadores | medido; 3ª, 6ª, 7ª e todas com 4 jogadores mudadas |
| Desbravar solo | medido do Nv. 5 ao 15; os outros níveis, na 6ª fase |
| Desbravar em grupo | medido; erro do Alfa Cinéreo corrigido |
| Expedição e Juramento | com 4 jogadores, medido; os outros tamanhos, na 6ª fase |
| Covil do Ato 1 | medido; sem mudança |
| Covil do Ato 2 (Matriarca do Berço) | medido na 6ª fase |
| Covis dos Atos 3, 4 e 5 | medido; sem mudança |
| Agilidade | medido e mudado na 6ª fase |
| Bloqueio, Precisão, Crítico, Esquiva, Dano Crítico, mitigação | medido na 5ª fase |
| Flagelos, Ruptura do Véu, eventos mundiais e versão da Crônica (`compasso`) | medido na 6ª fase |
| Lutas da Crônica I, Prólogo, Provação de Classe | medido na 6ª fase |
| Chefes de campanha das Regiões | medido na 6ª fase; as lutas da história usam os covis |
| Antídoto e Purificação | medido e mudado na 6ª fase |
| Poções | não mexido, por regra desta fase |
| Curas por dano, status base das Classes e Caminhos | medido na 5ª fase |
| Efeitos Lendários; dificuldades Fraturada e Ruptura | retirados do jogo |
| Marcas de Legado | sem efeito de combate |

## 4. Limites

- **Voleio no Atirador** ainda empata com o trio comum contra monstros.
- **Covil do Ato 5** está duro demais para grupo comum: 4% com 3 jogadores e 0% com 4. É conteúdo novo de outra etapa e não foi mudado.
- **Masmorra 12** segue a mais dura (17/58 sozinho, 25/38 com 4). A 2ª, a 5ª, a 9ª e a 10ª também são duras para grupo comum.
- **Arena com Épico +6:** o Agoureiro fica fraco em alguns níveis (35 a 39% nos Nv. 10, 12, 30 e 35). Com itens comuns, não.
- **Guildas 3x3 no Nv. 35:** Conjurador 63% e Invocador 62%.
- **Covil do Ato 1** é fácil para quem chega no Nv. 10.
- As tabelas valem para quem usa um dos bons trios de Artes. Quem usa Artes fracas perde mais, e isso é esperado.
- São simulações: falta sentir o jogo no bot beta.
