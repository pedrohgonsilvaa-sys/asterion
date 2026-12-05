# Asterion — Auditoria da escala Nv.1 → Nv.60 (v0.1.0, PARA APROVAÇÃO)

- Data: 2026-12-04
- Autor da análise: systems-designer
- Pendência: `docs/PENDENCIAS.md`, item 2 ("Balanceamento geral e números")
- Estado: **rascunho para decisão do autor**. Nada aqui é canônico. Todo número marcado **PROPOSTA** aguarda aprovação.
- Escopo: atributos, HP, dano, DEF, crítico, XP, Coroas e custos. Pendências 3 (equipamentos) e 4 (criaturas) dependem da decisão daqui.

---

## 0. Como ler este documento (glossário curto)

| Termo | O que significa |
|---|---|
| **Fonte Mestra** | O GDD Estrutural **v1.7.1** (`ASTERION_GDD_Estrutural_v1.7.1_Fonte_Mestra.md`). É o documento que manda nas regras globais (conferido em `docs/SOURCE_AUTHORITY.md`). |
| **Baseline Numérica v1.0** | A seção 49 do GDD v1.7.1. É a tabela "oficial" de números. Está **fechada**: mudar qualquer número dela exige decisão do autor e uma nova versão. |
| **G(n)** | A "curva de crescimento" do jogo: `G(n) = 4^((n−60)/59)`. Vale 0,25 no Nv.1 e 1,00 no Nv.60. Quase tudo (classe, criatura, equipamento) é "valor do Nv.60 × G(n)". |
| **K(n)** | O "personagem médio" usado para montar criaturas: média das 6 Classes no Nv.60, multiplicada por G(n). |
| **C(n)** | A "unidade de Coroas" do nível: `C(n) = round_10(100 + 15n)`. Nv.1 = 120, Nv.60 = 1.000. Recompensas e custos são frações de C(n). |
| **round_10** | Arredonda para o múltiplo de 10 mais próximo (empate vai para o par). Ex.: 6 vira 10; 14 vira 10; 15 vira 20. |
| **Golpes para matar** | Quantos Ataques Básicos (100% ATQ) o personagem precisa para derrubar a criatura. Mede o "ritmo" da luta. |
| **Golpes para morrer** | Quantos golpes básicos da criatura o personagem aguenta. |
| **Saves** | Os dados já gravados no banco dos jogadores (HP, itens, XP, Coroas). |
| **Migration** | Script que altera dados ou tabelas do banco (pasta `alembic/`). Mudar escala exige uma. |

---

## 1. Fontes consultadas

| Fonte | Versão vigente | Onde |
|---|---|---|
| Fonte Mestra | GDD v1.7.1, §9 (combate) e §49 (Baseline) | `ASTERION_GDD_Estrutural_v1.7.1_Fonte_Mestra.md` linhas 543–600 e 3565–4214 |
| Override Terras do Ocaso | TDO v1.0.18/v1.0.19, item 7 (nível do inimigo = nível máximo do Local) | `docs/SOURCE_AUTHORITY.md` linha 194 |
| Kit inicial e Armaduras | Sincronização 2026-12-01 (kit de 4 peças, sem gate de nível, custos 1.000/4.000/10.000 mantidos) | `docs/SOURCE_AUTHORITY.md` linha 7 |
| Legado | Decisão do autor (custos 0/10.000/20.000/40.000/80.000) | `docs/SOURCE_AUTHORITY.md` linhas 53–67 |
| Vigor | Decisão do autor 2026-11-30 | `src/asterion/domain/vigor.py` |
| Material anterior | `docs/balance/FLAGELOS_BALANCEAMENTO_V1.md`, `docs/balance/cronica_c6_antes.md` | só leitura de contexto |

Não existia auditoria de escala geral em `docs/balance/` nem em `docs/audits/`.

---

## 2. Como as curvas estão no código hoje (com arquivo:linha)

### 2.1 Combate e atributos

