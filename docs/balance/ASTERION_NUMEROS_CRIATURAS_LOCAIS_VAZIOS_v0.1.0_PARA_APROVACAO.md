# Números das 10 criaturas dos Locais vazios (v0.1.0, para aprovação)

- Data: 2026-12-09. Estado: **proposta, nada aplicado em `src/` nem em `tests/`**.
- Base: `docs/specs/ASTERION_CRIATURAS_LOCAIS_VAZIOS_PROPOSTA_v0.1.0.md` (seção 0 e seção 5) e `docs/balance/ASTERION_ESCALA_NOVA_v1.0.0_FINAL.md` (a "Escala"). Pelo `SOURCE_AUTHORITY.md`, a Escala é a Baseline Numérica v2.0 (arredondamento `ceil` uma vez no fim, §1), que substitui a v1.0. Usei `ceil`.
- Código lido só para comparação: `src/asterion/domain/road.py` (criaturas, pools por Local, Desbravar) e `creature_kits.py`.
- Posto de Nareth: sem criatura, por decisão do autor.

## 0. Como ler

- **Escala §3.4** é a tabela da "Criatura Equilibrada" (arquétipo `balanced`, multiplicador 1,00 em tudo) por categoria. Para Comum, HP/ATQ/DEF/AGI saem direto dela. Fórmula: `ceil(K(n) × Comum × arquétipo × variante × escalas)` (§2.2).
- **Arquétipo** (`balanced`, `brute`, `predator`, `armored`, `caster`, `controller`) é o "jeito" da criatura: multiplica HP/ATQ/DEF/AGI. A Escala diz que os arquétipos "não mudam" (§2.2), mas não diz qual criatura usa qual. Por isso o arquétipo é pergunta (P1). Os números abaixo usam `balanced` (valor direto da Escala).
- **max_level** só limita o nível da criatura (`min(nível de referência, max_level)`, `road.py:3610`). A criatura continua no pool para sempre depois do `unlock_level`. Nas Terras do Ocaso vale `clamp(jogador + k, unlock, max)` (§2.3).
- **Peso no pool**: cada Local soma 100, e há teste que exige isso (`tests/test_altos_opening.py:35`, `test_altos_p26.py:33`, `test_altos_p28.py:39`). Por isso a criatura nova obriga a renormalizar os pesos (o programmer ajusta os testes).
- **Barreira, duração**: campos 12 e 13 da tupla da ação (`road.py:4369-4370`). Duração 0 não concede barreira.
- **Fonte**: "Escala §x" = valor definido; "pergunta ao autor (Px)" = a Escala não define, e há opção recomendada.

## 1. Meta de morte da categoria Comum (conferência, sem recalcular)

Fonte: `docs/balance/CRIATURAS_KIT_ANTES_DEPOIS_2026-12-09.md` (commit 62b7d15), tabela "Resumo por categoria (depois)".

| Categoria | Criaturas | Só ataque básico (meta) | Com recursos (meta) | Na meta nas duas políticas |
|---|---|---|---|---|
| Comum | 44 | 30% (34%) | 5% (9%) | 33 de 44 |

- Comum segue a meta registrada: **34% no kit (ataque básico)**, média medida 30%. Antes da calibração a medição era 39% (`MEDICAO_CRIATURAS_2026-12-09.txt`).
- As 10 criaturas novas **não foram medidas**. Os coeficientes de dano delas ainda não existem (P5). Quando existirem, precisam entrar na medição.
- Observação (P8): a Escala §2.10 diz que, com o limite de 1 Poção contra Comum, a referência real "usando recursos" é 25%, e não os 9% (3 Poções) usados como meta no relatório de kits.

## 2. Valores de chance (iguais para as 10)

| Item | Valor | Fonte |
|---|---|---|
| Crítico base | 5 p.p., dano ×1,5 | Escala §2.4 (não muda) |
| Drop de Poção de Cura, Comum | 5% | Escala §2.10 |
| `variant_chance` | é do Local, não da criatura; **não muda** | `road.py` (perfis de Caçada) |

