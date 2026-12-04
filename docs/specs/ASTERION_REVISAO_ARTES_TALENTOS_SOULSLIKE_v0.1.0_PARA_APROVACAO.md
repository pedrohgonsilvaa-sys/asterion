# ASTERION — Revisão de Artes, Talentos e Passivas para o combate Souls — v0.1.0 PARA APROVAÇÃO

Status: **AGUARDA APROVAÇÃO DO AUTOR**. Proposta do Game Designer.
Data: 2026-12-04. Branch de trabalho: `docs/balanceamento-escala`.

Pedido do autor (palavras dele): o jogo deve ser desafiador "tal qual um Souls-like, Elden Ring, Dark Souls". O jogador precisa sentir que, se não usar poção, não se defender, não usar as Artes e não fizer os combos certos, vai morrer. Alvo: contra uma Comum do mesmo nível, só com Ataque Básico, morrer mais ou menos 1 vez a cada 3 lutas. Números até ~1.000; número quebrado arredonda para cima.

Documentos ligados:
- **Escala de números:** `docs/balance/ASTERION_ESCALA_NOVA_v0.2.0_PARA_APROVACAO.md` (outro agente). Esta spec **não** define HP, ATQ nem dano absoluto. Tudo aqui é em % ou multiplicador e está marcado **PROPOSTA**.
- **Recursos de Classe e Passivas:** `docs/specs/ASTERION_SPEC_RECURSOS_DE_CLASSE_E_MENU_PASSIVAS_v0.2.0_PARA_APROVACAO.md`. Brecha (Errante) e Urdidura já foram aprovadas pelo autor. Esta spec **não muda** nenhum valor de lá. Os pontos de contato estão na §6.
- **Penalidade de morte:** `docs/specs/ASTERION_SPEC_PENALIDADE_MORTE_PVE_v0.1.0_PARA_APROVACAO.md`. É o "castigo" que dá peso a esta revisão.
- **Regra de ordem das linhas** (Recursos v0.2.0 §4.0): em tela de detalhe de Arte, Talento ou Passiva, primeiro Dano/Bônus, depois Duração, depois o restante. Todos os rascunhos de tela daqui seguem essa ordem.

Fase 2E não foi usada. Nenhum nome novo de lore foi criado: nomes novos aparecem como `[Nome — narrative-designer]`.

---

## 1. Base do combate hoje (o que já existe)

| Peça | Como funciona hoje | Código |
|---|---|---|
| Ataque Básico | 100% do ATQ, sem Recarga | `src/asterion/domain/class_trials.py:417` |
| Defender | Reduz 45% do dano (52% para Cinéreo; +2 p.p. com o Talento Postura de Ferro). **Não pode Defender duas vezes seguidas** | `src/asterion/domain/combat.py:5540-5552` e `:1603` |
| Bloqueio | Chance de reduzir 35%, vinda do equipamento | `src/asterion/domain/combat.py:5553-5574` |
| Poção de Cura | Cura 22% do HP Máximo, gasta a vez, Recarga de 2 oportunidades | `src/asterion/domain/combat.py:6956` e `:6898` |
| Kit inicial | 3 Poções de Cura | `src/asterion/domain/consumables.py:502` |
| Artes equipadas | 3 por combate (botões a1, a2, a3) | `src/asterion/domain/combat.py:7587-7594` |
| Tempo do turno | 30 s; estourar passa a vez | `src/asterion/domain/turn_clock.py:11`, `combat.py:7519` |
| Ação Preparada do inimigo (telegrafia) | Golpe em 2 etapas: anuncia num turno e resolve depois que o jogador teve 1 oportunidade. Defender vale contra ela | GDD v1.7.1 linhas 617–629; índice 8 da tupla em `src/asterion/domain/road.py:4278`; tela `src/asterion/bot/combat_ui.py:809` ("☄️ X prepara um golpe pesado") |
| Barreira do inimigo | Índice 13 da tupla = duração. **Duração 0 não concede Barreira** | `src/asterion/domain/road.py:4283` |
| IA do inimigo | Padrão: 2 ações ofensivas → Defender → repete (quando o conteúdo permite Defender) | GDD v1.7.1 linha 615 |

---

## 2. Inventário

Legenda: **Rec** = Recarga em oportunidades. "Runtime" é onde a ação de combate é montada; "Texto" é a descrição da tela (`src/asterion/domain/art_texts.py`). IDs em `src/asterion/domain/arts.py:25-226`.

### 2.1 Sentinela — recurso: Retaliação (gera ao Defender reduzindo Dano Direto; consome no próximo golpe; 1T)

