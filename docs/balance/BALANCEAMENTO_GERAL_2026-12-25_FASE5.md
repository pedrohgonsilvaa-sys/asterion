# Balanceamento geral, 5ª fase (2026-12-25)

**Situação:** implementado no ramo `feat/balanceamento-geral-4` (v1.131). Não publicado.
Continua `BALANCEAMENTO_GERAL_2026-12-24_FASE4.md` e já contém a v1.129 e o Patrono (v1.130).

## 1. O que mudou

| Assunto | Antes | Depois |
|---|---|---|
| Teto de Bloqueio (GDD §9.3) | não era aplicado | 30% em qualquer combate |
| Runas e Encantamentos de Bloqueio | valor simples | valor em dobro, como Crítico e Precisão |
| Flagelo, HP com mais de 5 lutadores | igual para todos | +15% do HP base por lutador a mais |
| Garra Funda | +12% só contra dano contínuo | +12% contra qualquer efeito negativo |
| Primeiro Nó | encurta o 1º efeito negativo | encurta os 2 primeiros; no PvP, só o 1º |
| Galerias do Vigia, Observatório e Pedreira, sozinho (HP, ATQ) | 1 e 1 | 0,96 e 0,95 |
| Batalha de Guildas, os dois lados caem juntos | empate | fica de pé, com 1 de HP, quem começou a rodada com mais vida (em %); igualdade exata ainda empata |
| Batalha de Guildas, duelo | usava o fator dos times | tabela própria (`GUILD_DUEL_DAMAGE`) |
| Batalha de Guildas, times | 5 níveis de referência | 6 níveis, refeitos |
| Arena, Classe sem Caminho | sem referência nos Nv. 25, 35, 45 e 55 | referência nesses níveis |
| Arena, Caminhos | calibrados com um só estilo de Talento | calibrados com os três misturados |
| PvPvE do Desbravar | fator da Arena | fator da Arena vezes um ajuste próprio (0,92 a 1,19) |
| Expedição, nível do chefe | média do grupo | média puxada 1/6 em direção ao mais forte |
| Ajuda do bot | fórmula da DEF, tetos e bônus de armadura desatualizados | números do jogo |

A regra da queda dupla ajusta a decisão de 2026-12-23 ("toda ação conta, os dois podem cair"): toda
ação ainda conta, mas quase nunca há empate.

## 2. Medições

A validação usou sorteio diferente do da calibração. "Normal" joga de forma simples; "bom" escolhe
a melhor ação. "Folga" é a vida que sobra a mais no fim da luta, em pontos de %.

**PvP, faixa das médias de vitória:**

| Modo | Antes | Depois | Amostra |
|---|---|---|---|
| Classes sem Caminho, Nv. 25 | 12 a 76 | 42 a 59, nenhum par acima de 75 | 600 lutas |
| Classes sem Caminho, Nv. 35 | não medido | 43 a 60, nenhum par acima de 75 | 600 |
| Classes sem Caminho, Nv. 45 | 26 a 70 | 43 a 62, 1 par (80) | 600 e 300 |
| Classes sem Caminho, Nv. 55 | não medido | 39 a 66, 2 pares (90 e 85) | 300 |
| Caminhos, Talentos misturados, Nv. 30 | não medido | 43 a 56 | 1.056 |
| Caminhos, Talentos misturados, Nv. 60 | não medido | 39 a 58 | 1.056 |
| Caminhos, Talentos de Pressão, Nv. 30 | 44 a 55 | 40 a 59 | 1.584 e 1.056 |
| Caminhos, Talentos de Pressão, Nv. 60 | 43 a 58 | 36 a 62 | 1.584 e 1.056 |
| Caminhos, Épico +6 e Talentos misturados, Nv. 60 | 36 a 67 | 35 a 65 | 528 e 1.056 |
| Batalha de Guildas 1x1, Nv. 25, 45 e 60 | 33 a 62, 21% de empates | 40 a 59, 0% | 700 por nível |
| Batalha de Guildas 2x2, Nv. 45 | 40 a 72 | 42 a 57 | 300 e 500 |
| Batalha de Guildas 2x2, Nv. 20, 30 e 60 | 41 a 61 (Nv. 20) | 37 a 59 | 300 e 500 por nível |
| Batalha de Guildas 3x3, Nv. 30 | 39 a 79 | 41 a 64 | 200 e 350 |
| Batalha de Guildas 3x3, Nv. 20, 45 e 60 | 43 a 62 (Nv. 45) | 42 a 60 | 200 e 200 a 350 por nível |
| PvPvE 1x1, Nv. 15, 30, 45 e 60 | 23 a 72 | 40 a 62 (Nv. 30 e 45) e 38 a 66 (Nv. 15 e 60, antes do último acerto fino) | 500 a 700 por nível |

Com 16 lutas por par, a margem de erro é de 4 pontos na média e de 12 no par.

