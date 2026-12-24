# Asterion — Escala Nova Nv.1 → Nv.60 (v1.0.0 FINAL) — Baseline Numérica v2.0

- Data: 2026-12-05
- Estado: **FINAL**. Todas as decisões foram aprovadas pelo autor em 2026-12-04 e 2026-12-05. Junto com `docs/specs/ASTERION_SPEC_PENALIDADE_MORTE_PVE_v0.2.0_FINAL.md`, este documento é a **Baseline Numérica v2.0** (registro em `SOURCE_AUTHORITY.md`).
- Substitui: `ASTERION_AUDITORIA_ESCALA_NV1_60_v0.1.0_PARA_APROVACAO.md`, `ASTERION_ESCALA_NOVA_v0.2.0_PARA_APROVACAO.md` e `ASTERION_ESCALA_PENDENCIAS_APROVACAO_2026-12-05.md`. Eles ficam no repositório só como histórico e trazem as simulações e as alternativas recusadas.
- Substitui, na Fonte Mestra (GDD v1.7.1), a **Baseline Numérica v1.0** (§49) e as regras de arredondamento de §49.0/§9.2 onde houver conflito. Os percentuais, fatores e regras que este documento não cita continuam como estão.
- Código de referência: `origin/main` em `f829e21`. Caminhos relativos a `src/asterion/`.
- Para quem implementa: o **programmer**. Nada aqui pede número novo: se algo não estiver definido, pergunte ao autor.

## 0. Glossário curto

| Termo | O que significa |
|---|---|
| **ceil** | Arredondar para cima. 7,01 vira 8; 7,00 fica 7. |
| **ceil_10** | Arredondar para cima até o múltiplo de 10. 115 vira 120. |
| **G(n)** | Curva de crescimento: quase tudo é "valor do Nv.60 × G(n)". |
| **K(n)** | "Personagem médio" usado para montar criaturas. |
| **C(n)** | Unidade de Coroas do nível n. Recompensas e custos são frações dela. |
| **H(n)** | Horas planejadas por nível (`0,905903 + 0,094097n`, GDD §49.7, não muda). |
| **Composição** | Classe + Caminho + Talentos + equipamento + Runas + Encantamentos + raça. |
| **Ruleset** | Etiqueta de versão gravada em cada combate (`domain/combat_math.py:67`). |
| **Migration** | Script em `alembic/` que altera o banco. |

---

## 1. Regras de arredondamento (valem para tudo)

1. **Um ceil só, no fim.** Tudo que compõe um atributo é somado e multiplicado com valores exatos (Decimal, com fração). Só o **total** passa pelo ceil. Vale para o personagem (composição) e para a criatura (K × categoria × arquétipo × variante × escala de grupo/dificuldade/Masmorra/Evento).
2. **Bônus percentual nunca é arredondado sozinho.** "+1% ATQ" entra como 0,01 × ATQ exato.
3. **Exceção: peça de equipamento.** Cada linha de atributo da peça tem ceil próprio, porque a peça guarda e mostra inteiros (+1 no máximo por linha; no Nv.1 o kit dá DEF 8 em vez de 6). **Aprovado.**
4. **Corte em 9 casas antes do ceil.** O valor é truncado em 9 casas decimais antes do ceil, para que 7,000000001 não vire 8. **Aprovado.**
5. **Dano, cura, barreira, DoT, XP, Coroas, custos, taxas e Vigor usam ceil.** Dano mínimo continua 1. Todos os `ROUND_FLOOR` e `ROUND_HALF_UP`/`ROUND_HALF_EVEN` de regra de jogo viram ceil (itens 9 e 25).
6. **Guardar inteiro, e não só mostrar inteiro.** HP atual, HP máximo, atributos, XP e Coroas gravados são inteiros. Nada que o jogador vê tem casa decimal.
7. **C(n) é a única exceção:** é guardado exato (11,5 no Nv.1) e nunca aparece na tela. Todo valor derivado dele faz um ceil só: `ceil(fator × C(n))`.

---

## 2. Fórmulas

### 2.1 Curva e atributos

- `G(n) = 16^((n − 60) / 59)`. Nv.1 = 0,0625 (1/16); cada nível dá +4,8%.
- **Classe Nv.60** (`CLASS_60` novo; inteiros já fechados):

| Classe | HP | ATQ | DEF | AGI |
|---|---|---|---|---|
| Sentinela | 698 | 109 | 89 | 73 |
| Errante | 614 | 126 | 77 | 87 |
| Vigia | 627 | 125 | 79 | 85 |
| Tecelão | 601 | 130 | 75 | 79 |
| Oráculo | 639 | 119 | 80 | 82 |
| Luminar | 665 | 114 | 84 | 76 |

  Origem: `ceil(Nv.60 de hoje × fator)`, com fatores HP 640/2.578,33; ATQ 120/405,33; DEF 80/294,5; AGI 80/304.
- `Classe(n) = CLASS_60 × G(n)`, **exato**: não arredonda aqui. O ceil acontece só no fim da composição.
- **Raças:** os percentuais não mudam (Remanescente +1,5% em tudo; Alvorano +5% AGI).
- **Caminhos e Talentos estáticos:** os percentuais não mudam. Os 12 Talentos de +1% ficam como estão (item 20).

### 2.2 Criaturas

- `K(n) = (640, 120, 80, 80) × G(n)`.
- `Criatura(n) = ceil(K(n) × Categoria × Arquétipo × Variante × escalas)`. As escalas de grupo, dificuldade, adição de Masmorra, Juramento, Evento e Crônica entram **antes** do ceil (fim de `_apply_stat_multipliers`).
- Categorias novas (HP/ATQ/DEF/AGI): **Comum 1,00/1,75/0,90/0,95; Incomum 1,10/1,75/0,95/1,00; Elite 1,50/1,50/1,05/1,02; Chefe 2,00/1,50/1,10/1,00.**
- Arquétipos (`domain/road.py:328-335`) e Variantes: **não mudam**.
- Chefe Nv.60 com 1.280 de HP: **aprovado** acima do teto.

### 2.3 Nível da criatura (item 28, revoga o override TDO item 7)

- **Terras do Ocaso, Solo:** `nível = clamp(jogador + k, unlock_level, max_level)`.
  - `k` é sorteado uniforme em {0, 1, 2} com a semente do encontro, para o resultado ser o mesmo ao reabrir.
  - Só entram no sorteio de criatura as que têm `unlock_level ≤ jogador + 2`.
- **Terras do Ocaso, Grupo:** a mesma fórmula, com `jogador` = maior nível entre os participantes válidos (regra de referência do GDD, linha 899), sorteado uma vez e congelado no `encounter_id`. O `unlock_level` continua requisito individual de cada membro.
- **Demais Regiões:** sem mudança (`min(nível de referência, max_level)`, `domain/road.py:3542-3543`).
- O nível da criatura **não aparece** na tela.
- Medição (Comum, só ataque básico, Terras do Ocaso): 27% de morte (Nv.1 41%), contra 48% com a regra antiga. Usando recursos: 8%.

### 2.4 Dano, DEF, crítico, poção

- **Redução por DEF:** `DEF / (DEF + 120 × G(nível do atacante))`.
- **Dano direto:** `ceil(ATQ × coeficiente × [1,5 se crítico] × (1 − Redução) × (1 − mitigação))`, mínimo 1.
- **DoT:** a mesma conta com 50% da DEF, ceil, mínimo 1.
- **Não mudam:** crítico base 5 p.p. e ×1,5; Penetração; Esquiva; Bloqueio; tetos de PvP; Defender 45%; Classe de Armadura.
- **Poção de Cura:** 22% do HP máximo, com ceil. Recarga 2 e gastar a vez continuam. **O limite por encontro não muda:** Comum 1, Incomum 1, Elite 2, Chefe 3; Masmorra por run 6/5/4; Evento 2; Juramento 3 (GDD §49.12; `domain/consumables.py:504-512`, aplicado em `application/road.py:2105`). A L10 da revisão de Artes ("sem limite") **não** foi aprovada. *(Correção de 2026-12-05: a primeira redação desta linha dizia "sem limite" por engano.)*
- **HP de revive** (`revive_hp_fraction`): `ceil(HP máximo × fração)`.