| Arte | Nv | Rec | O que faz | Runtime |
|---|---|---|---|---|
| Golpe de Guarda | 1 | 2 | 110% ATQ | `class_trials.py:367` |
| Quebra-Postura | 4 | 3 | 90% ATQ, −10% DEF 2T | `class_trials.py:371` |
| Muralha Breve | 7 | 3 | Barreira própria 70% ATQ, 2T | `class_trials.py:376` |
| Impacto Resoluto | 9 | 3 | 135% ATQ | `class_trials.py:381` |
| Firmeza | 18 | 3 | +12% DEF 2T | `class_trials.py:385` |
| Golpe de Rechaço | 34 | 4 | 145% ATQ; +10% PER com Retaliação | `class_trials.py:396` |
| Bastião · Escudo de Cinzas | — | 3 | Barreira própria 95% ATQ, 2T | `path_arts.py:100` |
| Bastião · Interpor | — | 4 | −25% no próximo Dano Direto (você ou aliado), até 2T | `path_arts.py:114` |
| Bastião · Contra-Golpe | 38 | 3 | 120% ATQ; com Retaliação, −10% ATQ no alvo 2T | `path_arts.py:451` |
| Bastião · Última Muralha | — | 5 | Barreira 65% ATQ em todos os aliados, 2T | `path_arts.py:638` |
| Devastador · Aríete | 12 | 2 | 135% ATQ, +10% PER | `path_arts.py:135` |
| Devastador · Golpe de Ruptura | — | 3 | 125% ATQ | `path_arts.py:147` |
| Devastador · Abalo | 38 | 4 | 90% ATQ em todos, −8% DEF 2T | `path_arts.py:475` |
| Devastador · Ruptor | — | 5 | 170% ATQ; +10% com HP < 50% | `path_arts.py:652` |

### 2.2 Errante — recurso: Brecha (aprovada; Recursos v0.2.0 Parte 1)

| Arte | Nv | Rec | O que faz | Runtime |
|---|---|---|---|---|
| Corte Veloz | 1 | 2 | 115% ATQ | `class_trials.py:544` |
| Ferida Profunda | 4 | 2 | 90% ATQ + Sangramento | `class_trials.py:548` |
| Passo Velado | 7 | 4 | Quase impossível de acertar por 1T; próximo Dano Direto em 2T +10% CRIT | `class_trials.py:552` |
| Golpe Oportuno | 9 | 3 | 125% ATQ; +15% CRIT contra alvo com Debuff | `class_trials.py:566` |
| Corte Duplo | 18 | 3 | 2 × 60% ATQ | `class_trials.py:570` |
| Brecha Mortal | 34 | 3 | 130% ATQ; +10% PER contra alvo com DoT/Debuff | `class_trials.py:574` |
| Carrasco · Corte de Execução | — | 3 | 135% ATQ + Marca da Morte (+12% na próxima Arte de Carrasco em 2T) | `path_arts.py:170` |
| Carrasco · Hemorragia | — | 3 | 95% ATQ + Sangramento + Marca da Morte | `path_arts.py:192` |
| Carrasco · Marca da Morte | 38 | 4 | 80% ATQ + Marca da Morte | `path_arts.py:491` |
| Carrasco · Ceifa | — | 5 | 165% ATQ; +10% CRIT com alvo ≤40% HP; Marca da Morte | `path_arts.py:675` |
| Sabotador · Veneno Velado | — | 2 | 85% ATQ + Veneno | `path_arts.py:205` |
| Sabotador · Fio Cortado | — | 3 | 95% ATQ, −12% ATQ 2T | `path_arts.py:218` |
| Sabotador · Trava de Passos | 38 | 3 | 80% ATQ, −18% AGI 2T | `path_arts.py:505` |
| Sabotador · Colapso Preparado | — | 5 | 120% ATQ, +10% por tipo de DoT/Debuff no alvo, até +30% | `path_arts.py:696` |

### 2.3 Vigia — recurso: Mira (no alvo; gera ao acertar Dano Direto; +PER/CRIT; 2T)

| Arte | Nv | Rec | O que faz | Runtime |
|---|---|---|---|---|
| Disparo Preciso | 1 | 2 | 115% ATQ | `class_trials.py:734` |
| Marca da Presa | 4 | 3 | 85% ATQ, −8% DEF 2T | `class_trials.py:737` |
| Saraivada | 7 | 3 | 3 × 40% ATQ | `class_trials.py:742` |
| Olho da Vigília | 9 | 4 | +12% PER e +8% CRIT 2T | `class_trials.py:770` |
| Tiro Calculado | 18 | 3 | 125% ATQ; +10% CRIT com ≥2 Miras | `class_trials.py:746` |
| Voleio | 34 | 3 | 75% ATQ em todos | `class_trials.py:763` |
| Atirador · Tiro Perfurante | — | 2 | 130% ATQ, +10% PER | `path_arts.py:233` |
| Atirador · Fixar Alvo | — | 3 | 100% ATQ (fixa Mira) | `path_arts.py:245` |
| Atirador · Rajada Controlada | 38 | 3 | 3 × 45% ATQ | `path_arts.py:520` |
| Atirador · Disparo Terminal | — | 5 | 175% ATQ; com ≥4 Miras +15% CRIT e consome 4 | `path_arts.py:720` |
| Rastreador · Flecha Serrilhada | — | 2 | 90% ATQ + Sangramento | `path_arts.py:256` |
| Rastreador · Laço de Caça | — | 3 | 80% ATQ, −20% AGI 2T | `path_arts.py:269` |
| Rastreador · Chuva de Rastros | 38 | 4 | 70% ATQ em todos | `path_arts.py:532` |
| Rastreador · Predação Persistente | — | 4 | 135% ATQ, +8% por tipo de DoT/Debuff, até +16% | `path_arts.py:755` |

### 2.4 Tecelão — recurso: Trama (consome na próxima Arte diferente: +10%; 2T)