| Regra | Código | Fonte (GDD v1.7.1) | Bate? |
|---|---|---|---|
| Atributos de Classe no Nv.60 (ex.: Sentinela 2808/368/324/276) | `src/asterion/domain/combat_math.py:20-27` | §49.1 | Sim |
| Curva `G(n)=4^((n−60)/59)` | `combat_math.py:77-82` | §49.1 | Sim |
| `ClassStat(n) = round_half_up(Nv60 × G(n))` | `combat_math.py:85-93` | §49.1 | Sim |
| Raça: Remanescente +1,5% em tudo; Alvorano +5% AGI | `combat_math.py:96-120` | §49.2 | Sim |
| Um único `round_half_up` no fim da composição | `combat_math.py:123-139` | §49.0 | Sim |
| K60 do inimigo `7735/3, 1216/3, 294,5, 304` | `combat_math.py:259-273` | §49.6 | Sim |
| Inimigo = `round_half_up(K × categoria × arquétipo × variante)` | `combat_math.py:276-289` | §49.6 | Sim |
| Categorias (Comum 70/82/90/95 … Chefe 220/110/110/100) | `src/asterion/domain/road.py:322-327` | §49.6 | Sim |
| Arquétipos (Bruto, Predador, Blindado…) | `road.py:328-335` | §49.6 | Sim |
| Redução por DEF `DEF/(DEF + 100 + 5×nível do atacante)` | `combat_math.py:315-318` | §9.2 | Sim |
| Crítico ×1,5 | `combat_math.py:338` | §9.3 (150%) | Sim |
| Dano final `floor`, mínimo 1 | `combat_math.py:321-344` | §9.2 | Sim |
| DoT usa 50% da DEF | `combat_math.py:347-363` | §49.1 | Sim |
| Núcleo de equipamento Nv.60 (Principal ATQ25, Torso HP95/DEF12…) | `road.py:1859` (`CORE60`) | §49.8 | Sim |

### 2.2 XP

| Regra | Código | Fonte | Bate? |
|---|---|---|---|
| `XP(n) = round_100(4000 + 750n + 43n²)` | `src/asterion/application/progression.py:14-17` | §49.7 | Sim no resultado (ver divergência D2) |
| XP de inimigo `XP(n)/(20×H(n)) × categoria × fatores`, `round_10` | `road.py:3668-3705` | §49.7 | Sim |
| Mesma curva usada em Masmorras | `src/asterion/domain/dungeons.py:145-146` | §49.7 | Sim |
| Legado ×1,75 … ×2,75 | `src/asterion/domain/legacy.py:5-12` | §49.7 + decisão do autor | Sim |

### 2.3 Coroas e custos

| Regra | Código | Fonte | Bate? |
|---|---|---|---|
| `C(n) = round_10(100+15n)` | `src/asterion/domain/economy.py:13-15` | §49.10 | Sim |
| Coroas de Caçada (Comum 0,05×C … Chefe 0,60×C) | `road.py:3730-3738` | §49.10 | **Não** (divergência D1) |
| Troca de Caminho `1,5×C` | `economy.py:18-19`, `application/path_selection.py:82` | §49.10 | Sim |
| Respec de Talentos `2×C` | `application/talents.py:90` | §49.5 | Sim |
| Reroll `0,50…2,00×C(item_level)` | `domain/equipment_modifications.py:362` | §49.10 | Sim |
| Aprimoramento base I30…VI340 | `domain/equipment_modifications.py:42-50` | §49.10 | Sim |
| PXP de Ofício `round_10(100+20n+5n²)` | `domain/professions.py:1500` | §49.11 | Sim |
| Trocar/inverter Ofício `1,00/0,50×C` | `domain/professions.py:1544-1546` | §49.11 | Sim |
| Taxa de craft `C×SW×fator` | `domain/professions.py:1583-1591` | §49.11 | Sim |
| Proficiência de Arma: 2ª Nv.10 1.000; 3ª Nv.20 2.500; 4ª Nv.30 5.000; 5ª Nv.40 10.000; 6ª+ Nv.50 20.000 | `domain/weapon_proficiency.py:289-290` | Espec. Proficiências v1.0.0 (1.000 a 20.000) | Sim |
| Armadura Leve/Média/Pesada 1.000/4.000/10.000, sem gate | `domain/armor_proficiency.py:39-41` | Sinc. 2026-12-01 | Sim |
| Legado II–V 10.000/20.000/40.000/80.000 | `domain/legacy.py:18-24` | Decisão do autor | Sim |
| Respec de Marcas de Legado 5.000 | `domain/legacy_marks.py:30` | §49.7 | Sim |
| Renomear personagem 2.500 | `application/account.py:40` | §49.10 | Sim |
| Fundar Guilda 5.000; renomear Guilda 15.000 | `domain/guilds.py:32`, `guilds.py:148` | §49.10 (renome); fundação: ver nota | Renome sim |
| Vigor máximo `round(HP base/27 + AGI base/9)` | `domain/vigor.py:21-36` | Decisão do autor 2026-11-30 | Sim |