Não existe campo de "chance" por ação de criatura na tupla.

## 3. Tabelas por criatura

Estatísticas (HP/ATQ/DEF/AGI) em `balanced`, Comum, Escala §3.4. "Nível de entrada" = `unlock_level` aprovado pelo autor (Região). Os vizinhos vêm de `road.py`.

### 3.1 Roedor de Escombro (Ruínas do Vigia, Terras do Ocaso)

Vizinhos: mínima atual **Carniçal de Fuligem** 5/8 (peso 25); seguinte **Mariposa de Brasa** 6/9 (peso 20); depois Vigia Rachado 7/10 (peso 32).

| Campo | Valor | Fonte |
|---|---|---|
| Categoria | Comum | Proposta seção 0 (decisão 6) |
| unlock_level | 1 | Proposta seção 0 (decisão 4) |
| max_level | **5** | pergunta ao autor (P2); sobrepõe o Carniçal (unlock 5) |
| Peso na Caçada | **25** (Carniçal 25 para 18, Vigia 32 para 24, Mariposa 20 para 15, Custódio sem Rosto 20 para 15, Custódio do Poente 3 fica) | pergunta ao autor (P3) |
| HP/ATQ/DEF/AGI no unlock (Nv.1) | 40 / 14 / 5 / 5 | Escala §3.4 |
| HP/ATQ/DEF/AGI no max (Nv.5) | 49 / 16 / 6 / 6 | Escala §3.4 |
| Nível da criatura | `clamp(jogador + k, 1, 5)`, k em {0,1,2} | Escala §2.3 |
| Barreira / duração | 0 / 0 (sem barreira) | pergunta ao autor (P6) |
| Chance | seção 2 | Escala §2.4, §2.10 |

### 3.2 Lesma de Turfa (Baixios Enredados, Vales)

Vizinhos: mínima atual **Aranha de Cipó** 13/16 (peso 22) e **Cervo do Nó** 13/17 (peso 20); seguinte **Sanguessuga de Turfa** 15/18 (peso 22).

| Campo | Valor | Fonte |
|---|---|---|
| Categoria | Comum | Proposta seção 0 |
| unlock_level | 11 | Proposta seção 0 |
| max_level | **14** | pergunta ao autor (P2); sobrepõe 13 |
| Peso na Caçada | **20** (Aranha 22 para 18, Cervo 20 para 16, Sanguessuga 22 para 17, Casca Errante 18 para 14, Mariposa 15 para 12; Viúva 1 e Carrasco 2 ficam) | pergunta ao autor (P3) |
| HP/ATQ/DEF/AGI no Nv.11 | 64 / 21 / 8 / 8 | Escala §3.4 |
| HP/ATQ/DEF/AGI no Nv.14 | 74 / 25 / 9 / 9 | Escala §3.4 |
| Barreira / duração | 0 / 0 | pergunta ao autor (P6) |
| Chance | seção 2 | Escala §2.4, §2.10 |

### 3.3 Broto Estrangulador (Claustro das Raízes, Vales)

Vizinhos: mínima atual **Casca Errante** 15/19 (Incomum, peso 35); seguinte **Mariposa do Breu Verde** 16/19 (peso 30); depois Vigia Enraizado 18/20 (peso 32).

| Campo | Valor | Fonte |
|---|---|---|
| Categoria | Comum | Proposta seção 0 |
| unlock_level | 11 | Proposta seção 0 |
| max_level | **15** | pergunta ao autor (P2); sobrepõe 15 |
| Peso na Caçada | **35** (Casca 35 para 22, Mariposa 30 para 19, Vigia Enraizado 32 para 21; Carrasco 3 fica) | pergunta ao autor (P3) |
| HP/ATQ/DEF/AGI no Nv.11 | 64 / 21 / 8 / 8 | Escala §3.4 |
| HP/ATQ/DEF/AGI no Nv.15 | 78 / 26 / 9 / 10 | Escala §3.4 |
| Barreira / duração | 0 / 0 | pergunta ao autor (P6) |
| Chance | seção 2 | Escala §2.4, §2.10 |