| Arte | Nv | Rec | O que faz | Runtime |
|---|---|---|---|---|
| Fio Cortante | 1 | 2 | 120% ATQ; gera ou consome Trama | `class_trials.py:934` |
| Chama Tecida | 4 | 2 | 85% ATQ + Queimadura; Trama | `class_trials.py:938` |
| Ruptura da Trama | 7 | 3 | 80% ATQ em todos; Trama | `class_trials.py:943` |
| Véu Entrelaçado | 9 | 3 | Barreira própria 90% ATQ 2T; Trama | `class_trials.py:947` |
| Geada Tecida | 18 | 3 | 90% ATQ, −15% AGI 2T; Trama | `class_trials.py:952` |
| Surto do Véu | 34 | 3 | 145% ATQ; Trama | `class_trials.py:963` |
| Conjurador · Estilhaço do Véu | — | 2 | 140% ATQ | `path_arts.py:284` |
| Conjurador · Incêndio Trancado | — | 3 | 75% ATQ em todos + Queimadura | `path_arts.py:295` |
| Conjurador · Convergência Arcana | 38 | 3 | 3 × 50% ATQ | `path_arts.py:544` |
| Conjurador · Rasgo Conjurado | — | 5 | 125% ATQ em todos | `path_arts.py:779` |
| Rúnico · Runa de Guarda | — | 3 | Barreira 105% ATQ (você ou aliado) 2T | `path_arts.py:309` |
| Rúnico · Runa de Ruptura | — | 3 | 90% ATQ, −10% DEF 2T | `path_arts.py:323` |
| Rúnico · Runa de Retorno | 38 | 4 | Cura 70% ATQ | `path_arts.py:556` |
| Rúnico · Círculo Rúnico | — | 5 | Barreira 60% ATQ em todos os aliados 2T | `path_arts.py:791` |

### 2.5 Oráculo — recurso: Presságio (ofensivo/defensivo; +12%; 2T)

| Arte | Nv | Rec | O que faz | Runtime |
|---|---|---|---|---|
| Sinal Funesto | 1 | 2 | 105% ATQ, −8% ATQ 2T | `class_trials.py:1092` |
| Vislumbre | 4 | 3 | +10% AGI 2T (você ou aliado) | `class_trials.py:1097` |
| Ruína Predita | 7 | 2 | 120% ATQ | `class_trials.py:1104` |
| Véu Premonitório | 9 | 4 | Barreira própria 70% ATQ 2T; Debuffs recebidos −10% | `class_trials.py:1108` |
| Augúrio Favorável | 18 | 4 | +10% ATQ 2T (você ou aliado) | `class_trials.py:1114` |
| Selo da Queda | 34 | 3 | 100% ATQ, −10% DEF 2T | `class_trials.py:1126` |
| Agoureiro · Mau Agouro | — | 2 | 95% ATQ, −10% ATQ 2T; próxima Arte de Agoureiro +20% | `path_arts.py:338` |
| Agoureiro · Destino Lento | — | 3 | 70% ATQ, −18% AGI 2T; +20% na próxima | `path_arts.py:353` |
| Agoureiro · Condenação | 38 | 4 | 80% ATQ; +20% na próxima | `path_arts.py:574` |
| Agoureiro · Eclipse Previsto | — | 5 | 150% ATQ; com Presságio Ofensivo, −15% Cura recebida 2T | `path_arts.py:805` |
| Invocador · Lobo | — | 2 | 125% ATQ | `path_arts.py:368` |
| Invocador · Coruja | — | 3 | 85% ATQ, −15% AGI 2T | `path_arts.py:380` |
| Invocador · Urso | 38 | 3 | Barreira própria 100% ATQ 2T | `path_arts.py:588` |
| Invocador · Tríade Encarnada | — | 5 | Repete a última fera, mais forte (155% / 95% e −20% AGI / Barreira 120%) | `path_arts.py:830` |

### 2.6 Luminar — recurso: Fulgor / Julgamento (2T)

| Arte | Nv | Rec | O que faz | Runtime |
|---|---|---|---|---|
| Fulgor | 1 | 2 | 110% ATQ | `class_trials.py:1276` |
| Renovação | 4 | 2 | Cura 85% ATQ (você ou aliado) | `class_trials.py:1279` |
| Égide Solar | 7 | 3 | Barreira 90% ATQ 2T | `class_trials.py:1283` |
| Julgamento | 9 | 3 | 130% ATQ, −15% Cura recebida 2T | `class_trials.py:1288` |
| Luz Restauradora | 18 | 4 | Cura 70% ATQ + Barreira 35% ATQ 2T | `class_trials.py:1293` |
| Explosão Solar | 34 | 3 | 85% ATQ em todos | `class_trials.py:1303` |
| Guardião · Cura Solar | — | 2 | Cura 100% ATQ | `path_arts.py:396` |
| Guardião · Égide Compartilhada | — | 4 | Barreira 90% ATQ no aliado + 45% em você, 2T | `path_arts.py:409` |
| Guardião · Purgação Luminosa | 38 | 4 | Cura 65% ATQ | `path_arts.py:603` |
| Guardião · Aurora Guardiã | — | 5 | Cura 55% ATQ em todos os aliados | `path_arts.py:843` |
| Inquisidor · Lança de Luz | — | 2 | 135% ATQ | `path_arts.py:425` |
| Inquisidor · Selo da Penitência | — | 3 | 100% ATQ, −20% Cura recebida 2T | `path_arts.py:436` |
| Inquisidor · Purga Ardente | 38 | 4 | 120% ATQ | `path_arts.py:621` |
| Inquisidor · Veredito | — | 5 | 170% ATQ; +10% CRIT com Debuff | `path_arts.py:856` |