### 2.5 Equipamento

- `Núcleo(slot, n) = ceil(Núcleo60 × G(n))`, por linha.

| Slot | Núcleo Nv.60 |
|---|---|
| Principal | ATQ 16 |
| Secundária | ATQ 6, DEF 4 |
| Duas Mãos | ATQ 24 |
| Cabeça | HP 32, DEF 4 |
| Torso | HP 64, DEF 8 |
| Mãos | ATQ 6, DEF 4 |
| Pés | HP 32, AGI 6 |
| Acessório | HP 32, ATQ 6, AGI 4 |
| Artefato | HP 32, ATQ 6, DEF 4, AGI 4 |
| Escudo (template) | HP 16, DEF 6 |

- **Secundárias planas** (`SECONDARY_SCALE`): HP 5,5; ATQ 0,86; DEF 1,5; AGI 2,25. Ceil por linha. PER, CRIT, Esquiva e Bloqueio **não mudam**. Para isso, a escala dessas secundárias de ponto percentual e o `Q(Grau)` de Runas/Encantamentos continuam usando a curva antiga: `Q(n) = sqrt(4^((n−60)/59))` (`domain/growth.py`, `point_secondary_scale`).
- **Aprimoramento:** `ENHANCEMENT_MULTIPLIERS` (×1,02 a ×1,25) não muda. O ceil vale sobre o total da linha da peça.

### 2.6 Vigor (desacoplado)

- O Vigor máximo continua com a fórmula de 2026-11-30, mas sobre a **tabela antiga congelada** dentro de `domain/vigor.py`: `VIGOR_CLASS_60` = Classe Nv.60 de hoje e `VIGOR_GROWTH_BASE = 4`, com `round_half_up` por atributo, como hoje.
- Única mudança: o resultado final usa **ceil**, `ceil(HP/27 + AGI/9)`, e pode subir 1.
- Custo, regeneração e penalidade ×0,5 não mudam.

### 2.7 XP

- `XP(n) = ceil_10(100 + 15n)` para subir do nível n (120 no Nv.1, 990 no Nv.59). Total Nv.1→60: **32.600**.
- **XP por criatura:** `ceil(XP(n) / (20 × H(n)) × Categoria × FatorNível × Powerlevel × Participação × Vigor × Legado)`. Os fatores não mudam (Comum 1,00; Incomum 1,35; Elite 2,75; Chefe 6,00). Sai o `round_10`.
- **Masmorra** (`domain/dungeons.py:146`): usa `level_xp` em vez da cópia da curva.
- **XP percentual** (`_fixed_percent_xp`) e **XP fixa de Missão Coop** (`fixed_quest_xp`): ceil (item 25). Quando as Missões voltarem, a XP fixa de Missão Coop de Chefe será `ceil(0,08 × XP(n))` (Nv.10 = 20; Nv.30 = 44; Nv.59 = 80), com o PowerlevelFactor como hoje.
  - **Revisto em 2026-12-24 (decisão do Pedro):** nas missões da história em 6 atos, valem 50% de `XP(n)` nas duas primeiras e 90% na do chefe, e não os 8% acima. Tabela em `docs/specs/ASTERION_HISTORIA_ATO_1_TELAS_PROPOSTA_2026-12-24.md`.
- **Meta de Exploração das Terras do Ocaso** (override TDO item 5): os percentuais não mudam. Requisito Nv.1→11 = 1.850 XP, então o piso é ceil(7,70% × 1.850) = **143** e o teto é ceil(8,43% × 1.850) = **156**.

### 2.8 Coroas

- `C(n) = 10 + 1,5n`, exato (11,5 no Nv.1; 100 no Nv.60).
- **Por criatura:** `ceil(C(n) × fator)`. Comum 0,05; Incomum 0,08; Elite 0,25; Chefe 0,60.
- **Troca de Caminho** `ceil(1,5 × C)`. **Respec de Talentos e Doutrinas** `ceil(2 × C)`. **Reroll** `ceil(0,50…2,00 × C(nível do item))`. **Trocar/inverter Ofício** `ceil(1,00 / 0,50 × C)`. **Taxa de Receita** `ceil(C(nível do item) × SW × fator de raridade)`.
- **Recompensas por fator × C** (Expedição, Juramento, Flagelo, Evento Mundial, Engajamento, bônus PvPvE): `ceil(fator × C)`, com os fatores de hoje.
- **Aprimoramento:** `ceil(Base[Grau] × SW/10 × raridade × passo)`, Base = **3, 6, 10, 16, 24, 34**.
- **Taxa do Mercado:** `ceil(5% do total)`, mínimo 1. Preço mínimo 1. **Sem teto de Coroas** na carteira (decisão §28).
- **Salão de Guerra:** 0, 6, 11, 17, 22, 28.

### 2.9 Custos fixos

| Custo | Valor |
|---|---|
| Armadura Veste / Leve / Média / Pesada | 50 / 100 / 400 / 1.000 |
| Proficiência de Arma 2ª / 3ª / 4ª / 5ª / 6ª+ | 100 / 250 / 500 / 750 / 1.000 |
| Renomear personagem | 250 |
| Respec de Marcas de Legado | 500 |
| Legado II / III / IV / V | 125 / 250 / 500 / 1.000 |
| Fundar Guilda | 500 |
| Renomear Guilda | 1.000 |
| Obras de Guilda Nv.1–5 | 200 / 350 / 600 / 1.000 / 1.600 |
| Tesouraria por Expedição (resultado) | 0 / 15 / 30 / 50 |
| Tesouraria por Juramento (tier) | 20 / 40 / 70 / 100 |
| Marcos do Chamado (Nv.10 / 30 / 60) | 10 / 20 / 30 |
| Custo fixo de Receita, Grau I–VI | 10 / 16 / 22 / 28 / 34 / 40 (`4 + 6 × Grau`) |
| Taxa de Runa Grau VI (Rara / Épica / Lendária) | 30 / 60 / 100; Grau g: `ceil(Taxa_VI × C(teto do Grau) / C(60))` |
| Taxa de Encantamento Grau VI (Raro / Épico / Lendário) | 20 / 40 / 70; mesma fórmula por Grau |
| Taxa de Alquimia Grau VI (Cura / Purificação / Antídoto / Vigor / Proteção / Dissipador / Resguardo) | 10 / 15 / 15 / 50 / 20 / 25 / 30; mesma fórmula por Grau |
| Dádiva Diária (D1 / D4 / D7) | 10 / 15 / 25 Coroas |
| Viagem e deslocamento | sem custo |

### 2.10 Poção de Cura: loja e drop (item 26)

- **Preço na loja NPC:** `ceil(0,25 × C(n))`, com n = nível máximo da Região da Poção. R1 **7**, R2 **10**, R3 **14**, R4 **18**, R5 **22**, R6 **25**. A loja ainda não existe no código: aplicar quando a pendência 3 (loja) for implementada.
- **Drop:** 1 Poção de Cura da Região. Chance por criatura derrotada: Comum **5%**, Incomum **8%**, Elite **25%**, Chefe **60%**. Com Vigor insuficiente, a chance fica ×0,5 (regra de Vigor). O sorteio usa a semente do conteúdo, como os outros drops.
- Poções que existem hoje: R1 `consumable.heal`, R2 `consumable.heal.vde.ii`, R3 `consumable.heal.nareth.iii`, R4 `consumable.heal.varzeas.iv`. R5 e R6 ainda não têm Poção. A fonte não define essas Poções, e criá-las é com o autor e o game-designer.
- Medição (Comum, usando recursos): 0 Poções → 34% de morte; 1 → 25%; 2 → 16%; 3 → 9%. Como o limite por encontro de Comum é **1 Poção**, a referência real contra a Comum é **25%** usando recursos (a medição de 9% da v0.2.0 permitia 3 Poções). Por isso a Poção é escassa.