Nota: `SOURCE_AUTHORITY.md` (sinc. 2026-11-26) registra o **custo de fundação de Guilda como pendente**. O código usa 5.000 (`guilds.py:32`). Não achei fonte que feche esse número; vale confirmar com o autor (fora do escopo desta pendência).

### 2.4 Divergências código × fonte

| # | O quê | Código | Fonte | Efeito |
|---|---|---|---|---|
| **D1** | Coroas de Caçada usam `100+15n` **sem** o `round_10` de C(n). O GDD manda calcular C(n) primeiro e só depois multiplicar. | `road.py:3730-3738` | §49.10 e §49.0 | **22 casos** (nível × categoria) dão 10 Coroas a mais ou a menos. Ex.: Comum Nv.13 paga 10 (GDD: 20); Comum Nv.27 paga 30 (GDD: 20); Chefe Nv.3 paga 90 (GDD: 80); Elite Nv.59 paga 250 (GDD: 240). Lista completa no Anexo A. |
| **D2** | `level_xp` arredonda com `ROUND_HALF_UP`; o GDD diz `round_100` com empate para o par; `enemy_xp` usa empate para o par. | `progression.py:17` × `road.py:3679-3681` | §49.0 | **Sem efeito hoje**: conferi os níveis 1–59 e nenhum cai exatamente em empate. É só inconsistência latente. Vira problema se a curva de XP mudar. |
| D3 (não é erro) | Nas Terras do Ocaso o inimigo tem sempre o nível máximo do Local, não o do jogador. | `road.py:3533-3545` | Override TDO item 7 | Canônico. Mas, para quem tem Nv.1, Charneca/Ruínas trazem criaturas Nv.7–10 (ver 3.4). |

---

## 3. Valores de referência hoje

Premissas: Ataque Básico 100% ATQ; arma inicial Comum +0 somada ao ATQ; sem Caminho, Talentos, raça ou armadura (a armadura do kit soma pouco: no Nv.1 o conjunto inteiro dá HP +76, ATQ +14, DEF +8, AGI +4). "Golpes" usa o dano médio com 5% de crítico. Criatura "Comum Equilibrada" do mesmo nível, salvo nas Terras do Ocaso (criatura real, no nível do Local).

### 3.1 Personagem (Classe pura, sem equipamento) — HP / ATQ / DEF / AGI

| Classe | Nv.1 | Nv.5 | Nv.10 | Nv.20 | Nv.30 | Nv.40 | Nv.50 | Nv.60 |
|---|---|---|---|---|---|---|---|---|
| Sentinela | 702/92/81/69 | 771/101/89/76 | 867/114/100/85 | 1097/144/127/108 | 1388/182/160/136 | 1755/230/203/173 | 2220/291/256/218 | 2808/368/324/276 |
| Errante | 618/106/71/83 | 678/116/77/91 | 763/131/87/102 | 965/166/110/129 | 1221/210/139/163 | 1544/265/176/206 | 1953/335/223/261 | 2470/424/282/330 |
| Vigia | 631/105/72/80 | 693/115/79/88 | 779/130/89/99 | 985/164/113/125 | 1246/208/142/159 | 1576/263/180/201 | 1994/332/228/254 | 2522/420/288/321 |
| Tecelão | 605/109/68/75 | 664/120/75/82 | 747/135/84/93 | 945/170/107/117 | 1195/215/135/148 | 1511/273/171/188 | 1912/345/216/237 | 2418/436/273/300 |
| Oráculo | 644/100/73/77 | 707/110/80/85 | 795/124/90/95 | 1006/156/114/121 | 1272/198/144/153 | 1609/250/182/193 | 2035/316/230/244 | 2574/400/291/309 |
| Luminar | 670/96/77/72 | 735/105/85/79 | 827/119/95/89 | 1046/150/121/113 | 1323/190/153/142 | 1674/240/193/180 | 2117/304/244/228 | 2678/384/309/288 |

Arma inicial (Principal Comum +0): ATQ 6 no Nv.1, 8 no Nv.10, 12 no Nv.30, 25 no Nv.60.

### 3.2 Criaturas típicas (HP / ATQ / DEF / AGI)

