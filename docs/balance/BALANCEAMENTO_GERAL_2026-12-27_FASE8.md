# Balanceamento geral, 8ª fase (2026-12-27)

**Situação:** implementado no ramo `feat/balanceamento-geral-7` (v1.141). Não publicado.
Continua `BALANCEAMENTO_GERAL_2026-12-26_FASE7.md` e já contém a main com o Ato 6 e o PR 505.

"Comum" joga de forma simples; "bom" escolhe a melhor ação. Os números são vitória do comum / do bom, em %. A validação usou sorteio diferente do da calibração. Com 96 lutas, cada número tem erro de até 5 pontos.

## 1. Covis da história

| Covil | Jogadores | Antes | Depois | HP / ATQ antes | HP / ATQ depois | Lutas (antes / depois) |
|---|---|---|---|---|---|---|
| Ato 3, Nv. 28 | 3 | 38/78 | 58/90 | 1,60 / 2,57 | 1,60 / 2,47 | 96 / 96 |
| Ato 3, Nv. 28 | 4 | 30/72 | 50/92 | 1,72 / 3,10 | 1,72 / 2,92 | 96 / 96 |
| Ato 5, Nv. 48 | 1 | 36/91 | 48/96 | 1,14 / 0,90 | 1,14 / 0,87 | 96 / 96 |
| Ato 5, Nv. 48 | 2 | 17/88 | 48/94 | 1,28 / 1,53 | 1,28 / 1,40 | 24 / 96 |
| Ato 5, Nv. 48 | 3 | 8/92 | 52/100 | 1,45 / 1,78 | 1,36 / 1,68 | 24 / 96 |
| Ato 5, Nv. 48 | 4 | 9/76 | 47/99 | 1,45 / 2,05 | 1,45 / 1,84 | 96 / 96 |
| Ato 6, Nv. 58 | 1 | 35/85 | 45/90 | 1,14 / 0,97 | 1,14 / 0,95 | 60 / 96 |
| Ato 6, Nv. 58 | 2 | 50/85 | 48/88 | 1,35 / 1,85 | sem mudança | 60 / 96 |
| Ato 6, Nv. 58 | 3 | 27/88 | 49/95 | 1,50 / 2,47 | 1,50 / 2,34 | 60 / 96 |
| Ato 6, Nv. 58 | 4 | 18/90 | 51/99 | 1,55 / 2,95 | 1,55 / 2,80 | 60 / 192 |

- O documento do Ato 6 traz números mais altos porque lá o jogador simulado derruba as Âncoras primeiro. Aqui ele ataca o Regente, como nos outros covis e nas fases anteriores.
- O covil do Ato 4 não mudou. O do Ato 1 também não: é o primeiro, feito para o Nv. 8, e ser fácil no Nv. 10 é o papel dele. Recomendação: não mudar.

## 2. Masmorras

Só muda o Chefe, em `DUNGEON_BOSS_TUNING`, com o mesmo fator em HP e ATQ.

| Masmorra | Jogadores | Antes | Depois | Fator do Chefe | Lutas (antes / depois) |
|---|---|---|---|---|---|
| 2ª | 3 | 33/100 | 53/100 | 0,975 | 48 / 96 |
| 2ª | 4 | 50/99 | sem mudança | 1 | 300 |
| 5ª | 4 | 25/78 | 49/86 | 0,98 | 60 / 96 |
| 9ª | 3 | 35/100 | 48/100 | 0,98 | 60 / 96 |
| 9ª | 4 | 35/98 | 52/100 | 0,975 | 60 / 96 |
| 10ª | 4 | 25/92 | 57/94 | 0,985 | 60 / 96 |
| 12ª | 1 | 15/73 | 30/89 | 0,89 | 48 / 96 |
| 12ª | 3 | 29/71 | 38/75 | 0,98 | 48 / 96 |
| 12ª | 4 | 41/65 | 47/70 | 0,99 | 144 / 192 |

- A 2ª com 4 jogadores parecia ruim (25%) porque a 7ª fase mediu só 24 lutas.
- Um fator 0,93 na 5ª levava o comum de 25 a 97%: em golpes pequenos o arredondamento pesa muito. Por isso os ajustes são de 1 a 3%.

## 3. Voleio

No Caminho do Atirador, contra um só **monstro**, o Voleio causa 160% do ATQ (era 130%). O resto não muda: 80% em área, 130% para o Rastreador e 130% entre jogadores.

| Atirador contra monstros (192 lutas) | Antes | Depois |
|---|---|---|
| Nv. 40, pontos de vida a mais | +2,0 (erro 0,6) | +3,5 (0,7) |
| Nv. 60 | +2,6 (0,7) | +4,3 (0,7) |

Comparação: as outras boas Artes do Atirador rendem de +3,0 a +3,9. Testado sem o limite, o Voleio daria +27 a +30 pontos de vitória na Arena (as outras, +8), e seria obrigatório.

## 4. PvP: sorte ou desequilíbrio

| Caso | 7ª fase | Repetição | Lutas | Decisão |
|---|---|---|---|---|
| Agoureiro, Épico +6, Nv. 10 | 38% | 43% (outro sorteio: 45%) | 6.600 (3.300) | não muda |
| Agoureiro, Épico +6, Nv. 12 | 39% | 45% | 6.600 | não muda |
| Agoureiro, Épico +6, Nv. 30 | 35% | 46% | 6.600 | não muda |
| Agoureiro, Épico +6, Nv. 35 | 37% | 44% | 6.600 | não muda |
| Guildas 3x3 Nv. 35, Conjurador | 63% | 59% | 2.400 | não muda |
| Guildas 3x3 Nv. 35, Invocador | 62% | 55% | 2.400 | não muda |

