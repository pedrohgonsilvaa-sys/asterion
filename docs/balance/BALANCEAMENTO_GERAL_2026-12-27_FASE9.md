# Balanceamento geral, 9ª fase (2026-12-27)

**Situação:** implementado no ramo `feat/balanceamento-geral-8` (v1.142). Não publicado.
Continua `BALANCEAMENTO_GERAL_2026-12-27_FASE8.md` e parte de f55eaa7c (o que está no beta), que já contém a main inteira (ed77e96d).

"Comum" joga de forma simples; "bom" escolhe a melhor ação. Os números são vitória do comum / do bom, em %. Com 192 lutas, cada número tem erro de até 3,6 pontos.

## 1. Por que o jogador bom nunca perdia nos covis

Tirei do jogador bom uma vantagem de cada vez (48 lutas por caso):

| Teste | Resultado |
|---|---|
| Bom sem Defender o golpe avisado | continua ganhando de 92 a 98% |
| Bom com as Artes do comum | 94 a 100% no Ato 5; 83% no Ato 6 com 4 |
| Comum que Defende o golpe avisado | 71 a 83% no Ato 5 |

O que decide é o tempo. O bom usa Barreira e cura e estica a luta (o Bastião chegou a 51 rodadas e o Guardião a 65), e o Chefe batia igual do começo ao fim. Por isso mexer só em Vida, Ataque e golpe carregado não separava os dois.

**Mudança: Pressão.** A partir de certo turno do Chefe, cada turno dele aumenta o dano dos golpes, até um limite. A regra já existia no jogo em vários Chefes de Masmorra (a partir do turno 12, +3% por turno, até +15%). Os covis não a tinham. Não há tela nova, e ela já era gravada no banco. Fica em `BOSS_PRESSURE` (`domain/balance.py`).

## 2. Covis

| Covil | Jogadores | Antes | Depois | Pressão | ATQ | Lutas (antes / depois) |
|---|---|---|---|---|---|---|
| Ato 5, Nv. 48 | 1 | 48/96 | 43/88 | do turno 30, +10% por turno, até +80% | 0,87, sem mudança | 96 / 192 |
| Ato 5, Nv. 48 | 3 | 52/100 | 49/89 | do turno 20, +9%, até +72% | 1,68 para 1,67 | 96 / 192 |
| Ato 5, Nv. 48 | 4 | 47/99 | 41/91 | do turno 20, +8%, até +64% | 1,84 para 1,82 | 96 / 192 |
| Ato 6, Nv. 58 | 4 | 51/99 | 47/86 | do turno 18, +12%, até +96% | 2,80, sem mudança | 192 / 192 |

Os outros covis e tamanhos de grupo não mudaram.

## 3. Masmorras 5 e 12

Só o Chefe muda.

| Masmorra | Jogadores | Antes | Depois | Pressão antes | Pressão depois | Lutas (antes / depois) |
|---|---|---|---|---|---|---|
| 5ª | 4 | 49/86 | 50/79 | turno 12, +3%, até +15% | turno 12, +3%, até +18% | 96 / 192 |
| 12ª | 1 | 30/89 | 32/82 | turno 12, +3%, até +15% | turno 10, +12%, até +120% | 96 / 192 |
| 12ª | 4 | 47/70 | 43/72 | turno 12, +3%, até +15% | turno 12, +3%, até +9% | 192 / 384 |

- Na 12ª com 4, o ATQ do Chefe foi de 0,99 para 1,01. A Pressão menor compensa, porque ali quem luta por mais tempo é quem joga bem.
- As 384 lutas da 12ª com 4 são dois sorteios: 44/75 e 42/69. O primeiro também serviu para o ajuste final; o segundo é novo.
- A 12ª continua a mais dura do jogo.

## 4. Voleio do Atirador em grupo

O Atirador fica sempre no grupo, e troquei uma das três Artes dele pelo Voleio, com o jogador bom. "Diferença" é a vida que sobra ao grupo menos a que sobra ao Chefe, em pontos.

| Onde | Jogadores | Vitória sem / com Voleio | Diferença (erro) | Lutas por lado |
|---|---|---|---|---|
| Covil Nv. 38 | 3 | 94 / 96 | +0,5 (1,6) | 96 |
| Covil Nv. 38 | 4 | 98 / 97 | -2,0 (1,4) | 96 |
| Covil Nv. 48 | 3 | 89 / 92 | +3,1 (1,8) | 96 |
| Covil Nv. 48 | 4 | 93 / 91 | -0,1 (1,6) | 96 |
| Covil Nv. 58 | 3 | 96 / 97 | +5,3 (1,8) | 96 |
| Covil Nv. 58 | 4 | 85 / 81 | -0,6 (2,1) | 96 |
| Masmorra 8 | 4 | 100 / 100 | +0,1 (2,1) | 36 |
| Masmorra 9 | 4 | 100 / 100 | -0,6 (1,6) | 36 |
| Masmorra 10 | 3 | 86 / 100 | +4,6 (2,4) | 36 |
| Masmorra 10 | 4 | 97 / 94 | +0,2 (2,2) | 36 |
| Masmorra 12 | 4 | 78 / 78 | +0,5 (2,8) | 36 |

Em grupo ele empata com a Arte que substitui: útil, sem ser obrigatório. Não mudei nada.

## 5. Arena sem Caminho

Aqui o problema era real. As Classes ganham Artes em níveis diferentes, e a média dos níveis vizinhos errava até 20 pontos. `PVP_CLASS_DAMAGE` ganhou uma coluna para cada um dos seis níveis.