| Nv. | Comum Equilibrada | Elite Equilibrada | Chefe Equilibrado | Região correspondente |
|---|---|---|---|---|
| 1 | 451/83/66/72 | 967/106/77/78 | 1418/111/81/76 | Terras do Ocaso (1–10) |
| 5 | 496/91/73/79 | 1062/117/85/85 | 1558/122/89/83 | Terras do Ocaso |
| 10 | 557/103/82/89 | 1195/131/96/96 | 1752/138/100/94 | Terras do Ocaso |
| 20 | 705/130/104/113 | 1511/166/121/121 | 2216/174/127/119 | Vales dos Enforcados (11–20) |
| 30 | 892/164/131/143 | 1911/210/153/153 | 2803/220/160/150 | Planícies de Nareth (21–30) |
| 40 | 1128/208/166/181 | 2417/266/193/194 | 3545/279/202/190 | Várzeas Carmesins (31–40) |
| 50 | 1427/263/210/228 | 3058/336/244/245 | 4485/353/256/240 | Altos Cinéreos (41–50) |
| 60 | 1805/332/265/289 | 3868/426/309/310 | 5672/446/324/304 | Confins do Véu (51–60) |

Fonte das faixas: `unlock_level`/`max_level` das 140 criaturas do código (Anexo B resume).

### 3.3 Luta típica (Errante; Sentinela e Tecelão entre parênteses)

| Nv. | Criatura | Dano do personagem por golpe | Golpes para matar | Dano sofrido por golpe | Golpes para morrer |
|---|---|---:|---:|---:|---:|
| 1 | Cão Cinéreo (Nv.3) | 70 (S 61 / T 71) | 6 (S 7 / T 6) | 59 | 11 (S 13) |
| 5 | Peregrino Calcinado (Nv.5) | 77 | 7 | 56 | 13 (S 15) |
| 10 | Vigia Rachado (Nv.10, Blindado) | 84 | 8 (S 9) | 56 | 14 (S 17) |
| 20 | Comum Nv.20 | 115 | 6 | 83 | 12 (S 14) |
| 30 | Comum Nv.30 | 145 | 7 | 105 | 12 (S 14) |
| 40 | Comum Nv.40 | 180 | 7 | 131 | 12 (S 15) |
| 50 | Comum Nv.50 | 221 | 7 | 160 | 13 (S 15) |
| 60 | Comum Nv.60 | 270 | 7 | 194 | 13 (S 16) |
| qualquer | Elite do mesmo nível | — | 14–15 | — | ~10 |
| qualquer | Chefe do mesmo nível | — | 21–23 | — | 9–10 |

A redução por DEF fica entre 34% e 40% em todos os níveis.

### 3.4 Pico das Terras do Ocaso para quem tem Nv.1 (override TDO item 7)

| Criatura (nível fixo do Local) | Errante Nv.1: golpes para matar / para morrer | Sentinela Nv.1 |
|---|---|---|
| Cão Cinéreo (3) | 7 / 11 | 7 / 13 |
| Peregrino Calcinado (5) | 8 / 11 | 9 / 13 |
| Cervo Escoriado (7) | 10 / 9 | 11 / 11 |
| Carniçal de Fuligem (8) | 10 / 9 | 11 / 11 |
| Vigia Rachado (10) | 11 / 11 | 13 / 13 |
| Alfa Cinéreo (Elite 4) | 15 / 8 | 17 / 10 |
| O Sem-Nome (Chefe 7) | 28 / 8 | 33 / 9 |

### 3.5 XP

| Nv. | XP para subir | XP por Comum | por Elite | por Chefe | Comuns para subir |
|---|---:|---:|---:|---:|---:|
| 1 | 4.800 | 240 | 660 | 1.440 | 20 |
| 5 | 8.800 | 320 | 880 | 1.920 | 28 |
| 10 | 15.800 | 430 | 1.180 | 2.570 | 37 |
| 20 | 36.200 | 650 | 1.790 | 3.900 | 56 |
| 30 | 65.200 | 870 | 2.400 | 5.250 | 75 |
| 40 | 102.800 | 1.100 | 3.030 | 6.600 | 94 |
| 50 | 149.000 | 1.330 | 3.650 | 7.970 | 113 |
| 60 | (teto) | — | — | — | — |

Total Nv.1→60: 4.582.500 XP (bate com o GDD). A Caçada é só 18–22% da XP planejada; o resto vem de Missões, Masmorras etc.

### 3.6 Coroas ganhas × custos