### 3.4 Lebre de Marco Torto (Campos Invertidos, Nareth)

Vizinhos: mínima atual **Escaravelho de Canal** 23/26 (peso 22; tem barreira 0,70 por 2 turnos) e **Cervo do Horizonte** 23/27 (peso 20); seguinte **Serpe das Campinas** 25/28 (peso 22).

| Campo | Valor | Fonte |
|---|---|---|
| Categoria | Comum | Proposta seção 0 |
| unlock_level | 21 | Proposta seção 0 |
| max_level | **24** | pergunta ao autor (P2); sobrepõe 23 |
| Peso na Caçada | **20** (Escaravelho 22 para 18, Cervo 20 para 16, Serpe das Campinas 22 para 17, Casco 18 para 14, Mariposa do Eixo 15 para 12; Serpe do Eixo 1 e Custódio Invertido 2 ficam) | pergunta ao autor (P3) |
| HP/ATQ/DEF/AGI no Nv.21 | 103 / 34 / 12 / 13 | Escala §3.4 |
| HP/ATQ/DEF/AGI no Nv.24 | 118 / 39 / 14 / 14 | Escala §3.4 |
| Barreira / duração | 0 / 0 | pergunta ao autor (P6) |
| Chance | seção 2 | Escala §2.4, §2.10 |

### 3.5 Aferidor Solto (Observatório do Eixo, Nareth)

Vizinhos: mínima atual **Casco Invertido** 25/29 (Incomum, peso 35); seguinte **Mariposa do Eixo** 26/29 (peso 30); depois Vigia do Meridiano 28/30 (peso 32).

| Campo | Valor | Fonte |
|---|---|---|
| Categoria | Comum | Proposta seção 0 |
| unlock_level | 21 | Proposta seção 0 |
| max_level | **25** | pergunta ao autor (P2); sobrepõe 25 |
| Peso na Caçada | **35** (Casco 35 para 22, Mariposa 30 para 19, Vigia do Meridiano 32 para 21; Custódio Invertido 3 fica) | pergunta ao autor (P3) |
| HP/ATQ/DEF/AGI no Nv.21 | 103 / 34 / 12 / 13 | Escala §3.4 |
| HP/ATQ/DEF/AGI no Nv.25 | 124 / 41 / 14 / 15 | Escala §3.4 |
| Barreira / duração | 0 / 0 | pergunta ao autor (P6) |
| Chance | seção 2 | Escala §2.4, §2.10 |

### 3.6 Caramujo de Horto (Hortos Hemaris, Várzeas)

Vizinhos: mínima atual **Aranha de Junco** 33/36 (peso 22) e **Cervo Ferrugem** 33/37 (peso 19); seguinte **Lampreia de Várzea** 35/38 (peso 20).

| Campo | Valor | Fonte |
|---|---|---|
| Categoria | Comum | Proposta seção 0 |
| unlock_level | 31 | Proposta seção 0 |
| max_level | **34** | pergunta ao autor (P2); sobrepõe 33 |
| Peso na Caçada | **19** (Aranha 22 para 18, Cervo 19 para 15, Lampreia 20 para 16, Enxerto 18 para 14, Mariposa de Soro 16 para 13; Viúva Rubra 2 e Coletor 3 ficam) | pergunta ao autor (P3) |
| HP/ATQ/DEF/AGI no Nv.31 | 164 / 54 / 19 / 20 | Escala §3.4 |
| HP/ATQ/DEF/AGI no Nv.34 | 189 / 62 / 22 / 23 | Escala §3.4 |
| Barreira / duração | 0 / 0 | pergunta ao autor (P6) |
| Chance | seção 2 | Escala §2.4, §2.10 |