"—" no Nv: as Artes de Caminho sem nível próprio em `arts.py:229-311` seguem a liberação do Caminho.

### 2.7 Talentos (`src/asterion/domain/talents.py`)

Só 6 dos 12 tiers estão implementados: Nv 5, 15, 25, 35, 45, 55 (`talents.py:9-11`). Os tiers 10, 20, 30, 40, 50 e 60 estão **vazios**. Cada tier tem 3 opções: Pressão / Resistência / Técnica.

| Classe | Linhas | Resumo |
|---|---|---|
| Sentinela | `talents.py:47-106` | Nv5 +1% ATQ / +1% HP / Ritmo de Guarda (+5% AGI após Retaliação). Nv15 +4 p.p. PER com Retaliação / +2% DEF / próxima Barreira +6% após Defender. Nv25 +3% dano contra −DEF / +5% DEF após levar golpe ≥8% HP / Retaliação +1T. Nv35 +2 p.p. CRIT / Barreiras recebidas +5% / +4% DEF após Retaliação. Nv45 +2 p.p. PER / Defender +2 p.p. / 1 Retaliação ao cair a ≤50% HP. Nv55 +4% dano em alvo ≤40% / +7% DEF com ≤35% HP / Debuff seguinte −10% após Defender |
| Errante | `talents.py:107-159` | Nv5 +1% ATQ / +1% HP / +3% AGI. Nv15 +4 p.p. PER com Oportunismo / +1 p.p. Esquiva / +5 p.p. CRIT após Esquiva. Nv25 +2 p.p. CRIT / +2% DEF / +5% AGI ao aplicar efeito negativo. Nv35 Oportunismo 8→10% / +5% DEF com ≤40% HP / +4 p.p. PER após Esquiva. Nv45 +2 p.p. PER / −8% DoT recebido / +5% AGI após Oportunismo. Nv55 +4% dano em alvo ≤35% / −8% no 1º Dano Direto recebido / +10 p.p. Esquiva na 1ª vez com ≤30% HP |
| Vigia | `talents.py:160-215` | Nv5 +1% ATQ / +1% HP / +3% AGI. Nv15 +2 p.p. CRIT / +2% DEF / Mira +1T. Nv25 +2 p.p. PER / −7% no 1º Dano Direto recebido / Mira extra 1×/alvo. Nv35 +3% dano com ≥2 Miras / +8% DEF na 1ª vez ≤40% HP / preserva 1 Mira ao trocar alvo. Nv45 +2 p.p. CRIT com ≥3 Miras / −8% DoT recebido / +5% AGI ao aplicar −AGI. Nv55 +4% dano em alvo ≤35% / +6% DEF com ≤35% HP / +3 p.p. PER com Mira máxima |
| Tecelão | `talents.py:216-274` | Nv5 +1% ATQ / +1% HP / +3% AGI. Nv15 +2 p.p. CRIT / +2% DEF / Trama 2→3T. Nv25 +2 p.p. PER / Barreiras recebidas +5% / +5% AGI ao consumir Trama. Nv35 Trama ofensiva +2 p.p. / +5% DEF sob Barreira / 1ª Trama que expira renova 1T. Nv45 +3% dano em alvo com DoT / 1ª Barreira +10% / +3 p.p. PER ao consumir Trama. Nv55 +4% com Trama em alvo ≤40% / Barreira de 6% HP na 1ª vez ≤30% / Trama +2 p.p. CRIT ou +2% |
| Oráculo | `talents.py:275-330` | Nv5 +1% ATQ / +1% HP / +3% AGI. Nv15 Presságio ofensivo +2 p.p. PER / +2% DEF / Presságio +1T. Nv25 +2 p.p. CRIT / +5% DEF sob Barreira / +5% AGI ao aplicar Presságio. Nv35 Presságio ofensivo +2% / −7% no 1º Dano Direto / 1º Presságio que expira renova. Nv45 +3% dano em alvo com Debuff / Debuff recebido −6% / +3% AGI ao consumir. Nv55 +4% em alvo ≤35% / Barreira 6% HP na 1ª vez ≤30% / Presságio +3% ou +2 p.p. CRIT |
| Luminar | `talents.py:331-393` | Nv5 +1% ATQ / +1% HP / +3% AGI. Nv15 Julgamento +2 p.p. CRIT / +2% DEF / Fulgor/Julgamento +1T. Nv25 +2 p.p. PER / Barreiras aplicadas +4% / +4% AGI ao consumir. Nv35 Julgamento +2% / Cura em alvo ≤40% +5% / 1º Fulgor/Julgamento que expira renova. Nv45 +3% em alvo com Cura reduzida / +5% DEF sob Barreira / +4% DEF ao curar com Fulgor. Nv55 +4% em alvo ≤35% / Cura 5% HP na 1ª vez ≤30% / Fulgor +2% ou Julgamento +2 p.p. PER |