| Nv. | C(n) | Comum | Incomum | Elite | Chefe | Por hora (20 Comuns, teto sem Vigor) | Respec Talentos (2C) | Troca de Caminho (1,5C) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 120 | 10 | 10 | 30 | 70 | 200 | 240 | 180 |
| 5 | 180 | 10 | 10 | 40 | 100 | 200 | 360 | 270 |
| 10 | 250 | 10 | 20 | 60 | 150 | 200 | 500 | 380 |
| 20 | 400 | 20 | 30 | 100 | 240 | 400 | 800 | 600 |
| 30 | 550 | 30 | 40 | 140 | 330 | 600 | 1.100 | 820 |
| 40 | 700 | 40 | 60 | 180 | 420 | 800 | 1.400 | 1.050 |
| 50 | 850 | 40 | 70 | 210 | 510 | 800 | 1.700 | 1.280 |
| 60 | 1.000 | 50 | 80 | 250 | 600 | 1.000 | 2.000 | 1.500 |

"Por hora" é teto: o Vigor regenera 1 a cada 10 min (6 por hora) e o máximo é ~34 no Nv.1 (Sentinela). Depois que o Vigor acaba, Coroas caem para ×0,5.

Custos fixos (não acompanham o nível) medidos em Comuns derrotados:

| Custo | Valor | Comuns no Nv.1 | Comuns no Nv.60 |
|---|---:|---:|---:|
| Armadura Leve | 1.000 | 100 | 20 |
| Armadura Média | 4.000 | 400 | 80 |
| Armadura Pesada | 10.000 | 1.000 | 200 |
| 2ª Proficiência de Arma (Nv.10+) | 1.000 | 100 (no Nv.10) | 20 |
| 6ª+ Proficiência (Nv.50+) | 20.000 | 500 (no Nv.50) | 400 |
| Renomear personagem | 2.500 | 250 | 50 |
| Fundar Guilda | 5.000 | 500 | 100 |
| Legado II / V | 10.000 / 80.000 | — | 200 / 1.600 |
| Respec de Marcas | 5.000 | — | 100 |

### 3.7 Onde o Nv.1 parece "alto" e por quê

1. **Números absolutos grandes logo de cara.** O Nv.1 já nasce com **25% do Nv.60** (`G(1)=0,25`). Por isso o personagem começa com 600–700 HP e ~100 ATQ, e a criatura com ~450 HP. Não há "começo pequeno".
2. **Crescimento fraco por nível.** Cada nível dá só **+2,4%**: no Nv.1→2 isso é +15 HP e +2 ATQ. Do Nv.1 ao Nv.60 tudo cresce só 4×. O jogador sente pouco a subida.
3. **A razão (o ritmo) está saudável e é constante.** Comum morre em ~7 golpes e mata em ~12 em todos os níveis; Elite ~14/10; Chefe ~22/9. O "alto" **não** é de dificuldade nem de inflação de combate: é de **tamanho dos números**.
4. **Equipamento pesa pouco no começo.** A arma inicial soma 6 ATQ sobre ~100 (6%). Talento de +1% ATQ vale **1 ponto** no Nv.1. Bônus pequenos quase somem no arredondamento.
5. **XP em milhares desde o Nv.1** (4.800 para subir, 240 por criatura). É escala de exibição, não de ritmo: são 20 criaturas para subir.
6. **Coroas: não são altas, são "grossas".** O `round_10` faz a Comum pagar 10 Coroas do Nv.1 ao Nv.14 (o valor exato seria 6 a 15,5). No Nv.1 isso é +67% acima da fórmula. Já os **custos fixos** (Armaduras, Proficiências, Guilda) pesam 5× mais no Nv.1 do que no Nv.60, porque não seguem C(n). Agora que as Armaduras não têm gate de nível (2026-12-01), um Nv.1 pode tentar juntar 10.000 Coroas: são ~1.000 Comuns.
7. **Terras do Ocaso**: com o inimigo no nível máximo do Local, quem tem Nv.1 enfrenta Nv.7–10 na Charneca/Ruínas e morre em 9 golpes. É uma escolha canônica (override item 7), mas soma à sensação de "alto".

---

## 4. Acoplamentos que qualquer mudança precisa respeitar