### 3.7 Enguia de Tubo (Galerias de Transferência, Várzeas)

Vizinhos: mínima atual **Enxerto de Horto** 35/39 (Incomum, peso 34); seguinte **Mariposa de Soro** 36/39 (peso 30); depois Vigia Hemaris 38/40 (peso 33).

| Campo | Valor | Fonte |
|---|---|---|
| Categoria | Comum | Proposta seção 0 |
| unlock_level | 31 | Proposta seção 0 |
| max_level | **35** | pergunta ao autor (P2); sobrepõe 35 |
| Peso na Caçada | **34** (Enxerto 34 para 22, Mariposa de Soro 30 para 20, Vigia Hemaris 33 para 21; Coletor Hemático 3 fica) | pergunta ao autor (P3) |
| HP/ATQ/DEF/AGI no Nv.31 | 164 / 54 / 19 / 20 | Escala §3.4 |
| HP/ATQ/DEF/AGI no Nv.35 | 198 / 65 / 23 / 24 | Escala §3.4 |
| Barreira / duração | 0 / 0 | pergunta ao autor (P6) |
| Chance | seção 2 | Escala §2.4, §2.10 |

### 3.8 Pombo de Selo (Bastilha de Carga, Altos Cinéreos)

Vizinhos: mínima atual **Quebra-Cabos** 43/49 (peso 24); seguinte **Morcego de Chaminé** 44/48 (peso 14); depois Carcaça Mineral 45/49 (peso 22). **Correção à proposta:** a seção 4.9 da proposta chama o Morcego de "mínima de unlock 43". No código, o Morcego é 44 e a mínima é o Quebra-Cabos (43). O vazio até o Nv.42 continua certo.

| Campo | Valor | Fonte |
|---|---|---|
| Categoria | Comum | Proposta seção 0 |
| unlock_level | 41 | Proposta seção 0 |
| max_level | **44** | pergunta ao autor (P2); sobrepõe 43 |
| Peso na Caçada | **24** (Morcego 14 para 11, Carcaça 22 para 16, Quebra-Cabos 24 para 18, Vigia de Carga 34 para 25; Devorador 2 e Supervisor 4 ficam) | pergunta ao autor (P3) |
| HP/ATQ/DEF/AGI no Nv.41 | 263 / 86 / 30 / 32 | Escala §3.4 |
| HP/ATQ/DEF/AGI no Nv.44 | 302 / 100 / 34 / 36 | Escala §3.4 |
| Barreira / duração | 0 / 0 | pergunta ao autor (P6) |
| Chance | seção 2 | Escala §2.4, §2.10 |

### 3.9 Lebre de Dobra (Fraturas do Limiar, Confins do Véu)

Vizinhos: mínima atual **Andarilho Repetido** 52/56 (Incomum, peso 14); seguinte **Aranha de Limiar** 53/56 (peso 12); depois Cervo de Passo Duplo 54/57 (peso 14).

| Campo | Valor | Fonte |
|---|---|---|
| Categoria | Comum | Proposta seção 0 |
| unlock_level | 51 | Proposta seção 0 |
| max_level | **54** | pergunta ao autor (P2); sobrepõe 52 |
| Peso na Caçada | **14** (Andarilho 14 para 12, Aranha de Limiar 12 para 10, Cervo de Passo Duplo 14 para 12, Sanguessuga Pálida 17 para 14, Casca de Reflexo 15 para 12, Mariposa sem Horizonte 10 para 8; Viúva de Intervalo 10 e Custódio Desfasado 8 ficam) | pergunta ao autor (P3) |
| HP/ATQ/DEF/AGI no Nv.51 | 420 / 138 / 48 / 50 | Escala §3.4 |
| HP/ATQ/DEF/AGI no Nv.54 | 483 / 159 / 55 / 58 | Escala §3.4 |
| Barreira / duração | 0 / 0 | pergunta ao autor (P6) |
| Chance | seção 2 | Escala §2.4, §2.10 |