| Nível | Antes | Depois |
|---|---|---|
| 6 | 38 a 57% | 47 a 52% |
| 7 | 34 a 64% | 46 a 55% |
| 8 | 37 a 63% | 45 a 55% |
| 11 | 30 a 70% | 47 a 54% |
| 13 | 32 a 60% | 45 a 54% |
| 14 | 30 a 62% | 46 a 53% |

São 1.500 lutas por nível, antes e depois, com sorteios diferentes (erro de 2,2 pontos por Classe).

| Classe | Nv. 6 | Nv. 7 | Nv. 8 | Nv. 11 | Nv. 13 | Nv. 14 |
|---|---|---|---|---|---|---|
| Sentinela | 1,06 para 1,08 | 1,06 para 1,09 | 1,05 para 1,12 | 1,05 para 1,14 | 1,07 para 1,03 | 1,06 para 1,02 |
| Errante | 0,85 para 0,83 | 0,86 para 0,90 | 0,88 para 0,86 | 0,92 para 0,94 | 0,95 para 0,93 | 0,95 para 0,89 |
| Vigia | 1,00 | 1,00 para 0,99 | 1,01 para 0,98 | 0,98 para 0,93 | 0,96 para 0,94 | 0,97 para 0,99 |
| Tecelão | 0,96 para 0,94 | 0,98 para 0,93 | 1,00 para 0,98 | 0,98 para 0,94 | 0,94 para 0,90 | 0,93 |
| Oráculo | 1,04 para 1,08 | 1,04 para 1,02 | 1,03 para 1,04 | 1,04 para 1,00 | 1,02 para 1,07 | 1,04 para 1,11 |
| Luminar | 1,10 para 1,09 | 1,09 para 1,10 | 1,08 para 1,09 | 1,06 para 1,10 | 1,06 para 1,15 | 1,06 para 1,07 |

A partir do Nv. 10 isto só vale para quem ainda não escolheu Caminho. Medi com `scripts/sim_pvp.py`, porque `scripts/precisao_pvp.py` só mede personagens com Caminho.

A Batalha de Guildas usa a mesma tabela para quem não tem Caminho, e melhorou junto (900 lutas por nível, mesmo sorteio, erro de 2,9 pontos): Nv. 11 de 32 a 64% para 41 a 57%; Nv. 13 de 28 a 64% para 39 a 55%; Nv. 14 de 28 a 74% para 39 a 59%. Não fiz ajuste próprio para ela.

## 6. Moedas

### Pacote de compras da 1ª Região (não mudei nada)

O pacote é o equipamento da loja e o aprimoramento até +5: 475 Coroas. Simulei 150 jogadores por perfil.

| Opção | Casual | Dedicado | Ativo |
|---|---|---|---|
| Hoje (loja a 55%) | 48% | 71% | 82% |
| Loja a 45% | 61% | 82% | 92% |
| Loja a 65% | 35% | 61% | 72% |
| Aprimorar até +5 com 25% de desconto | 61% | 91% | 99% |
| Presente único de 50 Coroas no começo | 65% | 85% | 95% |
| Presente de 100 Coroas e loja a 65% | 69% | 88% | 98% |

Nenhuma opção põe os três entre 50 e 70%. O presente é a que mais aproxima os perfis, mas também leva o ativo a 95%.

**Recomendação:** não mexer. O casual fica 2 pontos abaixo da faixa, e quem joga mais completa mais. Se um dia o casual reclamar, a melhor opção é o presente de 50 Coroas.

### Arquivo do Véu

O desconto agora para no ponto em que fabricar e vender daria lucro (`recipe_fee`, em `domain/npc_shop.py`). A tela da Obra avisa que em alguns Épicos o desconto é um pouco menor.

| Desconto na taxa | Casos com lucro antes | Maior lucro antes | Depois |
|---|---|---|---|
| até 8% | 0 | nenhum | nenhum |
| 12% | 74 | 2 | nenhum |
| 16% | 368 | 5 | nenhum |
| 20% | 772 | 9 | nenhum |

O lucro só existia nos Épicos da 4ª Região (Várzeas Carmesins). Neles, a taxa fica até 9 Coroas acima da que teria com o desconto inteiro, e nunca acima da taxa sem desconto. Nas outras Regiões, o desconto vale inteiro.

### Conferência, com 0, 4, 8, 12, 16 e 20% de desconto

Todas as Receitas que podem ser fabricadas, em todos os níveis (103.440 combinações):

- comprar e revender, comprar e desmontar: sempre perde, nas 6 Regiões;
- fabricar e vender: nenhum lucro (no melhor caso, empata);
- fabricar e desmontar: sempre perde (menor perda: 6 Coroas).

## 7. O que não ficou resolvido e limites

- **Covil do Ato 5 com 4:** o comum ficou em 41%, no limite de baixo da meta.
- **Masmorra 12:** sozinho, o comum fica em 32%, e com 4 o bom em 72%. Os dois estão na meta, perto do limite de baixo.
- **Pressão:** quem joga de Bastião, Guardião, Rúnico ou Invocador sente mais, porque são eles que esticam a luta.
- São simulações: falta sentir o jogo no bot beta.
- **Testes:** suíte completa com banco no estado final: 5.965 aprovados, nenhuma falha, 2 falhas já esperadas (xfail) e 6 pulados. Dos pulados, os 4 de backup foram rodados à parte e passaram; os outros 2 são simulações longas, desligadas por padrão.