### 2.11 Ofícios

- PXP para subir: `ceil(10 + 2n + 0,5n²)` (13 / 80 / 250 nos Nv.1 / 10 / 20).
- PXP por Receita: `ceil((8 + 2L) × mult / 100)`.

### 2.12 Conteúdo com números absolutos

| Onde | Regra | Valores |
|---|---|---|
| Prólogo | fixos | 8 XP; requisito do Nv.2 = 120; Bolsa 2 Coroas; vitória 1 Coroa |
| Contratos (`REWARD_PROFILES`) | `ceil(valor × XPnovo(n)/XPantigo(n))` e `ceil(valor × Cnovo(n)/Cantigo(n))`, n = topo da Região (10, 20, 30, 40, 50, 59) | tabela 3.6 |
| Masmorras (XP de conclusão e de 1ª vez) | `ceil(valor × XPnovo(n)/XPantigo(n))`, n = nível da Masmorra | ex.: Pedreira 76 / 94 / 147; 1ª vez 122 / 150 / 235 |
| Masmorras (Coroas) | `ceil(valor / 10)` | ex.: 65 / 97 / 180 |
| Bestiário (`configured_xp`) | mesma conversão de XP | — |
| Engajamento (`engagement.py:60-66`) | ÷10 | 10 / 15 / 25 |
| Crônica (pausada) | `ceil(÷10)` | 25 … 90 |
| Flagelos | `ceil(valor × Comum_nova(n) / Comum_antiga(n))` por atributo, com a Comum Equilibrada exata (sem arredondar) | tabela 3.7; remedir com `docs/balance/FLAGELOS_BALANCEAMENTO_V1.md` |

`XPantigo(n) = round_100(4000 + 750n + 43n²)`; `Cantigo(n) = round_10(100 + 15n)`.

---

## 3. Tabelas

### 3.1 Progressão por nível (XP e Coroas)

| Nv. | G(n) | XP para subir | XP Comum | XP Incomum | XP Elite | XP Chefe | C(n) | Coroas Comum | Incomum | Elite | Chefe | Caminho 1,5C | Respec 2C |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.0625 | 120 | 6 | 9 | 17 | 36 | 11.5 | 1 | 1 | 3 | 7 | 18 | 23 |
| 2 | 0.0655 | 130 | 6 | 9 | 17 | 36 | 13 | 1 | 2 | 4 | 8 | 20 | 26 |
| 3 | 0.0687 | 150 | 7 | 9 | 18 | 38 | 14.5 | 1 | 2 | 4 | 9 | 22 | 29 |
| 4 | 0.0720 | 160 | 7 | 9 | 18 | 38 | 16 | 1 | 2 | 4 | 10 | 24 | 32 |
| 5 | 0.0754 | 180 | 7 | 9 | 18 | 40 | 17.5 | 1 | 2 | 5 | 11 | 27 | 35 |
| 6 | 0.0791 | 190 | 7 | 9 | 18 | 39 | 19 | 1 | 2 | 5 | 12 | 29 | 38 |
| 7 | 0.0829 | 210 | 7 | 10 | 19 | 41 | 20.5 | 2 | 2 | 6 | 13 | 31 | 41 |
| 8 | 0.0868 | 220 | 7 | 9 | 19 | 40 | 22 | 2 | 2 | 6 | 14 | 33 | 44 |
| 9 | 0.0910 | 240 | 7 | 10 | 19 | 42 | 23.5 | 2 | 2 | 6 | 15 | 36 | 47 |
| 10 | 0.0954 | 250 | 7 | 10 | 19 | 41 | 25 | 2 | 2 | 7 | 15 | 38 | 50 |
| 11 | 0.1000 | 270 | 7 | 10 | 20 | 42 | 26.5 | 2 | 3 | 7 | 16 | 40 | 53 |
| 12 | 0.1048 | 280 | 7 | 10 | 19 | 42 | 28 | 2 | 3 | 7 | 17 | 42 | 56 |
| 13 | 0.1098 | 300 | 8 | 10 | 20 | 43 | 29.5 | 2 | 3 | 8 | 18 | 45 | 59 |
| 14 | 0.1151 | 310 | 7 | 10 | 20 | 42 | 31 | 2 | 3 | 8 | 19 | 47 | 62 |
| 15 | 0.1207 | 330 | 8 | 10 | 20 | 43 | 32.5 | 2 | 3 | 9 | 20 | 49 | 65 |
| 16 | 0.1265 | 340 | 8 | 10 | 20 | 43 | 34 | 2 | 3 | 9 | 21 | 51 | 68 |
| 17 | 0.1326 | 360 | 8 | 10 | 20 | 44 | 35.5 | 2 | 3 | 9 | 22 | 54 | 71 |
| 18 | 0.1389 | 370 | 8 | 10 | 20 | 43 | 37 | 2 | 3 | 10 | 23 | 56 | 74 |
| 19 | 0.1456 | 390 | 8 | 10 | 20 | 44 | 38.5 | 2 | 4 | 10 | 24 | 58 | 77 |
| 20 | 0.1526 | 400 | 8 | 10 | 20 | 44 | 40 | 2 | 4 | 10 | 24 | 60 | 80 |
| 21 | 0.1600 | 420 | 8 | 10 | 21 | 44 | 41.5 | 3 | 4 | 11 | 25 | 63 | 83 |
| 22 | 0.1677 | 430 | 8 | 10 | 20 | 44 | 43 | 3 | 4 | 11 | 26 | 65 | 86 |
| 23 | 0.1757 | 450 | 8 | 10 | 21 | 44 | 44.5 | 3 | 4 | 12 | 27 | 67 | 89 |
| 24 | 0.1842 | 460 | 8 | 10 | 20 | 44 | 46 | 3 | 4 | 12 | 28 | 69 | 92 |
| 25 | 0.1931 | 480 | 8 | 10 | 21 | 45 | 47.5 | 3 | 4 | 12 | 29 | 72 | 95 |
| 26 | 0.2023 | 490 | 8 | 10 | 21 | 44 | 49 | 3 | 4 | 13 | 30 | 74 | 98 |
| 27 | 0.2121 | 510 | 8 | 10 | 21 | 45 | 50.5 | 3 | 5 | 13 | 31 | 76 | 101 |
| 28 | 0.2223 | 520 | 8 | 10 | 21 | 45 | 52 | 3 | 5 | 13 | 32 | 78 | 104 |
| 29 | 0.2330 | 540 | 8 | 11 | 21 | 45 | 53.5 | 3 | 5 | 14 | 33 | 81 | 107 |
| 30 | 0.2442 | 550 | 8 | 10 | 21 | 45 | 55 | 3 | 5 | 14 | 33 | 83 | 110 |
| 31 | 0.2559 | 570 | 8 | 11 | 21 | 45 | 56.5 | 3 | 5 | 15 | 34 | 85 | 113 |
| 32 | 0.2683 | 580 | 8 | 10 | 21 | 45 | 58 | 3 | 5 | 15 | 35 | 87 | 116 |
| 33 | 0.2812 | 600 | 8 | 11 | 21 | 45 | 59.5 | 3 | 5 | 15 | 36 | 90 | 119 |
| 34 | 0.2947 | 610 | 8 | 11 | 21 | 45 | 61 | 4 | 5 | 16 | 37 | 92 | 122 |
| 35 | 0.3089 | 630 | 8 | 11 | 21 | 46 | 62.5 | 4 | 5 | 16 | 38 | 94 | 125 |
| 36 | 0.3237 | 640 | 8 | 11 | 21 | 45 | 64 | 4 | 6 | 16 | 39 | 96 | 128 |
| 37 | 0.3393 | 660 | 8 | 11 | 21 | 46 | 65.5 | 4 | 6 | 17 | 40 | 99 | 131 |
| 38 | 0.3556 | 670 | 8 | 11 | 21 | 45 | 67 | 4 | 6 | 17 | 41 | 101 | 134 |
| 39 | 0.3727 | 690 | 8 | 11 | 21 | 46 | 68.5 | 4 | 6 | 18 | 42 | 103 | 137 |
| 40 | 0.3907 | 700 | 8 | 11 | 21 | 45 | 70 | 4 | 6 | 18 | 42 | 105 | 140 |
| 41 | 0.4095 | 720 | 8 | 11 | 21 | 46 | 71.5 | 4 | 6 | 18 | 43 | 108 | 143 |
| 42 | 0.4292 | 730 | 8 | 11 | 21 | 46 | 73 | 4 | 6 | 19 | 44 | 110 | 146 |
| 43 | 0.4498 | 750 | 8 | 11 | 21 | 46 | 74.5 | 4 | 6 | 19 | 45 | 112 | 149 |
| 44 | 0.4715 | 760 | 8 | 11 | 21 | 46 | 76 | 4 | 7 | 19 | 46 | 114 | 152 |
| 45 | 0.4942 | 780 | 8 | 11 | 21 | 46 | 77.5 | 4 | 7 | 20 | 47 | 117 | 155 |
| 46 | 0.5179 | 790 | 8 | 11 | 21 | 46 | 79 | 4 | 7 | 20 | 48 | 119 | 158 |
| 47 | 0.5429 | 810 | 8 | 11 | 21 | 46 | 80.5 | 5 | 7 | 21 | 49 | 121 | 161 |
| 48 | 0.5690 | 820 | 8 | 11 | 21 | 46 | 82 | 5 | 7 | 21 | 50 | 123 | 164 |
| 49 | 0.5964 | 840 | 8 | 11 | 21 | 46 | 83.5 | 5 | 7 | 21 | 51 | 126 | 167 |
| 50 | 0.6250 | 850 | 8 | 11 | 21 | 46 | 85 | 5 | 7 | 22 | 51 | 128 | 170 |
| 51 | 0.6551 | 870 | 8 | 11 | 21 | 46 | 86.5 | 5 | 7 | 22 | 52 | 130 | 173 |
| 52 | 0.6866 | 880 | 8 | 11 | 21 | 46 | 88 | 5 | 8 | 22 | 53 | 132 | 176 |
| 53 | 0.7197 | 900 | 8 | 11 | 21 | 46 | 89.5 | 5 | 8 | 23 | 54 | 135 | 179 |
| 54 | 0.7543 | 910 | 8 | 11 | 21 | 46 | 91 | 5 | 8 | 23 | 55 | 137 | 182 |
| 55 | 0.7906 | 930 | 8 | 11 | 22 | 46 | 92.5 | 5 | 8 | 24 | 56 | 139 | 185 |
| 56 | 0.8286 | 940 | 8 | 11 | 21 | 46 | 94 | 5 | 8 | 24 | 57 | 141 | 188 |
| 57 | 0.8685 | 960 | 8 | 11 | 22 | 46 | 95.5 | 5 | 8 | 24 | 58 | 144 | 191 |
| 58 | 0.9103 | 970 | 8 | 11 | 21 | 46 | 97 | 5 | 8 | 25 | 59 | 146 | 194 |
| 59 | 0.9541 | 990 | 8 | 11 | 22 | 46 | 98.5 | 5 | 8 | 25 | 60 | 148 | 197 |
| 60 | 1.0000 | — (teto) | — | — | — | — | 100 | 5 | 8 | 25 | 60 | 150 | 200 |