### 3.10 Caranguejo de Referência (Nó Central, Confins do Véu)

Vizinhos: mínima atual **Sanguessuga Pálida** 55/58 (peso 10) e **Casca de Reflexo** 55/59 (Incomum, peso 19); seguinte **Mariposa sem Horizonte** 56/59 (peso 17); depois Vigia Desfasado 58/60 (peso 39).

| Campo | Valor | Fonte |
|---|---|---|
| Categoria | Comum | Proposta seção 0 |
| unlock_level | 51 | Proposta seção 0 |
| max_level | **55** | pergunta ao autor (P2); sobrepõe 55 |
| Peso na Caçada | **10** (Sanguessuga 10 para 9, Casca de Reflexo 19 para 17, Mariposa 17 para 15, Vigia Desfasado 39 para 34; Custódio Desfasado 15 fica) | pergunta ao autor (P3) |
| HP/ATQ/DEF/AGI no Nv.51 | 420 / 138 / 48 / 50 | Escala §3.4 |
| HP/ATQ/DEF/AGI no Nv.55 | 506 / 167 / 57 / 61 | Escala §3.4 |
| Barreira / duração | 0 / 0 | pergunta ao autor (P6) |
| Chance | seção 2 | Escala §2.4, §2.10 |

## 4. Perguntas abertas (9)

**P1. Arquétipo de cada criatura.** A Escala não diz qual arquétipo cada criatura usa; os números acima são `balanced`. Multiplicadores atuais (HP/ATQ/DEF/AGI, `road.py:335-342`): brute 1,15/1,12/0,95/0,85; predator 0,90/1,10/0,90/1,20; armored 1,10/0,88/1,20/0,85; caster 0,85/1,15/0,88/1,00; controller 0,95/0,90/1,00/1,10. Opções: (A) `balanced` nas 10 (valor direto da Escala, sem conta nova); (B) arquétipo temático (por exemplo, Lebres e Pombo como `predator`; Caramujo e Caranguejo como `armored`), e o programmer recalcula com `ceil` uma vez. **Recomendo A** para a primeira versão, e B só depois da medição.

**P2. max_level.** A Escala não define `max_level` (só usa o valor na §2.3). Regra recomendada: `max(unlock + 3, unlock da mínima atual)`. O "+3" é o intervalo mais comum das Comum vizinhas (unlock a max, 3 níveis; algumas têm 4), observado no código, não escrito na Escala. O piso garante a sobreposição pedida. Opções: (A) essa regra (valores nas tabelas); (B) o menor valor possível (igual ao unlock da mínima atual), criatura mais fraca e janela mais curta; (C) +4 como o Cervo do Nó. **Recomendo A.**

**P3. Peso no pool de Caçada.** A Escala não define pesos. Regra recomendada, aritmética e sem número novo: o peso da criatura nova = peso da mínima atual do Local (em empate, o menor); as criaturas Elite do Local ficam com o peso que têm; o restante é reduzido em proporção, com arredondamento pelo maior resto, para somar 100. Opções: (A) essa regra (valores nas tabelas); (B) peso menor, igual ao menor peso não-Elite do Local, para a criatura de entrada aparecer pouco nos níveis altos; (C) autor define peso a peso. **Recomendo A** (mantém o formato dos Locais). Lembrete: a criatura fica no pool para sempre, então o peso vale também nos níveis altos.