O erro de cada média é de 1,4 a 1,5 ponto (2,1 com 3.300 lutas). O Agoureiro é um pouco fraco com Épico +6 (4 a 7 pontos abaixo da metade), mas dentro de 40 a 60%.

**Arena sem Caminho:** aqui o desequilíbrio era real, porque se repetiu em dois sorteios. O Oráculo ganhava 59 a 60% nos dois níveis, e o Errante 38 a 40% no Nv. 12. O par de 77% não se repetiu. `PVP_CLASS_DAMAGE` ganhou colunas próprias para o Nv. 9 e o 12.

| Nível | Antes | Depois | Lutas (antes / depois) |
|---|---|---|---|
| 9 | 43 a 59% | 46 a 55% | 900 e 900 / 1.500 |
| 12 | 38 a 60% | 43 a 54% | 1.500 e 900 / 1.500 |

| Classe | Nv. 9 | Nv. 12 |
|---|---|---|
| Sentinela | 1,04 | 1,04 para 1,07 |
| Errante | 0,87 para 0,89 | 0,91 para 0,95 |
| Vigia | 0,99 para 1,01 | 0,98 para 0,96 |
| Tecelão | 0,99 para 1,01 | 0,96 |
| Oráculo | 1,06 para 1,02 | 1,06 para 1,01 |
| Luminar | 1,07 para 1,06 | 1,06 para 1,05 |

## 5. Moedas e preços da 1ª Região

**Loja:** equipamento a 55% do preço antigo (`SHOP_EQUIPMENT_FACTOR`).

| Espaço | Antes | Depois |
|---|---|---|
| Secundária, Cabeça, Mãos, Pés | 26 | 15 |
| Principal, Torso, Acessório, Artefato | 50 | 28 |
| Duas mãos | 74 | 41 |

**Taxa de fabricação, Grau I** (nos Nv. 1 / 5 / 10; o "peso" é o custo do espaço: 1 para as peças de 26 Coroas, 2 para as de 50, 3 para duas mãos):

| Raridade e peso | Antes | Depois |
|---|---|---|
| Comum, 1 | 3 / 5 / 7 | 2 / 3 / 4 |
| Comum, 2 | 6 / 9 / 13 | 4 / 6 / 8 |
| Comum, 3 | 9 / 14 / 19 | 6 / 8 / 12 |
| Raro, 1 | 5 / 7 / 9 | 3 / 4 / 6 |
| Raro, 2 | 9 / 13 / 18 | 5 / 8 / 11 |
| Raro, 3 | 13 / 19 / 27 | 8 / 12 / 16 |
| Épico | 13 / 25 / 38 (pesos 1 / 2 / 3, Nv. 10) | sem mudança: com taxa menor, fabricar e vender daria lucro |

O que a loja paga ao jogador e as Poções não mudaram.

| Perfil | Pacote completo antes | Depois | Jogadores simulados (antes / depois) |
|---|---|---|---|
| Casual | 14% | 48% | 80 / 150 |
| Dedicado | 18% | 71% | 80 / 150 |
| Ativo | 28% | 81% | 80 / 150 |

A distância entre os perfis é maior que a faixa pedida (50 a 70%), então não há preço único que ponha os três dentro dela. 55% deixa a média em 67%.

**Exploração, sem desconto de Guilda** (todos os níveis de cada receita, 16.166 combinações):

- comprar e revender, ou comprar e desmontar: sempre perde, nas 6 Regiões;
- fabricar e vender: nenhum caso com lucro;
- fabricar, desmontar e vender os materiais: 15.930 casos, nenhum com lucro (menor perda: 6 Coroas).

**As 972 combinações sem preço:** são 252 receitas Lendárias, 228 Míticas e 6 Encantamentos Épicos especiais, em 2 níveis cada (486 × 2). Não têm preço porque a loja não compra Lendário nem Mítico, e os 6 Encantamentos usam um Núcleo de Chefe, que não tem preço. Sem venda na loja, não há como lucrar nela; e as 480 receitas de equipamento também perdem no caminho de desmontar.

**Achado fora do pedido:** com a Obra Arquivo do Véu da Guilda (desconto de 12% ou mais na taxa), fabricar alguns Épicos fora da 1ª Região e vender dá até 9 Coroas de lucro. Já era assim antes desta fase. A 1ª Região não tem lucro nem com o desconto máximo (20%).

## 6. Escudos de Flagelo no beta (só leitura, 2026-12-26)

Nenhum Escudo de Flagelo existe no banco: 86 equipamentos com os jogadores, armazém e itens pendentes vazios, e nenhum no Mercado ou em troca. Não há o que corrigir.

## 7. Limites

- **Covis dos Atos 5 e 6:** o jogador bom passa dos 95% em alguns tamanhos (até 100%). Testei outros golpes, HP e ATQ: quando o comum chega perto de 50%, o bom sempre passa de 95%. Dei preferência ao comum.
- **Masmorra 12 sozinho:** o bom fica em 89%, acima dos 85%. **Com 4:** o comum fica em 47%, 2 acima da meta.
- **Masmorras 2, 5, 9 e 10:** o Chefe menor também ajudou quem joga bem, em até 8 pontos na 5ª. Nas outras ele já ganhava de 92 a 100%.
- **Voleio em grupo e nos covis** não foi medido em separado: o jogador simulado não o leva no trio.
- **Arena sem Caminho nos Nv. 6 a 8, 11, 13 e 14:** o fator é calculado entre colunas e mudou um pouco; não foi medido.
- **Testes:** suíte completa com banco, 5.954 aprovados, 2 falhas de número antigo no teste (taxa de fabricação e Chefe da Masmorra 5), corrigidas e rodadas de novo; 6 pulados.
- São simulações: falta sentir o jogo no bot beta.