### 3.2 Classe pura (sem equipamento) — HP/ATQ/DEF/AGI

| Nv. | Sentinela | Errante | Vigia | Tecelão | Oráculo | Luminar |
|---|---|---|---|---|---|---|
| 1 | 44/7/6/5 | 39/8/5/6 | 40/8/5/6 | 38/9/5/5 | 40/8/5/6 | 42/8/6/5 |
| 2 | 46/8/6/5 | 41/9/6/6 | 42/9/6/6 | 40/9/5/6 | 42/8/6/6 | 44/8/6/5 |
| 3 | 48/8/7/6 | 43/9/6/6 | 44/9/6/6 | 42/9/6/6 | 44/9/6/6 | 46/8/6/6 |
| 4 | 51/8/7/6 | 45/10/6/7 | 46/9/6/7 | 44/10/6/6 | 46/9/6/6 | 48/9/7/6 |
| 5 | 53/9/7/6 | 47/10/6/7 | 48/10/6/7 | 46/10/6/6 | 49/9/7/7 | 51/9/7/6 |
| 6 | 56/9/8/6 | 49/10/7/7 | 50/10/7/7 | 48/11/6/7 | 51/10/7/7 | 53/10/7/7 |
| 7 | 58/10/8/7 | 51/11/7/8 | 52/11/7/8 | 50/11/7/7 | 53/10/7/7 | 56/10/7/7 |
| 8 | 61/10/8/7 | 54/11/7/8 | 55/11/7/8 | 53/12/7/7 | 56/11/7/8 | 58/10/8/7 |
| 9 | 64/10/9/7 | 56/12/8/8 | 58/12/8/8 | 55/12/7/8 | 59/11/8/8 | 61/11/8/7 |
| 10 | 67/11/9/7 | 59/13/8/9 | 60/12/8/9 | 58/13/8/8 | 61/12/8/8 | 64/11/9/8 |
| 11 | 70/11/9/8 | 62/13/8/9 | 63/13/8/9 | 61/13/8/8 | 64/12/8/9 | 67/12/9/8 |
| 12 | 74/12/10/8 | 65/14/9/10 | 66/14/9/9 | 63/14/8/9 | 67/13/9/9 | 70/12/9/8 |
| 13 | 77/12/10/9 | 68/14/9/10 | 69/14/9/10 | 67/15/9/9 | 71/14/9/10 | 74/13/10/9 |
| 14 | 81/13/11/9 | 71/15/9/11 | 73/15/10/10 | 70/15/9/10 | 74/14/10/10 | 77/14/10/9 |
| 15 | 85/14/11/9 | 75/16/10/11 | 76/16/10/11 | 73/16/10/10 | 78/15/10/10 | 81/14/11/10 |
| 16 | 89/14/12/10 | 78/16/10/12 | 80/16/10/11 | 77/17/10/10 | 81/16/11/11 | 85/15/11/10 |
| 17 | 93/15/12/10 | 82/17/11/12 | 84/17/11/12 | 80/18/10/11 | 85/16/11/11 | 89/16/12/11 |
| 18 | 97/16/13/11 | 86/18/11/13 | 88/18/11/12 | 84/19/11/11 | 89/17/12/12 | 93/16/12/11 |
| 19 | 102/16/13/11 | 90/19/12/13 | 92/19/12/13 | 88/19/11/12 | 94/18/12/12 | 97/17/13/12 |
| 20 | 107/17/14/12 | 94/20/12/14 | 96/20/13/13 | 92/20/12/13 | 98/19/13/13 | 102/18/13/12 |
| 21 | 112/18/15/12 | 99/21/13/14 | 101/20/13/14 | 97/21/12/13 | 103/20/13/14 | 107/19/14/13 |
| 22 | 118/19/15/13 | 103/22/13/15 | 106/21/14/15 | 101/22/13/14 | 108/20/14/14 | 112/20/15/13 |
| 23 | 123/20/16/13 | 108/23/14/16 | 111/22/14/15 | 106/23/14/14 | 113/21/15/15 | 117/21/15/14 |
| 24 | 129/21/17/14 | 114/24/15/17 | 116/24/15/16 | 111/24/14/15 | 118/22/15/16 | 123/21/16/14 |
| 25 | 135/22/18/15 | 119/25/15/17 | 122/25/16/17 | 117/26/15/16 | 124/23/16/16 | 129/23/17/15 |
| 26 | 142/23/19/15 | 125/26/16/18 | 127/26/16/18 | 122/27/16/16 | 130/25/17/17 | 135/24/17/16 |
| 27 | 149/24/19/16 | 131/27/17/19 | 133/27/17/19 | 128/28/16/17 | 136/26/17/18 | 142/25/18/17 |
| 28 | 156/25/20/17 | 137/29/18/20 | 140/28/18/19 | 134/29/17/18 | 143/27/18/19 | 148/26/19/17 |
| 29 | 163/26/21/18 | 144/30/18/21 | 147/30/19/20 | 141/31/18/19 | 149/28/19/20 | 155/27/20/18 |
| 30 | 171/27/22/18 | 150/31/19/22 | 154/31/20/21 | 147/32/19/20 | 157/30/20/21 | 163/28/21/19 |
| 31 | 179/28/23/19 | 158/33/20/23 | 161/32/21/22 | 154/34/20/21 | 164/31/21/21 | 171/30/22/20 |
| 32 | 188/30/24/20 | 165/34/21/24 | 169/34/22/23 | 162/35/21/22 | 172/32/22/22 | 179/31/23/21 |
| 33 | 197/31/26/21 | 173/36/22/25 | 177/36/23/24 | 169/37/22/23 | 180/34/23/24 | 187/33/24/22 |
| 34 | 206/33/27/22 | 181/38/23/26 | 185/37/24/26 | 178/39/23/24 | 189/36/24/25 | 196/34/25/23 |
| 35 | 216/34/28/23 | 190/39/24/27 | 194/39/25/27 | 186/41/24/25 | 198/37/25/26 | 206/36/26/24 |
| 36 | 226/36/29/24 | 199/41/25/29 | 203/41/26/28 | 195/43/25/26 | 207/39/26/27 | 216/37/28/25 |
| 37 | 237/37/31/25 | 209/43/27/30 | 213/43/27/29 | 204/45/26/27 | 217/41/28/28 | 226/39/29/26 |
| 38 | 249/39/32/26 | 219/45/28/31 | 223/45/29/31 | 214/47/27/29 | 228/43/29/30 | 237/41/30/28 |
| 39 | 261/41/34/28 | 229/47/29/33 | 234/47/30/32 | 225/49/28/30 | 239/45/30/31 | 248/43/32/29 |
| 40 | 273/43/35/29 | 240/50/31/34 | 245/49/31/34 | 235/51/30/31 | 250/47/32/33 | 260/45/33/30 |
| 41 | 286/45/37/30 | 252/52/32/36 | 257/52/33/35 | 247/54/31/33 | 262/49/33/34 | 273/47/35/32 |
| 42 | 300/47/39/32 | 264/55/34/38 | 270/54/34/37 | 258/56/33/34 | 275/52/35/36 | 286/49/37/33 |
| 43 | 314/50/41/33 | 277/57/35/40 | 283/57/36/39 | 271/59/34/36 | 288/54/36/37 | 300/52/38/35 |
| 44 | 330/52/42/35 | 290/60/37/42 | 296/59/38/41 | 284/62/36/38 | 302/57/38/39 | 314/54/40/36 |
| 45 | 345/54/44/37 | 304/63/39/43 | 310/62/40/43 | 297/65/38/40 | 316/59/40/41 | 329/57/42/38 |
| 46 | 362/57/47/38 | 319/66/40/46 | 325/65/41/45 | 312/68/39/41 | 331/62/42/43 | 345/60/44/40 |
| 47 | 379/60/49/40 | 334/69/42/48 | 341/68/43/47 | 327/71/41/43 | 347/65/44/45 | 361/62/46/42 |
| 48 | 398/63/51/42 | 350/72/44/50 | 357/72/45/49 | 342/74/43/45 | 364/68/46/47 | 379/65/48/44 |
| 49 | 417/66/54/44 | 367/76/46/52 | 374/75/48/51 | 359/78/45/48 | 382/71/48/49 | 397/68/51/46 |
| 50 | 437/69/56/46 | 384/79/49/55 | 392/79/50/54 | 376/82/47/50 | 400/75/51/52 | 416/72/53/48 |
| 51 | 458/72/59/48 | 403/83/51/57 | 411/82/52/56 | 394/86/50/52 | 419/78/53/54 | 436/75/56/50 |
| 52 | 480/75/62/51 | 422/87/53/60 | 431/86/55/59 | 413/90/52/55 | 439/82/55/57 | 457/79/58/53 |
| 53 | 503/79/65/53 | 442/91/56/63 | 452/90/57/62 | 433/94/54/57 | 460/86/58/60 | 479/83/61/55 |
| 54 | 527/83/68/56 | 464/96/59/66 | 473/95/60/65 | 454/99/57/60 | 483/90/61/62 | 502/86/64/58 |
| 55 | 552/87/71/58 | 486/100/61/69 | 496/99/63/68 | 476/103/60/63 | 506/95/64/65 | 526/91/67/61 |
| 56 | 579/91/74/61 | 509/105/64/73 | 520/104/66/71 | 499/108/63/66 | 530/99/67/68 | 552/95/70/63 |
| 57 | 607/95/78/64 | 534/110/67/76 | 545/109/69/74 | 522/113/66/69 | 555/104/70/72 | 578/100/73/67 |
| 58 | 636/100/82/67 | 559/115/71/80 | 571/114/72/78 | 548/119/69/72 | 582/109/73/75 | 606/104/77/70 |
| 59 | 666/104/85/70 | 586/121/74/84 | 599/120/76/82 | 574/125/72/76 | 610/114/77/79 | 635/109/81/73 |
| 60 | 698/109/89/73 | 614/126/77/87 | 627/125/79/85 | 601/130/75/79 | 639/119/80/82 | 665/114/84/76 |