| Acoplamento | Por que importa |
|---|---|
| Constante da DEF `100 + 5×nível` é **absoluta** | Se os atributos encolherem e a constante não, a DEF quase para de reduzir dano (ver Opção B "sem ajuste"). |
| Vigor máximo vem do HP/AGI da Classe (`vigor.py:21-36`) | Encolher atributos encolhe o Vigor (ex.: Nv.1 Sentinela iria de 34 para 7–17). Precisa de divisor novo ou de desacoplar. |
| `floor` e mínimo 1 no dano; DoT `floor` | Números pequenos aumentam o erro de arredondamento: Veneno de 12% sobre ATQ 11 vira 1. |
| `round_10` em XP de inimigo e Coroas | Valores pequenos (ex.: 24 XP) viram 20 ou 30: erro de até 40%. |
| Itens guardam núcleo e secundários já calculados no banco (`equipment_stats.py:240-300`, payload `core`/`secondaries`) | Mudar a escala exige migration que recalcule cada item já existente. |
| HP e HP máximo gravados no personagem (`infrastructure/db/models.py:145-146`) | Migration ou reconciliação no próximo login. |
| Ruleset de combate `gdd-1.4.9-baseline-1.0` (`combat_math.py:66-75`) | Combates em andamento precisam de um ruleset novo para não misturar escalas. |
| Testes com vetores fixos do GDD (tabela §49.1) | Todos mudam; a Baseline v1.0 está fechada, então seria uma **Baseline v2.0**. |
| Flagelos (`docs/balance/FLAGELOS_BALANCEAMENTO_V1.md`), Crônica, Arena | Medidos sobre o motor atual; precisam ser remedidos. |
| Números absolutos escritos em conteúdo (ex.: 320 XP do Prólogo, 3+18 Coroas do Prólogo, meta de Exploração 7.049 XP da TDO) | Não escalam sozinhos; precisam de revisão manual. |

---

## 5. Opções de escala nova

Todas as tabelas abaixo são **PROPOSTA**. Foram calculadas com as mesmas fórmulas do código, mudando só o que cada opção diz.

### Opção A — Dividir tudo por um fator (mesma curva, números menores)

Ideia: dividir atributos de Classe, K60 das criaturas, núcleo de equipamento **e** a constante da DEF por um fator F. O ritmo da luta fica igual.

| Nv. | F = 5 (PROPOSTA): Errante HP/ATQ · Comum HP | F = 10 (PROPOSTA): Errante HP/ATQ · Comum HP |
|---|---|---|
| 1 | 124/21 · 90 | 62/11 · 45 |
| 10 | 153/26 · 111 | 76/13 · 56 |
| 30 | 244/42 · 178 | 122/21 · 89 |
| 60 | 494/85 · 361 | 247/42 · 180 |

Golpes para matar/morrer: iguais aos de hoje (7 / 12–13).

Complementos (PROPOSTA): XP ÷10 (Nv.1→2: 480; Comum: 24) trocando `round_10` por arredondamento inteiro no XP; Coroas sem mudança.

- Prós: simples de explicar; ritmo de combate preservado; Nv.1 fica "pequeno".
- Contras: **o arredondamento come os bônus pequenos**. Com F=5, Talento de +1% ATQ vale 0 até o Nv.40; arma inicial vale ATQ 1; Remanescente +1,5% some. Com F=10 é pior (Veneno = 1 por tique). O crescimento por nível continua +2,4% (a subida continua "fraca"). Vigor cai para ~7 no Nv.1 se não mudar o divisor.
- Saves: migration em todos os itens, HP/HP máximo, Vigor máximo; ruleset novo; XP em progresso ÷10.
- Pendências 3 e 4: núcleos de equipamento e criaturas todos ÷F; secundários precisam de passo novo, senão viram 0.

### Opção B — Curva mais lenta no começo, Nv.60 igual (recomendada)

Ideia: manter os valores do Nv.60 e trocar o 4 de `G(n)=4^((n−60)/59)` por um número maior r. Assim o Nv.1 começa menor e cada nível cresce mais. A constante da DEF passa a acompanhar a curva nova (`(100+5×nível) × Gnovo(n)/Gatual(n)`), para a DEF continuar reduzindo 34–40%. Esta fórmula de DEF é nova e também é **PROPOSTA**.

| Nv. | r = 8 (PROPOSTA): Errante HP/ATQ · Sentinela HP/ATQ · Comum HP/ATQ | r = 10 (PROPOSTA): Errante · Sentinela · Comum |
|---|---|---|
| 1 | 309/53 · 351/46 · 226/42 | 247/42 · 281/37 · 180/33 |
| 5 | 355/61 · 404/53 · 260/48 | 289/50 · 328/43 · 211/39 |
| 10 | 424/73 · 482/63 · 310/57 | 351/60 · 399/52 · 256/47 |
| 20 | 603/104 · 686/90 · 441/81 | 518/89 · 589/77 · 379/70 |
| 30 | 858/147 · 975/128 · 627/115 | 766/131 · 871/114 · 560/103 |
| 40 | 1221/210 · 1388/182 · 892/164 | 1132/194 · 1287/169 · 827/152 |
| 50 | 1736/298 · 1974/259 · 1269/234 | 1672/287 · 1901/249 · 1222/225 |
| 60 | 2470/424 · 2808/368 · 1805/332 | 2470/424 · 2808/368 · 1805/332 |
| Crescimento por nível | ~+3,6% | ~+4,0% |
| Nv.1 em % do Nv.60 | 12,5% | 10% |