### 2.8 Passivas

| Tipo | Nome | O que faz | Código |
|---|---|---|---|
| Raça Remanescente | Adaptabilidade | +1,5% HP, ATQ, DEF, AGI | `src/asterion/bot/creation_catalog.json:18` |
| Raça Velado | Eco do Véu | Buffs longos duram mais em você; Debuffs fixam com mais dificuldade | `creation_catalog.json:29` |
| Raça Cinéreo | Tenacidade Cinérea | Defender 45% → 52% | `creation_catalog.json:40`; `combat.py:5547` |
| Raça Hemário | Fome Hemária | Com ≤40% HP, Vampirismo +12%, teto 3% do HP por ação | `creation_catalog.json:51` |
| Raça Alvorano | Primeiro Clarão | +5% AGI; Debuffs numéricos −12% | `creation_catalog.json:62` |
| Caminho Bastião | Fortaleza | Barreiras +10%; Defender que gera Retaliação dá Barreira de 4% HP | `src/asterion/domain/paths.py:42` |
| Caminho Devastador | Ímpeto Doloroso | Levar golpe ≥8% HP: próxima Arte direta +12% em 2T | `paths.py:56` |
| Caminho Carrasco | Sentença | +8% contra alvo ≤40% HP | `paths.py:70` |
| Caminho Sabotador | Interferência | Debuffs de 1–2T ganham +1T (até 3T) | `paths.py:83` |
| Caminho Atirador | Mira Perfeita | Até 4 Miras; +3 p.p. PER cada; 4 Miras +6 p.p. CRIT | `paths.py:96` |
| Caminho Rastreador | Rastros Múltiplos | 2 Miras por alvo, até 3 alvos | `paths.py:110` |
| Caminho Conjurador | Convergência | Trama por dano +15%; por Cura/Barreira +6% | `paths.py:123` |
| Caminho Rúnico | Inscrição | Trama por Cura/Barreira +15%; por dano +6% | `paths.py:136` |
| Caminho Agoureiro | Mau Presságio | Presságio Ofensivo +16%; Defensivo +12% | `paths.py:149` |
| Caminho Invocador | Tríade | Manifestação diferente em 2T: +12% | `paths.py:162` |
| Caminho Guardião | Aurora | Fulgor em Cura/Barreira +15%; Julgamento +6% | `paths.py:175` |
| Caminho Inquisidor | Julgamento Implacável | Julgamento em dano +15%; Fulgor +6% | `paths.py:188` |
| Classe | Recursos | Ver Recursos v0.2.0 Parte 3 (Retaliação, Brecha, Mira, Trama, Presságio, Fulgor/Julgamento) | — |

---

## 3. Diagnóstico

### 3.1 O que deixa o combate fácil demais

| # | Problema | Por quê | Onde |
|---|---|---|---|
| F1 | **Barreira própria quase sempre ativa** | Muralha Breve, Escudo de Cinzas, Véu Entrelaçado, Véu Premonitório, Urso, Runa de Guarda e Égide Solar duram 2T com Recarga 3. A Barreira fica no ar 2 de cada 3 turnos, e junto com Defender e Poção o golpe pesado do inimigo perde o perigo | §2.1–2.6 |
| F2 | **Cura própria a cada 2 turnos** | Renovação (85% ATQ, Rec 2) e Cura Solar (100% ATQ, Rec 2) deixam o Luminar se curar em ciclo, sem custo. A Poção vira opcional | `class_trials.py:1279`, `path_arts.py:396` |
| F3 | **Arte é sempre melhor que o Ataque Básico** | Toda Arte de Rec 2 dá 110–140% sem custo nenhum. Não existe escolha: é só apertar a Arte que estiver pronta | §2 |
| F4 | **Defender não tem tempo certo** | Reduz 45% em qualquer turno. Defender no turno do golpe pesado e num turno qualquer vale o mesmo, salvo pela Retaliação do Sentinela | `combat.py:5541` |
| F5 | **Redes de segurança em HP baixo** | Persistência, Sobrevivência, Último Horizonte, Véu de Emergência, Última Visão, Último Alvorecer, Instinto de Fuga e Fome Hemária salvam o jogador perto da morte. Já são "1ª vez no combate", o que é aceitável | §2.7, §2.8 |

### 3.2 O que é inútil ou quase

| # | Item | Por quê |
|---|---|---|
| I1 | Talentos Nv5 de +1% ATQ / +1% HP (6 classes) | Do lado de +3% AGI, quase não muda nada. Ninguém escolhe |
| I2 | Postura de Ferro (Defender +2 p.p.) | 45% → 47%. Não se sente |
| I3 | Pele Endurecida / Couro de Campo (−8% dano de DoT) | Só importa contra DoT, que é minoria entre os inimigos |
| I4 | Tiers 10, 20, 30, 40, 50, 60 vazios | Metade dos pontos de Talento não tem onde gastar (`talents.py:11`) |

### 3.3 O que não puxa para defesa, poção ou combo