### 3.3 Classe com o kit inicial do nível (arma + 4 peças Comum +0; raça neutra). Entre parênteses: Classe pura

| Classe | Nv.1 | Nv.5 | Nv.10 | Nv.20 | Nv.30 | Nv.40 | Nv.50 | Nv.60 |
|---|---|---|---|---|---|---|---|---|
| Sentinela | 52/9/9/6 (44/7/6/5) | 64/12/10/7 | 82/14/12/8 | 127/21/18/13 | 203/33/26/20 | 325/53/43/32 | 520/84/68/50 | 826/131/105/79 (698/109/89/73) |
| Errante | **47/10/8/7** (39/8/5/6) | 58/13/9/8 | 74/16/11/10 | 114/24/16/15 | 182/37/23/24 | 292/60/39/37 | 467/94/61/59 | **742/148/93/93** (614/126/77/87) |
| Vigia | 48/11/8/7 (40/8/5/6) | 59/13/9/8 | 75/16/11/10 | 116/25/17/14 | 186/39/24/23 | 297/62/39/37 | 475/99/62/58 | 755/155/95/91 (627/125/79/85) |
| Tecelão | 46/12/8/6 (38/9/5/5) | 57/13/9/7 | 73/17/11/9 | 112/25/16/14 | 179/40/23/22 | 287/64/38/34 | 459/102/59/54 | 729/160/91/85 (601/130/75/79) |
| Oráculo | 48/10/8/7 (40/8/5/6) | 60/12/10/8 | 76/15/11/9 | 118/23/17/14 | 189/36/24/23 | 302/57/40/36 | 483/90/63/56 | 767/141/96/88 (639/119/80/82) |
| Luminar | 50/10/9/6 (42/8/6/5) | 62/12/10/7 | 79/14/12/9 | 122/22/17/13 | 195/34/25/21 | 312/55/41/33 | 499/87/65/52 | 793/136/100/82 (665/114/84/76) |

### 3.4 Criatura Equilibrada por categoria — HP/ATQ/DEF/AGI