Golpes para matar/morrer com a DEF ajustada: 7 / 12–13 em todos os níveis (igual a hoje).
Sem ajustar a DEF (r=10): a DEF reduz só ~20% até o Nv.20, a luta fica mais curta e mais letal (6 golpes para matar, 10 para morrer). É uma variante possível, mas muda a sensação do combate.

- Prós: Nv.1 fica 2× a 2,5× menor; **subir de nível passa a ser sentido** (+3,6% a +4% por nível); **Nv.60 não muda** (endgame, Confins, Ruptura e a tabela de Nv.60 do GDD continuam iguais); bônus pequenos sobrevivem melhor que na Opção A.
- Contras: diferença de nível pesa mais. Ex.: com r=10, inimigo 9 níveis acima tem +42% de atributos (hoje +24%). Isso **piora o pico das Terras do Ocaso** (item 3.4) por causa do override do nível máximo do Local; talvez peça rever o item 7 ou os `max_level` (pendência 4). Fórmula de DEF nova. Vigor máximo cai (Sentinela Nv.1: 34 → 17 com r=8, 14 com r=10), então precisa de divisor novo ou desacoplar (PROPOSTA a decidir). Arena (Nv.30+, sem normalização) e Sintonização do Véu (usa G) mudam de comportamento.
- Saves: itens abaixo do Nv.60 recalculados (núcleo e secundários); HP/HP máximo; ruleset novo. Itens Nv.60 ficam iguais.
- Pendências 3 e 4: mesma tabela de Nv.60; só a curva muda. As criaturas mantêm categoria/arquétipo; o trabalho passa a ser revisar `max_level` e ações.

### Opção C — Manter o combate; mexer só em XP, Coroas e custos

Ideia: não tocar atributos. Corrigir só o que é exibição e economia.

Itens (todos PROPOSTA):

1. XP ÷10 (ou ÷100) em toda a curva, com arredondamento inteiro no lugar de `round_10`. Nv.1→2 vira 480 (÷10).
2. Coroas de Caçada arredondadas para inteiro em vez de `round_10` (Comum Nv.1 = 6, não 10). Isso corta a renda baixa em até 40%; por isso vem junto com o item 3.
3. Custos fixos passam a seguir C(n) (ex.: Armaduras e Proficiências como múltiplos de C do nível atual), ou o autor redefine os valores.
4. Mostrar HP também como barra/percentual na tela, para o número grande pesar menos.

- Prós: risco baixo; nenhuma mudança de combate; nenhum item a recalcular; testes de combate continuam valendo.
- Contras: **não resolve** o "HP 600 no Nv.1" nem a subida fraca por nível. Os itens 2 e 3 mexem em decisões econômicas já fechadas (Armaduras 2026-12-01, Proficiências, Legado).
- Saves: XP em progresso ÷10; Coroas das carteiras ficam como estão (se só os ganhos mudarem).

### Comparação rápida

| | A (÷F) | B (curva nova) | C (só economia) |
|---|---|---|---|
| Nv.1 menor | Muito | Sim (2×–2,5×) | Não |
| Subida por nível mais sentida | Não | **Sim** | Não |
| Nv.60 preservado | Não | **Sim** | Sim |
| Bônus pequenos preservados | Não | Em parte | Sim |
| Mexe em fórmula da DEF | Só a constante ÷F | Sim (fórmula nova) | Não |
| Migration de itens | Todos | Abaixo do Nv.60 | Nenhuma |
| Risco nos testes | Alto | Alto | Baixo |

Recomendação do systems-designer: **Opção B com r=8**, somada aos itens 2 e 3 da Opção C (corrigir granularidade das Coroas e amarrar custos fixos a C(n)), e XP ÷10 só se o autor quiser números menores também no XP. Motivo: é a única que deixa o começo menor **e** faz cada nível valer mais, sem mexer no endgame.

---

## 6. Antes de implementar (independe da opção)