| # | Item | Por quê |
|---|---|---|
| N1 | Poção | 22% e Recarga 2 está bom, mas nada no combate pede para guardar a Poção para um momento certo |
| N2 | Ação Preparada do inimigo | Já existe e já aparece na tela ("☄️ … prepara um golpe pesado"), mas responder bem não dá nada além de "levar menos dano" |
| N3 | Artes finais (Rec 5) | Dão o maior dano sem risco nenhum. No Souls, o golpe mais forte deixa você exposto |
| N4 | Combos | Já existem em todas as classes (Retaliação, Brecha, Mira, Trama, Presságio, Fulgor/Julgamento, Marca da Morte, cadeia do Agoureiro, Tríade). O problema é que errar a ordem só tira o bônus, sem perigo. Com F1 e F2, isso basta para vencer |

### 3.4 O que já está bom para o estilo Souls (manter)

- Defender proibido duas vezes seguidas (`combat.py:1603`): é o "fôlego" do Souls.
- Ação Preparada com janela de resposta (GDD linhas 617–629): é a telegrafia do Souls.
- IA previsível (2 ofensivas → Defender): o jogador aprende o ritmo do inimigo.
- Passo Velado (Errante): é a "rolagem" do Souls.
- Retaliação (Sentinela) e Brecha (Errante): já premiam ordem e tempo.

---

## 4. Proposta (tudo **PROPOSTA**, aguardando o autor)

Ideia geral: **não tirar poder, e sim cobrar tempo e risco.** As propostas preferem regras sem número novo. Quando há número, ele é % ou multiplicador e vira lacuna na §7.

### 4.1 Defesa no tempo certo — `[Nome — narrative-designer]` (placeholder: "Defesa Perfeita")

- **Regra:** Defender na oportunidade de resposta a uma Ação Preparada (a janela que o GDD já garante, linha 621) e ainda estar defendendo quando ela resolve = Defesa Perfeita.
- **Efeito 1 (PROPOSTA):** a redução do Defender sobe de 45% para **45% + 20 p.p. = 65%** só contra esse golpe. Cinéreo e Postura de Ferro somam por cima, como hoje.
- **Efeito 2:** abre a **Janela de Contra-ataque** (§4.2).
- Defender fora da janela continua igual (45%).
- Passo Velado usado na mesma janela também conta como Defesa Perfeita ("esquiva perfeita").

### 4.2 Janela de Contra-ataque — `[Nome — narrative-designer]`

- Gera: só a Defesa Perfeita.
- Consome: o próximo Ataque Básico **ou** Arte de Dano Direto do jogador contra a fonte do golpe.
- **Bônus (PROPOSTA):** **+20% de potência**.
- **Duração:** 1T (a próxima oportunidade do jogador). Se não usar, some.
- Não gera nem consome Brecha, Trama, Presságio, Mira, Fulgor/Julgamento. Pode ser usada **junto** com eles (soma na mesma linha de potência). Ver L3.
- Sentinela: a Defesa Perfeita também gera Retaliação, como qualquer Defender que reduz Dano Direto. Ver L4 sobre acumular.
- Tela, no cartão do jogador: `⚔️ Contra-ataque · 1T` (rascunho).

### 4.3 Telegrafia dos inimigos

- **Regra (PROPOSTA):** toda Elite e todo Chefe tem pelo menos 1 Ação Preparada; Comuns podem ter. Quantas Comuns: L5.
- A Ação Preparada é o golpe que mata quem não responde. O tamanho do golpe é da escala nova (outro agente).
- A tela já mostra `☄️ X prepara um golpe pesado.` (`combat_ui.py:809`). **Não** mostrar o nome do golpe nem a dica "Defenda agora" no combate (o jogador aprende). Dica uma vez só, no primeiro combate depois do Prólogo: L6.
- **Barreira do inimigo:** quem cria Barreira usa o índice 13 da tupla como duração. Toda criatura que deveria ter Barreira precisa de duração > 0; o QA confere o catálogo (CA9).

### 4.4 Custo com risco nas Artes fortes — "Exposição"

- **Regra (PROPOSTA, sem número novo):** depois de usar uma Arte de Recarga 5, o jogador **não pode Defender na oportunidade seguinte**. É a mesma trava que já existe para Defender duas vezes (`combat.py:1603`), só que disparada pela Arte forte.
- Efeito no jogo: usar o golpe final na hora errada (antes de um golpe preparado) é arriscado. Usar logo depois de uma Defesa Perfeita é seguro.
- Artes afetadas (Rec 5): Última Muralha, Ruptor, Ceifa, Colapso Preparado, Disparo Terminal, Rasgo Conjurado, Círculo Rúnico, Eclipse Previsto, Tríade Encarnada, Aurora Guardiã, Veredito.
- Alternativa com número: L7.

### 4.5 Barreira e cura própria

- **F1 — Barreira (PROPOSTA):** Barreiras **em si mesmo** passam de Recarga 3 para **Recarga 4**. O efeito e a duração (2T) não mudam. Assim a Barreira cobre 2 de cada 4 turnos, e o jogador escolhe quando erguê-la (de preferência antes do golpe preparado). Barreiras em aliado não mudam. L8.
- **F2 — Cura (PROPOSTA, sem número novo):** Arte de Cura **em si mesmo** não pode ser usada em duas oportunidades seguintes do jogador (mesma trava do Defender). Cura em aliado não muda. L9.

### 4.6 Poção