| Nv. | Comum | Incomum | Elite | Chefe |
|---|---|---|---|---|
| 1 | 40/14/5/5 | 44/14/5/5 | 60/12/6/6 | 80/12/6/5 |
| 2 | 42/14/5/5 | 47/14/5/6 | 63/12/6/6 | 84/12/6/6 |
| 3 | 44/15/5/6 | 49/15/6/6 | 66/13/6/6 | 88/13/7/6 |
| 4 | 47/16/6/6 | 51/16/6/6 | 70/13/7/6 | 93/13/7/6 |
| 5 | 49/16/6/6 | 54/16/6/7 | 73/14/7/7 | 97/14/7/7 |
| 6 | 51/17/6/7 | 56/17/7/7 | 76/15/7/7 | 102/15/7/7 |
| 7 | 54/18/6/7 | 59/18/7/7 | 80/15/7/7 | 107/15/8/7 |
| 8 | 56/19/7/7 | 62/19/7/7 | 84/16/8/8 | 112/16/8/7 |
| 9 | 59/20/7/7 | 65/20/7/8 | 88/17/8/8 | 117/17/9/8 |
| 10 | 62/21/7/8 | 68/21/8/8 | 92/18/9/8 | 123/18/9/8 |
| 11 | 64/21/8/8 | 71/21/8/8 | 96/18/9/9 | 128/18/9/8 |
| 12 | 68/23/8/8 | 74/23/8/9 | 101/19/9/9 | 135/19/10/9 |
| 13 | 71/24/8/9 | 78/24/9/9 | 106/20/10/9 | 141/20/10/9 |
| 14 | 74/25/9/9 | 82/25/9/10 | 111/21/10/10 | 148/21/11/10 |
| 15 | 78/26/9/10 | 85/26/10/10 | 116/22/11/10 | 155/22/11/10 |
| 16 | 81/27/10/10 | 90/27/10/11 | 122/23/11/11 | 162/23/12/11 |
| 17 | 85/28/10/11 | 94/28/11/11 | 128/24/12/11 | 170/24/12/11 |
| 18 | 89/30/11/11 | 98/30/11/12 | 134/26/12/12 | 178/26/13/12 |
| 19 | 94/31/11/12 | 103/31/12/12 | 140/27/13/12 | 187/27/13/12 |
| 20 | 98/33/11/12 | 108/33/12/13 | 147/28/13/13 | 196/28/14/13 |
| 21 | 103/34/12/13 | 113/34/13/13 | 154/29/14/14 | 205/29/15/13 |
| 22 | 108/36/13/13 | 119/36/13/14 | 161/31/15/14 | 215/31/15/14 |
| 23 | 113/37/13/14 | 124/37/14/15 | 169/32/15/15 | 225/32/16/15 |
| 24 | 118/39/14/14 | 130/39/14/15 | 177/34/16/16 | 236/34/17/15 |
| 25 | 124/41/14/15 | 136/41/15/16 | 186/35/17/16 | 248/35/17/16 |
| 26 | 130/43/15/16 | 143/43/16/17 | 195/37/17/17 | 260/37/18/17 |
| 27 | 136/45/16/17 | 150/45/17/17 | 204/39/18/18 | 272/39/19/17 |
| 28 | 143/47/17/17 | 157/47/17/18 | 214/41/19/19 | 285/41/20/18 |
| 29 | 150/49/17/18 | 165/49/18/19 | 224/42/20/20 | 299/42/21/19 |
| 30 | 157/52/18/19 | 172/52/19/20 | 235/44/21/20 | 313/44/22/20 |
| 31 | 164/54/19/20 | 181/54/20/21 | 246/47/22/21 | 328/47/23/21 |
| 32 | 172/57/20/21 | 189/57/21/22 | 258/49/23/22 | 344/49/24/22 |
| 33 | 180/60/21/22 | 198/60/22/23 | 270/51/24/23 | 360/51/25/23 |
| 34 | 189/62/22/23 | 208/62/23/24 | 283/54/25/25 | 378/54/26/24 |
| 35 | 198/65/23/24 | 218/65/24/25 | 297/56/26/26 | 396/56/28/25 |
| 36 | 208/68/24/25 | 228/68/25/26 | 311/59/28/27 | 415/59/29/26 |
| 37 | 218/72/25/26 | 239/72/26/28 | 326/62/29/28 | 435/62/30/28 |
| 38 | 228/75/26/28 | 251/75/28/29 | 342/65/30/30 | 456/65/32/29 |
| 39 | 239/79/27/29 | 263/79/29/30 | 358/68/32/31 | 478/68/33/30 |
| 40 | 251/83/29/30 | 276/83/30/32 | 376/71/33/32 | 501/71/35/32 |
| 41 | 263/86/30/32 | 289/86/32/33 | 394/74/35/34 | 525/74/37/33 |
| 42 | 275/91/31/33 | 303/91/33/35 | 413/78/37/36 | 550/78/38/35 |
| 43 | 288/95/33/35 | 317/95/35/36 | 432/81/38/37 | 576/81/40/36 |
| 44 | 302/100/34/36 | 332/100/36/38 | 453/85/40/39 | 604/85/42/38 |
| 45 | 317/104/36/38 | 348/104/38/40 | 475/89/42/41 | 633/89/44/40 |
| 46 | 332/109/38/40 | 365/109/40/42 | 498/94/44/43 | 663/94/46/42 |
| 47 | 348/114/40/42 | 383/114/42/44 | 522/98/46/45 | 695/98/48/44 |
| 48 | 365/120/41/44 | 401/120/44/46 | 547/103/48/47 | 729/103/51/46 |
| 49 | 382/126/43/46 | 420/126/46/48 | 573/108/51/49 | 764/108/53/48 |
| 50 | 401/132/46/48 | 441/132/48/51 | 601/113/53/52 | 801/113/56/51 |
| 51 | 420/138/48/50 | 462/138/50/53 | 629/118/56/54 | 839/118/58/53 |
| 52 | 440/145/50/53 | 484/145/53/55 | 660/124/58/57 | 879/124/61/55 |
| 53 | 461/152/52/55 | 507/152/55/58 | 691/130/61/59 | 922/130/64/58 |
| 54 | 483/159/55/58 | 532/159/58/61 | 725/136/64/62 | 966/136/67/61 |
| 55 | 506/167/57/61 | 557/167/61/64 | 759/143/67/65 | 1012/143/70/64 |
| 56 | 531/175/60/63 | 584/175/63/67 | 796/150/70/68 | 1061/150/73/67 |
| 57 | 556/183/63/67 | 612/183/67/70 | 834/157/73/71 | 1112/157/77/70 |
| 58 | 583/192/66/70 | 641/192/70/73 | 874/164/77/75 | 1166/164/81/73 |
| 59 | 611/201/69/73 | 672/201/73/77 | 916/172/81/78 | 1222/172/84/77 |
| 60 | 640/210/72/76 | 704/210/76/80 | 960/180/84/82 | 1280/180/88/80 |

### 3.5 Equipamento (núcleo e uma secundária plana típica)

| Peça | Nv.1 | Nv.5 | Nv.10 | Nv.20 | Nv.30 | Nv.40 | Nv.50 | Nv.60 |
|---|---|---|---|---|---|---|---|---|
| Principal Comum (ATQ) | 1 | 2 | 2 | 3 | 4 | 7 | 11 | 16 |
| Principal Raro/Épico/Lendário (ATQ + secundária ATQ) | 1+1 | 2+1 | 2+1 | 3+1 | 4+1 | 7+1 | 11+1 | 16+2 |
| Principal Mítico | 1+1 | 2+1 | 2+1 | 3+1 | 4+1 | 7+1 | 11+2 | 16+2 |
| 2H Comum (ATQ) | 2 | 2 | 3 | 4 | 6 | 10 | 16 | 24 |
| Torso Comum (HP/DEF) | 4/1 | 5/1 | 7/1 | 10/2 | 16/2 | 26/4 | 41/6 | 64/8 |
| Torso Raro (+ secundária HP) | +1 | +1 | +1 | +1 | +2 | +3 | +4 | +7 |
| Torso Mítico (+ secundária HP) | +1 | +1 | +1 | +2 | +3 | +4 | +7 | +10 |
| Cabeça Comum (HP/DEF) | 2/1 | 3/1 | 4/1 | 5/1 | 8/1 | 13/2 | 21/3 | 32/4 |
| Mãos Comum (ATQ/DEF) | 1/1 | 1/1 | 1/1 | 1/1 | 2/1 | 3/2 | 4/3 | 6/4 |
| Pés Comum (HP/AGI) | 2/1 | 3/1 | 4/1 | 5/1 | 8/2 | 13/3 | 21/4 | 32/6 |
| Acessório Comum (HP/ATQ/AGI) | 2/1/1 | 3/1/1 | 4/1/1 | 5/1/1 | 8/2/1 | 13/3/2 | 21/4/3 | 32/6/4 |
| Artefato Comum (HP/ATQ/DEF/AGI) | 2/1/1/1 | 3/1/1/1 | 4/1/1/1 | 5/1/1/1 | 8/2/1/1 | 13/3/2/2 | 21/4/3/3 | 32/6/4/4 |