**P4. Peso e `min_level` no Desbravar.** Cada Local tem pesos de resultado de combate que também somam 100 (ex.: Baixios 22/20/23/18/17), diferentes dos da Caçada. Além disso, os resultados de combate dos Locais têm `min_level` próprio (Baixios 15 e 16, Claustro 15 a 18, Campos e Observatório 23 a 27, Hortos 35, Galerias 37). Sem um resultado novo com `min_level` igual ao `unlock_level` da criatura, o Nv.11 a 14 continua sem combate no Desbravar. Opções: (A) mesma regra do P3 nos pesos do Desbravar e `min_level` = `unlock_level`; (B) o autor define. **Recomendo A.** Não calculei esses pesos porque dependem do P3.

**P5. Coeficientes de dano e recarga do kit.** A Escala não define o kit (coeficiente por golpe, recarga). Cada Comum existente teve o coeficiente calibrado na simulação do commit 62b7d15 (fator de 0,41 a 1,36). Opções: (A) copiar o kit já calibrado de um vizinho Comum do mesmo arquétipo e medir depois; (B) o autor define; (C) kit mínimo de 1 golpe de coeficiente 1,00 (o "Golpe" de `creature_kits.py`, que repete ação existente). **Recomendo A**, seguida de medição (fora deste escopo, não recalculei).

**P6. Barreira e duração.** A Escala só diz que a barreira usa `ceil` (§1.5); não define barreira de criatura. No código, Comum com barreira existe (Vigia Rachado 0,70 por 2 turnos; Escaravelho de Canal 0,70 por 2; Lagarto de Escória 0,80 por 2; Escaravelho de Basalto 0,90 por 2), a maioria é `armored`. Opções: (A) nenhuma das 10 com barreira (coeficiente 0, duração 0, que não concede barreira); (B) Caramujo de Horto e Caranguejo de Referência com barreira de 2 turnos, copiando um valor existente. **Recomendo A**: B muda a morte média e exigiria nova medição.

**P7. Variantes (`VARIANT_POOL`, `road.py:1772`).** Cada criatura precisa de uma entrada (o código acessa `VARIANT_POOL[creature_id]`; sem entrada, dá erro). As variantes e seus multiplicadores já existem; a escolha por criatura não está na Escala. Opções: (A) tupla vazia, sem variante nas 10; (B) copiar a do vizinho Comum do mesmo arquétipo. **Recomendo B** depois do P1; A se o P1 for `balanced`, para não mexer na calibração.

**P8. Meta "usando recursos".** O relatório de kits usa 9% (3 Poções) como meta de recursos; a Escala §2.10 diz que a referência real, com limite de 1 Poção contra Comum, é 25%. A média atual de Comum é 5% de morte com recursos. Opções: (A) manter 9% como está; (B) revisar a meta para 25%. **Recomendo A** para este trabalho; a decisão é do autor e do systems-designer, em outra tarefa.

**P9. Faixas de nível dos Locais (`LOCATION_LEVEL_BANDS`, `road.py:2241`).** Ruínas do Vigia está em 8 a 10, Baixios em 15 a 18, Claustro em 18 a 20, Hortos em 35 a 39, e assim por diante. As criaturas novas ficam abaixo dessas faixas. A proposta não diz se a faixa mostrada deve mudar. Opções: (A) não mudar (a faixa é a de conteúdo principal); (B) baixar o início da faixa até o `unlock_level`. **Recomendo A.**

## 5. Resumo para o autor

- **Têm fonte na Escala:** HP, ATQ, DEF, AGI (em `balanced`, §3.4), regra de nível na Terras do Ocaso (§2.3), crítico base (§2.4), drop de Poção (§2.10), `ceil` (§1).
- **Sem fonte na Escala (pergunta ao autor, com opção recomendada):** arquétipo (P1), `max_level` (P2), peso de Caçada (P3), peso e `min_level` de Desbravar (P4), coeficientes do kit (P5), barreira e duração (P6), variantes (P7), meta de recursos (P8), faixas de nível (P9).
- **Antes de aplicar:** o programmer ajusta os testes que exigem pesos somando 100 e inclui as 10 criaturas na medição de morte (Comum: 34% no kit).