- Não muda número: 22% do HP Máximo, gasta a vez, Recarga 2.
- O papel da Poção vem da escala nova (dano do inimigo maior) e da telegrafia: beber no turno em que o inimigo prepara o golpe = levar o golpe sem Defender. É o "estus" do Souls: salva, mas na hora certa.
- Limite por combate: L10 (recomendação: não ter).

### 4.7 Combos na ordem certa

Os combos de cada classe ficam como estão (incluindo Brecha e Urdidura, já aprovadas). O que muda:
- A **Janela de Contra-ataque** (§4.2) vira o "combo universal": Defender no tempo → golpe forte.
- Sequência ideal por classe (só para tutorial e textos; sem regra nova):

| Classe | Abre | Prepara | Fecha |
|---|---|---|---|
| Sentinela | Defesa Perfeita (gera Retaliação + Janela) | — | Golpe de Rechaço / Contra-Golpe |
| Errante | Arte com DoT/Debuff (gera Brecha) | Passo Velado na janela | Arte de Dano Direto (consome Brecha + Janela) |
| Vigia | Acertos que geram Mira | Olho da Vigília | Tiro Calculado / Disparo Terminal |
| Tecelão | Arte A (gera Trama) | Defesa Perfeita | Arte B diferente (consome Trama + Janela) |
| Oráculo | Arte com Debuff (Presságio Ofensivo) | Defesa Perfeita | Arte de dano no alvo |
| Luminar | Arte de dano (gera Fulgor) | Defesa Perfeita | Cura/Barreira (consome Fulgor) ou Julgamento → dano |

### 4.8 Talentos

- **Não trocar** os Talentos atuais (evita quebrar builds salvas).
- **Preencher os tiers vazios** (Nv 10, 20, 30, 40, 50, 60) com Talentos de estilo Souls. Esqueleto (nomes e números são placeholder/PROPOSTA; L11):

| Tier | Pressão | Resistência | Técnica |
|---|---|---|---|
| 10 | `[Talento]` Janela de Contra-ataque +5% | `[Talento]` Defesa Perfeita +3 p.p. | `[Talento]` Janela dura até usar ou 2T |
| 20 | `[Talento]` +X% no 1º golpe após Poção | `[Talento]` Poção cura +X% com ≤30% HP | `[Talento]` Poção não gasta a vez 1× por combate |
| 30–60 | A definir depois de medir 10 e 20 | | |

- Os Talentos de +1% (I1) e Postura de Ferro (I2) ficam para revisão depois da escala nova. L12.

### 4.9 Rascunho de tela — detalhe de um Talento novo (ordem das linhas: Bônus, Duração, restante)

```
🛡️ **[Talento — narrative-designer]**

*(descrição — narrative-designer)*

⚔️ **Bônus** · `+5% no Contra-ataque`
⏳ **Duração** · `1 Turno`
✨ **Gera** · `Defesa Perfeita`
🎋 **Categoria** · `Pressão`
⭐ **Requisito** · `Nv. 10`
```

---

## 5. Exemplos (relativos; o absoluto vem da escala nova)

Os números abaixo usam "G" = dano do golpe preparado do inimigo, só para comparar.

| Resposta do jogador ao golpe preparado | Dano recebido |
|---|---|
| Não faz nada / bebe Poção | 1,00 × G |
| (comparação) Defender contra um golpe normal, sem telegrafia | 0,55 × aquele golpe |
| Defesa Perfeita (PROPOSTA) | 0,35 × G, e o próximo golpe do jogador sai com +20% |
| Defesa Perfeita de Cinéreo (PROPOSTA) | 0,28 × G |
| Passo Velado na janela | quase 0, e abre a Janela |

Leitura: quem ignora a telegrafia leva quase 3 vezes o dano de quem responde certo. Isso, junto com a escala nova, é o que faz o jogador só com Ataque Básico morrer ~1 em 3.

---

## 6. Onde esta spec toca a de Recursos de Classe (v0.2.0)

| Ponto | Recursos v0.2.0 | Esta spec | Conflito? |
|---|---|---|---|
| Brecha (Errante) | Valores aprovados (+10/+15/+6%, 2T, 1 alvo) | Não muda. Janela de Contra-ataque não gera nem consome Brecha; podem ser usadas juntas | Não. L3 decide se somam |
| Brecha × Marca da Morte | Não acumulam | Não muda | Não |
| Retaliação (Sentinela) | Gera ao Defender reduzindo Dano Direto | Defesa Perfeita também gera (é um Defender) | Não. L4 decide se Janela + Retaliação somam |
| Trama / Urdidura | Trama +10%; "Urdidura" é a cadeia da Provação | Não muda | Não |
| Presságio, Mira, Fulgor/Julgamento | Sem mudança | Sem mudança | Não |
| Menu Passivas (Parte 3) | Mostra Raça, Recurso de Classe e Caminho | Defesa Perfeita e Janela são regra **de todos**, não de classe. Proposta: explicar no tutorial/Ajuda, não no menu Passivas | Não. L13 |
| Ordem das linhas (§4.0) | Bônus → Duração → restante | Seguida em §4.2 e §4.9 | Não |
| Linha das Artes | Cada Arte mostra se gera/consome recurso | Artes de Rec 5 ganham a linha `⚠️ Exposição · Sem Defender no próximo turno` (por último, no "restante") | Não |

---