**Causa da Arena com outras builds:** nenhum Talento ou Arte sozinho. Os fatores tinham sido
calibrados só com Talentos de Pressão; com os de Resistência, o Sentinela subia a 70%. Além disso, a
luta tem pouca sorte: 3% de atributo a mais já valem 10 pontos de vitória. Aumentar a variação do
golpe de 20% para 30% não ajudou.

**Masmorras sozinho, % de vitória normal/bom (48 lutas):** Galerias 20/43 para 40/65; Observatório
17/40 para 19/62; Pedreira 10/57 para 38/83. Eram excesso: até quem jogava bem perdia metade.
Contradições (17/83) é desafio justo e não mudou.

**Flagelo, minutos até cair:** 5 jogadores 12 a 14; 8, 10 a 12; 15, 9 a 11; 30, 8 a 10 (antes, com
15, cerca de 5). Níveis misturados (de 10 abaixo a 20 acima): 6 a 19 com 5 jogadores.

**Ruptura, evento inteiro (limite de 60 min):** nível 30: 48 a 58; níveis 10 a 60: 21 a 39; 30 a 60:
14 a 19; **10 a 30: 88 a 145, acima do limite.**

**Expedição com 3 jogadores (normal, 48 lutas):** níveis iguais 62 a 71%; misturados 100% com a
regra antiga e 92 a 96% com a nova; com 4, 79 a 83%. Um terço em vez de um sexto dava 54 a 58%.

**Juramento (normal, 48 lutas):** 3 iguais 50 a 79%; 3 misturados 100%; 4 iguais 50 a 67%; 4
misturados 96 a 100%, com quase metade do grupo caída. Fica a média, regra do GDD §49.

**Covil da história (24 lutas):** Nv. 7 0/29; Nv. 8 92/100; Nv. 10 100/100. Com 2, Nv. 8 71/83.

**Provação de Classe (12 lutas por caso, sem Poção):** normal 67 a 100%, bom 83 a 100%.

## 3. Subatributos

Runas: 1 por peça, 2 na arma de duas mãos. Encantamento: 1 por peça. "Máximo" é 8 peças Lendárias
+10 com tudo no mesmo atributo, sem bônus de situação.

| Atributo | Teto | Comum Nv. 15 / 30 / 45 / 60 | Máximo Nv. 15 / 30 / 45 / 60 |
|---|---|---|---|
| Precisão | 30 | 0,8 / 2,9 / 3,9 / 4,3 | 24 / 28 / 37 / 39 |
| Crítico | 40 (só PvP) | 6,6 / 8,4 / 8,8 / 9,0 | 32 / 33 / 41 / 42 |
| Esquiva | 25 (só PvP) | 2,8 / 3,2 / 3,1 / 3,1 | 11 / 11 / 15 / 15 |
| Bloqueio | 30 | 4,4 / 4,0 / 4,4 / 4,4 | 35 / 35 / 43 / 44 |

- Dano Crítico: 150% fixo; nada no jogo aumenta. Teto de 200% no PvP nunca é alcançado.
- Mitigação ativa: teto 65%. Defender 45% (Cinéreo 52%) e Bloqueio 35% juntos dão 64%; o Cinéreo
  chega ao teto.
- Bônus de situação: Precisão +12 (Mira), +10 (Artes), +6 (Lanterna), até +10 (Talentos); Crítico
  +6 (Mira), +15 (Artes), +5 (Olho Submerso); Esquiva +6 (Passos Eternos).
- Crítico e Esquiva sem teto não quebram as lutas contra monstros: builds extremas perdem de 0 a 7%.
- Builds extremas na Arena, Lendário +10 (192 lutas): ATQ, HP, DEF, Precisão e Crítico 41 a 57%;
  Agilidade 33 a 46%; Esquiva 22 a 35%; Bloqueio 28 a 40%, e 38 a 39% depois do dobro.
- No Nv. 15 com peças Raras, só Precisão, Crítico ou Agilidade vence 9 a 11%: os atributos fixos
  sobem no mínimo +1 e os de % não.

**Curas ligadas ao dano (60 a 80 lutas por Caminho):** Hemário 1,5 a 4,1% do HP por luta no Nv. 15 e
0,7 a 1,5% no Nv. 30. Inimigos: 5 a 10% no Nv. 15, 1 a 5% no Nv. 30, zero no Nv. 60. Sem ajuste.

## 4. Escolhas do personagem

- **Raças:** as simulações usavam só o Velado. Contra monstros, +2,5 de folga no máximo
  (Remanescente). Na Arena, contra o Velado (144 lutas por nível): Remanescente +15 a +17 pontos de
  vitória, Hemário +10 a +15, Alvorano +6 a +8, Cinéreo 0 a +2. Não mudou.
- **Runas e Encantamentos:** o personagem típico não usa nenhum. Um conjunto Raro completo rende
  1 a 3 de folga em cada atributo; Esquiva, 6 a 8 com valor em dobro, por isso ela voltou ao valor
  simples. **Agilidade não rende nada contra monstros.**