### 3.6 Contratos (XP / Coroas)

| Região | Caça (XP / Coroas) | Coleta | Entrega | Investigação |
|---|---|---|---|---|
| R1 | 19 / 3 | 18 / 3 | 19 / 3 | 18 / 3 |
| R2 | 49 / 7 | 44 / 6 | 46 / 7 | 44 / 6 |
| R3 | 82 / 11 | 74 / 10 | 78 / 10 | 74 / 10 |
| R4 | 117 / 14 | 106 / 13 | 111 / 14 | 106 / 13 |
| R5 | 153 / 18 | 138 / 17 | 145 / 18 | 138 / 17 |
| R6 | 193 / 22 | 174 / 20 | 184 / 21 | 174 / 20 |

### 3.7 Flagelos (HP/ATQ/DEF/AGI)

| Flagelo | Nv. | Hoje | Novo |
|---|---|---|---|
| Varkhenn | 10 | 35.060/138/100/94 | 3.841/27/9/8 |
| Nharvek | 20 | 51.000/195/120/101 | 7.066/49/13/11 |
| Azharel | 30 | 53.300/198/160/165 | 9.340/62/22/22 |
| Hemrath | 40 | 63.880/320/177/190 | 14.159/127/31/32 |
| Korvann | 50 | 98.740/310/306/204 | 27.682/155/66/43 |
| Vaelith | 60 | 107.840/401/322/334 | 38.241/254/88/88 |

### 3.8 Vigor máximo (tabela antiga congelada, ceil)

| Nv. | Sentinela | Errante | Vigia | Tecelão | Oráculo | Luminar |
|---|---|---|---|---|---|---|
| 1 | 34 | 33 | 33 | 31 | 33 | 33 |
| 5 | 37 | 36 | 36 | 34 | 36 | 36 |
| 10 | 42 | 40 | 40 | 38 | 40 | 41 |
| 15 | 47 | 45 | 45 | 43 | 45 | 46 |
| 20 | 53 | 51 | 51 | 48 | 51 | 52 |
| 25 | 60 | 57 | 57 | 54 | 57 | 58 |
| 30 | 67 | 64 | 64 | 61 | 65 | 65 |
| 35 | 75 | 72 | 72 | 69 | 73 | 73 |
| 40 | 85 | 81 | 81 | 77 | 82 | 82 |
| 45 | 95 | 91 | 91 | 87 | 92 | 93 |
| 50 | 107 | 102 | 103 | 98 | 103 | 104 |
| 55 | 120 | 114 | 115 | 110 | 116 | 117 |
| 60 | 135 | 129 | 130 | 123 | 130 | 132 |

---

## 4. O que muda no código (arquivo:linha em `f829e21`)

### 4.1 Combate e atributos

| Arquivo:linha | Hoje | Depois |
|---|---|---|
| `domain/combat_math.py:20-27` `CLASS_60` | 2808/368/324/276 … | tabela 2.1 |
| `domain/combat_math.py:67` | `gdd-1.4.9-baseline-1.0` | ruleset novo `baseline-2.0`; combates antigos continuam no ruleset gravado |
| `domain/combat_math.py:77-82` `growth` | `4 ** …` | `16 ** …` |
| `domain/combat_math.py:85-93` `class_stats` | `ROUND_HALF_UP` por atributo | exato, sem arredondar |
| `domain/combat_math.py:123-139` `finalize_primary_stats` | `ROUND_HALF_UP` | corte em 9 casas e ceil |
| `domain/combat_math.py:259-273` `neutral_stats` | 7735/3 … | 640/120/80/80 |
| `domain/combat_math.py:276-289` `enemy_stats` | `ROUND_HALF_UP` | ceil, recebendo as escalas extras |
| `domain/combat_math.py:315-318` | `100 + 5×nível` | `120 × G(nível)` |
| `domain/combat_math.py:344`, `:363` | `ROUND_FLOOR` | ceil |
| `domain/combat.py` (33 `ROUND_FLOOR`, ex.: 552, 1181, 2597, 6956, 7247) | floor | ceil, todos |
| `domain/combat.py:1159`, `:6519` | HP de revive fracionário | ceil |
| `domain/road.py:322-327` `CATEGORY` | tabela de hoje | tabela 2.2 |
| `domain/road.py:1856`, `:1859` | núcleos de hoje | tabela 2.5 |
| `domain/road.py:1958`, `:1974` | `ROUND_HALF_UP` | ceil |
| `domain/road.py:3533-3543` `hunt_enemy_level` | Terras do Ocaso = `max_level` | regra 2.3 (recebe a semente do encontro) |
| `domain/road.py:3546-3572` `eligible_creature_weights` (Terras do Ocaso) | ignora `unlock_level` em Solo | só criaturas com `unlock_level ≤ jogador + 2` |
| `domain/road.py:4356-4366`, `:4482` `_apply_stat_multipliers` | multiplica depois do inteiro | fatores entram em `enemy_stats` antes do ceil |
| `domain/equipment_modifications.py:190-191` | HP 8,5 … | 5,5 / 0,86 / 1,5 / 2,25 |
| `domain/vigor.py:28-35` | `class_stats` atual, `ROUND_HALF_UP` | tabela congelada, ceil |
| Chamadas de escala em `application/group_hunts.py:345`, `application/oaths.py:494`, `application/world_events.py:984`, `domain/*_dungeon.py` (`_dungeon_boss_scale`, adds ×0,20), `chronicle_encounters.py:178`, `chronicle_events.py:169` | passam fatores ao `_apply_stat_multipliers` | passam para `enemy_stats` |

### 4.2 XP

| Arquivo:linha | Depois |
|---|---|
| `application/progression.py:14-17` `level_xp` | `ceil_10(100 + 15n)` |
| `domain/road.py:3668-3700` `enemy_xp` | usa `level_xp`; ceil; sem `round_10` |
| `domain/road.py:3727` `fixed_quest_xp` | ceil |
| `application/road.py:8129-8135` `_fixed_percent_xp` | ceil |
| `domain/dungeons.py:146` | usa `level_xp` |
| `domain/prologue.py:27-28` | 8; 120 |
| `bot/prologue_ui.py:38` | "8 XP", "1 Coroa" |
| `application/dungeons.py` (blocos `completion_xp_by_difficulty`, `first_clear_xp_by_difficulty`, `crowns_by_difficulty`, ex.: 615-629) | conversão 2.12 |
| `application/bestiary.py:34-50`, `:596-650` | conversão 2.12 |
| `domain/contracts_config.py:63-88` | tabela 3.6 |
| `domain/professions.py:1500`, `:1525` | fórmulas 2.11 |

### 4.3 Coroas e custos