## 7. Lacunas para o autor

**L1. Aprovar a ideia geral** (Defesa Perfeita + Janela + Exposição + travas de Barreira/Cura)?
- **Recomendo sim**: tudo usa peças que já existem (Ação Preparada, trava do Defender).

**L2. Defesa Perfeita: quanto a mais de redução?** A) +20 p.p. (65%). B) +15 p.p. (60%). C) Bloqueio total do golpe.
- **Recomendo A.** C tira o perigo demais.

**L3. Janela de Contra-ataque: quanto?** A) +20%. B) +15%. C) +25%. E soma com Brecha/Trama/Presságio? Sim / Não.
- **Recomendo A, somando.** Premia quem junta Defesa Perfeita com o combo da classe.

**L4. Sentinela: Janela + Retaliação somam?** A) Sim. B) Não, vale a maior.
- **Recomendo A.** O Sentinela é a classe da defesa; deve ser a que mais ganha com ela.

**L5. Quantas Comuns têm Ação Preparada?** A) Nenhuma (só Elite e Chefe). B) Mais ou menos 1 em cada 3 Comuns. C) Todas.
- **Recomendo B.** Sem golpe preparado, a Comum não ensina a defender; com todas, fica repetitivo.

**L6. Dica "Defenda agora"?** A) Nunca. B) Só uma vez, na 1ª Ação Preparada depois do Prólogo. C) Sempre.
- **Recomendo B.**

**L7. Exposição.** A) Sem Defender na oportunidade seguinte (sem número novo). B) +15% de dano recebido até o próximo turno. C) Nenhum custo.
- **Recomendo A.**

**L8. Barreira em si mesmo: Recarga 3 → 4?** A) Sim. B) Não mudar até medir com a escala nova.
- **Recomendo B primeiro, A se a medição mostrar Barreira quase sempre ativa.**

**L9. Cura em si mesmo: proibir duas seguidas?** A) Sim. B) Não.
- **Recomendo A.**

**L10. Limite de Poções por combate?** A) Sem limite (só o Inventário e a Recarga 2). B) 3 por combate.
- **Recomendo A.** O Inventário e o custo de fabricar já limitam.

**L11. Talentos dos tiers vazios:** aprovar o esqueleto do Nv10 e Nv20 (§4.8) para o systems-designer fechar os números?
- **Recomendo sim**, sem mexer nos tiers já ocupados.

**L12. Talentos fracos (I1, I2):** revisar agora ou depois da escala nova?
- **Recomendo depois**, para não mexer duas vezes.

**L13. Onde explicar a Defesa Perfeita:** A) Ajuda + dica única (L6). B) Também no menu Passivas.
- **Recomendo A**, para não misturar regra de todos com passiva de Raça/Classe/Caminho.

**L14. Nomes** de "Defesa Perfeita", "Janela de Contra-ataque" e "Exposição": são placeholders; o narrative-designer propõe 3 variantes depois da aprovação.

---

## 8. Critérios de aceite (para o QA)

Defesa Perfeita e Janela:
- CA1. Defender na janela de resposta de uma Ação Preparada reduz o golpe pelo valor aprovado em L2; Defender contra golpe normal continua 45%.
- CA2. Cinéreo (+7 p.p.) e Postura de Ferro (+2 p.p.) continuam somando por cima.
- CA3. A Defesa Perfeita abre a Janela; o próximo Ataque Básico ou Arte de Dano Direto contra a fonte recebe o bônus de L3; depois disso a Janela some.
- CA4. A Janela some sozinha após 1T se não for usada.
- CA5. Passo Velado na janela abre a Janela.
- CA6. Brecha, Trama, Presságio, Mira e Fulgor/Julgamento continuam com os valores da Recursos v0.2.0 (os testes atuais desses recursos passam sem mudança).
- CA7. Defender duas vezes seguidas continua proibido.

Telegrafia:
- CA8. Toda Elite e todo Chefe têm pelo menos 1 ação com índice 8 = `True` (Preparada).
- CA9. Toda ação de inimigo que concede Barreira tem índice 13 > 0; ações com 13 = 0 não concedem Barreira.
- CA10. A tela continua mostrando `☄️ X prepara um golpe pesado.` sem o nome do golpe.

Risco:
- CA11. Depois de uma Arte de Recarga 5, `defend` não aparece em `allowed_actions` na oportunidade seguinte (se L7-A).
- CA12. Cura em si mesmo não fica disponível na oportunidade seguinte (se L9-A); cura em aliado fica.
- CA13. Poção continua 22% do HP Máximo e Recarga 2.

Talentos e telas:
- CA14. Talentos atuais (tiers 5, 15, 25, 35, 45, 55) não mudam; builds salvas continuam válidas.
- CA15. Telas de detalhe de Arte, Talento e Passiva seguem a ordem Bônus/Dano → Duração → restante.

Alvo de dificuldade (com a escala nova aplicada):
- CA16. Simulação: personagem do mesmo nível de uma Comum, só Ataque Básico, sem Poção e sem Defender, morre em cerca de 1 de cada 3 lutas (faixa aceitável a definir pelo systems-designer).
- CA17. Mesma simulação, usando Defesa Perfeita nos golpes preparados, Artes e Poção: morre bem menos (meta a definir pelo systems-designer).