- **Aprimoramento (Nv. 30 e 60):** de +0 a +10, 6 a 9 de folga; na Arena, de 21% a 94% de vitória
  contra Raro +3. Raridade de Comum a Lendário: 7 a 11 de folga.
- **Lendários:** Passos Eternos é o melhor contra monstros (+4 a +5); os outros ficam entre 0 e +3.
  Primeiro Nó com 2 ou 3 usos dava +12 a +18 pontos na Arena, por isso lá vale 1 uso.
- **Marcas de Legado:** não têm efeito de combate.
- **Talentos (48 lutas, Nv. 60):** nenhum é obrigatório. Sem ganho medido contra monstros: os de
  Agilidade e de duração curta (Ritmo de Guarda, Guarda Preparada, Firme sob Impacto, Passos da
  Sombra, Ritmo Predatório, Recuo Instintivo, Leitura de Movimento, Alternância Fluida, Ruptura
  Profunda, Leitura dos Sinais, Sequência Profética, Cura Prudente, Fluxo Restaurador).
- **Artes (240 lutas por Caminho, Nv. 60):** nenhuma é obrigatória. As mais fracas: Ruptura da
  Trama, Geada Tecida, Marca da Morte, Passo Velado, Selo da Penitência, Voleio e Fixar Alvo. O
  jogador simulado usa mal as Artes de preparação, então isso é indício, não prova.
- **Caminhos contra monstros (normal):** derrota de 2 a 45% no Nv. 15 (Guardião e Rúnico piores), 5
  a 30% no Nv. 30 e 20 a 35% no Nv. 60; 4 a 9 turnos e 0,2 a 1,1 Poção por luta.

## 5. Poções (nada mudou; decisão do Pedro)

Lutas sem a Poção desejada (30 jogadores simulados por perfil):

| Opção | Casual | Ativo | Dedicado | Efeito colateral |
|---|---|---|---|---|
| A. Limite 5 (hoje) | 11 a 36% | 46 a 74% | 52 a 81% | nenhum |
| B. Limite 5, dobro de queda | 7 a 31% | 42 a 68% | 47 a 76% | quase nenhum |
| C. Limite 8 | 0 a 5% | 39 a 66% | 47 a 78% | o casual gasta tudo em Poção e para de aprimorar |
| D. Limite 15 | 0% | 20 a 49% | 39 a 72% | o mesmo, e o ativo também atrasa |

O preço, e não só o limite, segura o jogador: subir o limite exige baratear a Poção.

## 6. Tudo que tem número de combate

| Sistema | Marcação |
|---|---|
| Teto de Bloqueio, valor de Runas e Encantamentos | medido e mudado |
| Precisão, Crítico, Esquiva, Dano Crítico, mitigação | medido |
| Desbravar solo | medido |
| Desbravar em grupo | não medido nesta fase (medido na 3ª) |
| PvPvE 1x1 e 2x2 | medido e mudado; 3x3 e 4x4 não medidos |
| Arena e Duelo, Classes e Caminhos | medido e mudado (Nv. 25 a 60); Nv. 1 a 20 não remedidos |
| Batalha de Guildas 1x1, 2x2 e 3x3 | medido e mudado |
| Flagelos | medido e mudado |
| Ruptura do Véu | medido |
| Eventos mundiais comuns | não medido |
| Expedição | medido e mudado |
| Juramento, covil da história, Provação de Classe | medido |
| Masmorras sozinho: Galerias, Observatório, Pedreira | medido e mudado |
| Demais Masmorras, e todas em grupo | não medido nesta fase (medido na 4ª) |
| Masmorras Fraturada e Ruptura | não medido: os jogadores não as abrem |
| Chefes de campanha das Regiões e lutas da Crônica | não medido |
| Prólogo e missões em dupla | não medido |
| Raças, Talentos, Artes, aprimoramento, raridade | medido |
| Lendários | medido; Garra Funda e Primeiro Nó mudados |
| Marcas de Legado | sem efeito de combate |
| Status base das Classes e Caminhos no PvE | medido |
| Curas por dano | medido |
| Poções | medido (compra e uso) |
| Antídoto e Purificação | não medido |

## 7. Limites

- Arena: um par ruim fixo, Rúnico contra Bastião no Nv. 60 (81 a 94%). A causa é a Barreira do
  Rúnico: sem ela, 47%. Outros pares passam de 75%, mas a amostra por par é pequena.
- Conjurador: no Nv. 30 vence 64% no 3x3 e 37% no 2x2. A tabela dos times é uma só, então ela fica
  no meio do caminho.
- Arena com Épico +6 e PvPvE seguem fora de 45 a 55%.
- Ruptura só com jogadores do Nv. 10 ao 30 não cabe em 60 minutos.
- Os efeitos de preparação e a Agilidade contra monstros rendem pouco ou nada.
- São simulações: falta sentir o jogo no bot beta.

## 8. Como medir

Scripts novos: `sim_subatributos.py`, `sim_variantes.py`, `sim_eventos.py` e
`sim_pve_caminhos.py`. Os outros estão no relatório da 4ª fase.