| Arquivo:linha | Depois |
|---|---|
| `domain/economy.py:8-20` | `C(n) = 10 + 1,5n` (Decimal); helper `ceil_crowns(fator, n)`; Caminho `ceil(1,5C)` |
| `domain/road.py:3730-3738` `crowns` | `ceil(C(n) × fator)` |
| `application/talents.py:90`, `:184`; `application/doctrines.py:771`, `:943` | `ceil(2 × C)` |
| `domain/equipment_modifications.py:42` | 3, 6, 10, 16, 24, 34 |
| `domain/equipment_modifications.py:243`, `:362` | ceil |
| `domain/professions.py:1546`, `:1591` | ceil |
| `domain/professions.py:699, 759, 781, 888, 909, 971` `fixed_crown_cost` | 40 / 10 / 16 / 22 / 28 / 34, conforme o Grau de cada Receita (`4 + 6 × Grau`) |
| `domain/expeditions.py:385`, `domain/oaths.py:499`, `domain/flagelos.py:601`, `domain/world_events.py:366`, `domain/engagement.py:221`, `application/pvpve.py:931` | `ceil(fator × C)` |
| `domain/engagement.py:60-66` | 10 / 15 / 25 |
| `domain/engagement.py:125` `RECRUIT_MILESTONES` | {10: 10, 30: 20, 60: 30} |
| `domain/guild_works.py:31` | 0, 6, 11, 17, 22, 28 |
| `domain/armor_proficiency.py:38-41` | 50 / 100 / 400 / 1.000 |
| `domain/weapon_proficiency.py:289-290` | 100 / 250 / 500 / 750 / 1.000 |
| `domain/legacy.py:19-25` | 0 / 125 / 250 / 500 / 1.000 |
| `domain/legacy_marks.py:30` | 500 |
| `application/account.py:38` | 250 |
| `domain/guilds.py:32`, `:139`, `:150` | 500; 200…1.600; 1.000 |
| `domain/expeditions.py:68-72`, `domain/oaths.py:51` | 0/15/30/50; 20/40/70/100 |
| `domain/market.py:84` `cumulative_fee` | ceil (mínimo 1 quando o total > 0) |
| `application/prologue.py:51`, `:55` | 2; 1 |
| `domain/chronicle.py:536-555` | `ceil(÷10)` |
| `domain/flagelos.py:174-380` (6 definições) | tabela 3.7 |
| Drop de Poção (fechamento de vitória PvE com drop) | regra 2.10 |

### 4.4 Textos e testes

- Todos os testes com vetores fixos da Baseline v1.0 mudam para os valores deste documento.
- Textos de UI com número absoluto (Prólogo, Ajuda, Treinador, Guilda, Legado) devem ler o valor da constante, e não trazer o número digitado.

---

## 5. Migration (personagens e itens atuais)

Decisão do autor: recalcular os personagens atuais. O Beta será zerado depois.

1. **Janela de manutenção:** bot parado.
2. **Combates abertos:** encerrar todos sem recompensa e sem penalidade (Caçada, Desbravar, Grupo, Masmorra, Juramento, Expedição, Flagelo, Evento, PvP). Liberar as atividades.
3. **HP:** recalcular o HP máximo na escala nova. `HP atual = ceil(HP atual antigo / HP máximo antigo × HP máximo novo)`, mínimo 1 para quem estava vivo.
4. **XP no nível:** `ceil(XP atual × XPnovo(n) / XPantigo(n))`. O nível não muda.
5. **Coroas:** carteira `ceil(Coroas / 10)`. Tesouraria da Guilda `ceil(valor / 100)`. Progresso de Obra em Coroas: `ceil(÷100)`.
6. **Itens:** recalcular o `core` pelo núcleo novo e pelo `item_level`. Secundárias planas: `ceil(valor antigo × escala nova / escala antiga)` por atributo (HP 5,5/8,5; ATQ 0,86/1,35; DEF 1,5/2,30; AGI 2,25/3,00). Não mudam: secundárias de ponto percentual, Runas, Encantamentos, nível de aprimoramento, Grau e Classe de Armadura.
7. **Mercado:** preço dos anúncios abertos `ceil(preço / 10)`. O mínimo continua 1.
8. **PXP de Ofício:** `ceil(PXP atual × PXPnovo(nível) / PXPantigo(nível))`.
9. **Vigor:** não muda (o máximo fica igual).
10. **XP caído:** criar as colunas da spec de morte (`fallen_xp` = 0 para todos).
11. **Ruleset:** tudo criado depois da migration usa `baseline-2.0`.
12. A migration precisa ser **idempotente**: guardar um marcador de versão da escala, para não dividir duas vezes.

---

## 6. Critérios de aceite (QA)

Fórmulas:
- CA1. `growth(1) = 0,0625`, `growth(60) = 1`.
- CA2. Errante Nv.1 puro = 39/8/5/6; Nv.60 = 614/126/77/87. Sentinela Nv.60 = 698/109/89/73.
- CA3. Errante Nv.1 com o kit = 47/10/8/7; Nv.60 com o kit = 742/148/93/93.
- CA4. Comum Equilibrada Nv.1 = 40/14/5/5; Nv.60 = 640/210/72/76. Chefe Nv.60 = 1.280/180/88/80.
- CA5. Remanescente Errante Nv.1 = 39/8/5/6 (igual ao neutro); Nv.60 = 624/128/79/89.
- CA6. Adição de Masmorra com HP 507 × 0,20 gera HP **102** (nunca 101,4).
- CA7. Errante Nv.1 contra Comum Nv.1, sem crítico: causa 6 e sofre 7.
- CA8. Poção com HP máximo 47 cura ceil(10,34) = 11.
- CA9. `level_xp(1) = 120`, `level_xp(59) = 990`; soma de 1 a 59 = 32.600.
- CA10. XP de Comum Nv.1 = 6; de Chefe Nv.1 = 36.
- CA11. `crowns_per_level(1) = 11,5`; Comum Nv.1 paga 1 Coroa; Chefe Nv.60 paga 60.
- CA12. Troca de Caminho Nv.1 = 18; Respec de Talentos Nv.1 = 23.
- CA13. Os custos fixos da tabela 2.9 batem com as constantes.
- CA14. Vigor máximo de Sentinela Nv.1 = 34; Errante Nv.1 = 33; Sentinela Nv.60 = 135.
- CA15. Taxa do Mercado de uma venda de 5 Coroas = 1.

Nível da criatura:
- CA16. Terras do Ocaso, jogador Nv.1: o nível de toda criatura sorteada fica entre `unlock_level` e `min(3, max_level)`. Vigia Rachado (unlock 7) não aparece.
- CA17. Mesma semente, mesmo nível ao reabrir a tela.
- CA18. O nível da criatura não aparece em nenhuma tela de combate.
- CA19. Vales dos Enforcados e Regiões seguintes: o nível segue `min(referência, max_level)`.

Arredondamento:
- CA20. Nenhum `ROUND_FLOOR`, `ROUND_HALF_UP` ou `ROUND_HALF_EVEN` em regra de jogo nos arquivos da seção 4 (busca no código). A tabela congelada do Vigor é a única exceção.
- CA21. HP atual e HP máximo gravados são inteiros depois de qualquer combate.

Poção:
- CA22. Em 10.000 sorteios com sementes diferentes, o drop de Poção de Comum fica entre 4% e 6%; de Chefe, entre 57% e 63%. Com Vigor 0, entre 2% e 3% (Comum).

Migration:
- CA23. Personagem Nv.10 com 7.900 XP (metade do nível antigo) fica com `ceil(7.900 × 250 / 15.800) = 125`.
- CA24. Carteira com 12.345 Coroas fica com 1.235.
- CA25. HP 300/600 antigo vira 50% do HP máximo novo (ceil).
- CA26. Rodar a migration duas vezes não muda nada na segunda.
- CA27. `alembic upgrade head`, `alembic downgrade -1` e `alembic check` passam num banco descartável.

Simulação de regressão (script de balanceamento, sem banco):
- CA28. Comum do mesmo nível, só ataque básico, média das 6 Classes nos Nv.1/10/30/60: morte entre 30% e 45% (referência 37%).
- CA29. Terras do Ocaso com a regra 2.3, só ataque básico: morte entre 20% e 35% (referência 27%).

---

## 7. Riscos que continuam abertos (não bloqueiam a implementação)

| # | Risco | Onde tratar |
|---|---|---|
| R1 | A taxa de morte sobe com o nível (23% → 56% na Comum só no ataque básico) | Pendência 4 (criaturas), ajuste por criatura (item 4 aprovado) |
| R2 | A revisão de Artes (Defesa Perfeita, Exposição, Barreira) muda as taxas | Remedir depois (item 30) |
| R3 | Flagelos, Arena, Salas PvP e Crônica foram medidos no motor antigo | Remedir depois da implementação |
| R4 | Poção nas Regiões 5 e 6 não existe | Game-designer e autor |
| R5 | Loja NPC não existe | Pendência 3 |