1. Corrigir D1 (Coroas de Caçada sem `round_10` em C(n)) — é bug contra o GDD atual.
2. Alinhar D2 (mesma regra de `round_100` nos dois módulos).
3. Fazer o inventário de números absolutos em conteúdo (Prólogo, Missões, Exploração TDO, Flagelos, Crônica).
4. Registrar a decisão como **Baseline Numérica v2.0** no GDD e em `SOURCE_AUTHORITY.md` antes de mudar código.

---

## 7. Perguntas de decisão para o autor

1. **Qual opção?** A (dividir por fator), B (curva nova com Nv.60 igual) ou C (só XP/Coroas/custos). Recomendo **B**.
2. **Se B: qual r?** r=8 (Nv.1 = 12,5% do Nv.60, +3,6% por nível) ou r=10 (Nv.1 = 10%, +4,0% por nível)? Recomendo **r=8**.
3. **DEF:** a constante da DEF acompanha a curva nova (luta com o mesmo ritmo de hoje) ou fica como está (luta mais curta e letal no começo)? Recomendo **acompanhar**.
4. **Vigor:** mantém o Vigor máximo de hoje (desacoplar da curva nova) ou deixa cair junto com HP/AGI? Recomendo **manter o de hoje**.
5. **XP:** dividir a curva por 10? (Nv.1→2 de 4.800 para 480.) Ritmo igual, só números menores.
6. **Coroas de Caçada:** trocar `round_10` por inteiro (Comum Nv.1 = 6, não 10)?
7. **Custos fixos** (Armaduras 1.000/4.000/10.000, Proficiências 1.000–20.000, Guilda 5.000, Renome 2.500): ficam, ou passam a seguir C(n)?
8. **Terras do Ocaso:** com a curva nova, a diferença de nível pesa mais. Revemos o override do nível máximo do Local (item 7) ou os `max_level` das criaturas na pendência 4?
9. **Saves:** recalcular itens e HP dos personagens existentes por migration, ou fazer reset do Beta?
10. Posso corrigir **D1** (Coroas de Caçada) já, mesmo antes de escolher a escala?

---

## Anexo A — D1: casos em que o código paga Coroas diferente do GDD

`(nível, categoria, código, GDD)`: (3, Chefe, 90, 80); (5, Chefe, 100, 110); (11, Elite, 70, 60); (13, Comum, 10, 20); (13, Elite, 70, 80); (15, Chefe, 200, 190); (17, Chefe, 210, 220); (23, Chefe, 270, 260); (25, Chefe, 280, 290); (27, Comum, 30, 20); (27, Elite, 130, 120); (29, Elite, 130, 140); (31, Incomum, 50, 40); (35, Chefe, 380, 370); (37, Chefe, 390, 400); (43, Elite, 190, 180); (43, Chefe, 450, 440); (45, Elite, 190, 200); (45, Chefe, 460, 470); (55, Chefe, 560, 550); (57, Chefe, 570, 580); (59, Elite, 250, 240).

## Anexo B — Faixas de nível das criaturas no código

| Região | Faixa `unlock_level`–`max_level` | Exemplos |
|---|---|---|
| Terras do Ocaso | 1–10 | Cão Cinéreo 1–3; Vigia Rachado 7–10; Chefes Nv.7 e Nv.10 |
| Vales dos Enforcados | 11–20 | Lobo Musgoso 11–14; Matriarca das Raízes 20 |
| Planícies de Nareth | 21–30 | Galgo Meridiano 21–24; Guardião da Referência 30 |
| Várzeas Carmesins | 31–40 | Cão de Salmoura 31–34; Matriz Rubra 40 |
| Altos Cinéreos | 41–50 | Lobo da Escarpa 41–44; Colosso Cinéreo 50 |
| Confins do Véu | 51–60 | Cão da Névoa 51–54; Regente Fraturado 60 |
| Crônica I | 1–60 (escala com o jogador) | Repetidor, O Compasso |

Total: 140 criaturas lidas em `src/asterion/domain/` (maioria em `road.py`).

## Anexo C — Como os números foram gerados

Scripts de análise (fora do repositório) importaram as funções reais do código: `class_stats`, `enemy_stats`, `road_enemy_stats`, `direct_damage`, `enemy_xp`, `crowns`, `level_xp`, `crowns_per_level`, `max_vigor_for`. As opções A e B usam as mesmas fórmulas com a curva ou o fator trocados. Não foi alterado nenhum arquivo em `src/`, `tests/` ou `alembic/`.
