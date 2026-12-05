# Asterion — Escala Nova Nv.1 → Nv.60 (v0.2.0, PARA APROVAÇÃO)

- Data: 2026-12-04
- Autor da análise: systems-designer
- Base: `docs/balance/ASTERION_AUDITORIA_ESCALA_NV1_60_v0.1.0_PARA_APROVACAO.md` (auditoria v0.1.0)
- Pendência: `docs/PENDENCIAS.md`, item 2 ("Balanceamento geral e números")
- Estado: **proposta**. **Todo número deste documento é PROPOSTA** e aguarda aprovação do autor. Nada aqui é canônico até virar a **Baseline Numérica v2.0** no GDD e em `docs/SOURCE_AUTHORITY.md`.

## 0. O que o autor pediu e como este documento responde

| Pedido do autor | Como foi atendido |
|---|---|
| "Balanceia tudo" | Seções 1 a 4 cobrem atributos, curva, HP, ATQ, DEF, crítico, Vigor, XP, Coroas, recompensas e todos os custos achados no código. |
| Teto ~1.000; Nv.1 HP ~50 / ATQ ~10; Nv.60 HP ~800 / ATQ ~150; XP por nível em centenas; item mais caro ~1.000 | Errante com o kit: Nv.1 = **47 HP / 10 ATQ**; Nv.60 = **742 HP / 148 ATQ**. XP por nível de **120 a 990**. Custo pessoal mais caro: **1.000**. Exceções que passam de 1.000 estão listadas na seção 6. |
| Sempre arredondar para cima (ceil) sem distorcer bônus pequenos | Regra "um ceil só, no fim" (seção 1.1). Bônus percentuais nunca são arredondados sozinhos. |
| Regra de exibição: nenhum número com casa decimal | Seção 1.2. O HP "101.4" vem de `road.py:4356-4366` (explicado lá). |
| Estilo Souls: Comum só com ataque básico mata ~1 em 3 | Simulado com o motor real de combate: **37%** de morte só com ataque básico; **9%** usando poção e Arte (0% até o Nv.10). Elite: 88% × 43%. Chefe: ~99% × ~74% (seção 3). |
| Penalidade de morte (perde o XP do nível atual) | A curva de XP foi pensada para isso (seção 1.9). |
| Personagens existentes | **Decidido pelo autor:** migration que recalcula personagens e itens atuais para a escala nova (seção 5.1). O Beta será zerado depois. |

### Glossário curto

| Termo | O que significa |
|---|---|
| **ceil** | "Arredondar para cima". 7,01 vira 8; 7,00 continua 7. |
| **G(n)** | Curva de crescimento por nível. Quase tudo é "valor do Nv.60 × G(n)". |
| **K(n)** | O "personagem médio" (média das 6 Classes sem equipamento) no nível n. As criaturas são montadas a partir dele. |
| **C(n)** | A "unidade de Coroas" do nível n. Recompensas e custos são frações de C(n). |
| **H(n)** | Horas planejadas por nível (fórmula do GDD v1.7.1 §49.7, não muda). |
| **Composição** | A soma de tudo que dá atributo: Classe + Caminho + Talentos + equipamento + Runas + Encantamentos + raça. |
| **Migration** | Script que altera o banco (pasta `alembic/`). |
| **Ruleset** | Etiqueta de versão gravada em cada combate (`combat_math.py:66-75`). Serve para não misturar regras antigas e novas no mesmo combate. |
| **Payload** | O "pacote" de dados que o banco guarda para cada item (núcleo, secundárias, aprimoramento). |

---

## 1. Fórmulas novas (todas PROPOSTA)

### 1.1 Regra geral de arredondamento

1. **Um ceil só, no fim.** Tudo que compõe um atributo é somado e multiplicado com os valores exatos (com fração). Só o **total** passa pelo ceil. Isso vale para o personagem (Classe + Caminho + Talentos + equipamento + raça) e para a criatura (base × categoria × arquétipo × variante × escala de grupo/dificuldade).
2. **Bônus percentual nunca é arredondado sozinho.** "+1% ATQ" entra na conta como 0,01 × ATQ exato. Se ele fosse arredondado sozinho para cima, valeria sempre pelo menos 1 ponto (com ATQ 10, isso seria +10%, não +1%). É exatamente a distorção que o autor apontou.
3. **Exceção: peças de equipamento.** Cada peça guarda e mostra números inteiros (regra 1.2). Por isso cada linha de atributo da peça tem ceil próprio. Isso dá no máximo +1 por linha. Efeito medido: com o kit de 4 peças, a DEF do Nv.1 fica 8 em vez de 6; a partir do Nv.20 a diferença some (≤1). As simulações da seção 3 já usam esse valor "inflado".
4. **Pequena folga numérica.** Antes do ceil, o valor é cortado em 9 casas decimais. Sem isso, uma conta que deveria dar 7 exato, mas dá 7,000000000001 por causa da potência decimal, viraria 8.
5. **Dano, cura, barreira, DoT, XP e Coroas também usam ceil** (hoje dano e cura usam `floor`, que arredonda para baixo). Dano mínimo continua 1.

Efeito prático da regra 1 na raça: hoje a Classe é arredondada antes de somar o resto (`combat_math.py:85-93`). Se isso continuar com ceil, o Remanescente (+1,5%) ganharia **+1 em todos os atributos em todos os níveis** (ATQ 8 → 9 no Nv.1, ou seja, +12,5%). Com a regra 1 (Classe exata, ceil só no total), o Remanescente Errante fica 39/8/5/6 no Nv.1 (igual ao humano neutro) e 624/128/79/89 no Nv.60 (+10/+2/+2/+2), que é o +1,5% real.

### 1.2 Regra de exibição: nenhum número com casa decimal

**Regra (pedido do autor):** nada que o jogador vê tem casa decimal. HP, dano, cura, barreira, XP, Coroas e atributos aparecem inteiros, arredondados para cima. 101,4 vira 102.

**Recomendação:** arredondar o **valor guardado**, e não só o exibido. Se só a tela arredondar, o jogador vê 102, mas o combate usa 101,4; depois de um golpe de 30, a tela mostraria 72 (de 71,4) e o jogador faria a conta 102 − 30 = 72 e acharia certo, mas em outro golpe a soma não bate. Guardando inteiro, tela e regra sempre concordam.

**De onde vem o "101.4" de HP de criatura:**

- `src/asterion/domain/road.py:4356-4366` — a função `_apply_stat_multipliers` multiplica HP/ATQ/DEF/AGI pelos fatores de escala **sem arredondar**. Ela é chamada em `road.py:4482`, depois que `road_enemy_stats` já fechou o inteiro.
- Quem passa esses fatores: as adições de Masmorra com HP ×0,20 (`altos_bastilha_dungeon.py:108`, `altos_pedreira_dungeon.py:89`), as escalas de chefe de Masmorra por dificuldade e grupo (`altos_bastilha_dungeon.py:101`, `altos_pedreira_dungeon.py:103`, `confins_arquivo_dungeon.py:78` e demais `_dungeon_boss_scale`), Caçada em Grupo (`application/group_hunts.py:345`), Juramentos (`application/oaths.py:494`), Evento Mundial (`application/world_events.py:984`) e Crônica (`chronicle_encounters.py:178`, `chronicle_events.py:169`). Exemplo: um add com HP 507 × 0,20 = **101,4**.
- Mesmo problema no HP atual de quem é revivido: `combat.py:1159` e `combat.py:6519` fazem `HP máximo × fração` sem arredondar.
- Correção proposta: passar esses fatores para dentro de `enemy_stats` (para entrarem antes do ceil único) e aplicar ceil no HP de revive.

### 1.3 Curva de crescimento G(n)

`G(n) = 16^((n − 60) / 59)` — hoje é `4^((n − 60) / 59)` (`combat_math.py:77-82`).

| Nv. | 1 | 5 | 10 | 20 | 30 | 40 | 50 | 60 |
|---|---|---|---|---|---|---|---|---|
| G(n) hoje | 0,250 | 0,282 | 0,309 | 0,391 | 0,494 | 0,625 | 0,791 | 1 |
| G(n) novo | 0,0625 | 0,0754 | 0,0954 | 0,1526 | 0,2442 | 0,3907 | 0,6250 | 1 |

- O Nv.1 passa a valer **1/16 do Nv.60** (hoje 1/4). Isso fecha a referência do autor: HP 50 → 800 é exatamente ×16.
- Cada nível dá **+4,8%** (hoje +2,4%). Subir de nível passa a ser sentido.
- Efeito colateral: diferença de nível pesa mais. Criatura 9 níveis acima tem **+53%** de atributos (hoje +24%). Ver risco 6.5.

### 1.4 Atributos de Classe (sem equipamento)

Fórmula: `Atributo(n) = valor_Nv60 × G(n)`, exato, e ceil só no total (regra 1.1).
Valores do Nv.60 = Nv.60 de hoje × fator por atributo, para manter a diferença entre as Classes igual à de hoje. Fatores: HP 640/2.578,33; ATQ 120/405,33; DEF 80/294,5; AGI 80/304.

| Classe | Nv.60 hoje (HP/ATQ/DEF/AGI) | Nv.60 novo |
|---|---|---|
| Sentinela | 2808/368/324/276 | **698/109/89/73** |
| Errante | 2470/424/282/330 | **614/126/77/87** |
| Vigia | 2522/420/288/321 | **627/125/79/85** |
| Tecelão | 2418/436/273/300 | **601/130/75/79** |
| Oráculo | 2574/400/291/309 | **639/119/80/82** |
| Luminar | 2678/384/309/288 | **665/114/84/76** |
| K(60) (média) | 2578,3/405,3/294,5/304 | **640/120/80/80** |

**Raças:** os percentuais não mudam (Remanescente +1,5% em tudo; Alvorano +5% AGI). Com a regra 1.1 eles deixam de ser distorcidos (ver 1.1).

**Caminhos e Talentos estáticos:** os percentuais não mudam. Ver risco 6.7 sobre os 12 Talentos de +1%.

### 1.5 Equipamento

Fórmula do núcleo: `Núcleo(slot, n) = ceil(Núcleo60_novo × G(n))`, por linha.

| Slot | Núcleo Nv.60 hoje (`road.py:1859`) | Núcleo Nv.60 novo |
|---|---|---|
| Principal | ATQ 25 | **ATQ 16** |
| Secundária | ATQ 7, DEF 5 | **ATQ 6, DEF 4** |
| Duas Mãos (2H) | ATQ 35 | **ATQ 24** |
| Cabeça | HP 45, DEF 6 | **HP 32, DEF 4** |
| Torso | HP 95, DEF 12 | **HP 64, DEF 8** |
| Mãos | ATQ 10, DEF 5 | **ATQ 6, DEF 4** |
| Pés | HP 60, AGI 8 | **HP 32, AGI 6** |
| Acessório | HP 50, ATQ 7, AGI 4 | **HP 32, ATQ 6, AGI 4** |
| Artefato | HP 55, ATQ 7, DEF 5, AGI 4 | **HP 32, ATQ 6, DEF 4, AGI 4** |
| Escudo (`road.py:1856`) | HP 25, DEF 10 | **HP 16, DEF 6** |

Escolha de projeto: o equipamento fica um pouco **mais forte em proporção** que hoje (o kit soma ~20% do HP e do ATQ, contra ~8% hoje). No estilo Souls, trocar de arma precisa ser sentido. Os valores do Nv.60 são múltiplos de 16 sempre que possível, para o Nv.1 dar número inteiro sem ceil.

**Secundárias (raridade):** a fórmula atual continua (`road.py:1964-1975`), só mudam as escalas de atributo plano em `SECONDARY_SCALE` (`equipment_modifications.py:190-194`): HP 8,5 → **5,5**; ATQ 1,35 → **0,86**; DEF 2,30 → **1,5**; AGI 3,00 → **2,25**. PER, CRIT, Esquiva e Bloqueio são pontos percentuais e **não mudam**. Arredondamento das secundárias planas: ceil.

**Aprimoramento (+1 a +10):** os multiplicadores `ENHANCEMENT_MULTIPLIERS` (`equipment_stats.py:77-80`, de ×1,02 a ×1,25) não mudam, mas o ceil passa a valer sobre o total da peça.

**Classe de Armadura (Esquiva/Bloqueio por peça):** não muda (são pontos percentuais).

### 1.6 Criaturas

Fórmula: `Criatura(n) = ceil(K(n) × Categoria × Arquétipo × Variante × escala de grupo/dificuldade)`, com `K(n) = (640, 120, 80, 80) × G(n)`.

Arquétipos (`road.py:328-335`) e Variantes (`road.py:1758-1764`) **não mudam**. Mudam os multiplicadores de categoria (`road.py:322-327`):

| Categoria | Hoje (HP/ATQ/DEF/AGI) | Novo (PROPOSTA) |
|---|---|---|
| Comum | 0,70 / 0,82 / 0,90 / 0,95 | **1,00 / 1,75 / 0,90 / 0,95** |
| Incomum | 0,85 / 0,90 / 0,95 / 1,00 | **1,10 / 1,75 / 0,95 / 1,00** |
| Elite | 1,50 / 1,05 / 1,05 / 1,02 | **1,50 / 1,50 / 1,05 / 1,02** |
| Chefe | 2,20 / 1,10 / 1,10 / 1,00 | **2,00 / 1,50 / 1,10 / 1,00** |

Por que o ATQ da Comum sobe tanto: hoje o personagem aguenta 12 a 15 golpes de uma Comum e mata em 7. No estilo Souls pedido, a Comum precisa ameaçar: com ATQ ×1,75 o personagem aguenta **~7 golpes** e mata em **~7**. Quem só aperta "Atacar" passa a perder às vezes (seção 3).

### 1.7 Dano, DEF e crítico

- **Redução por DEF:** `Redução = DEF / (DEF + 120 × G(nível do atacante))`. Hoje: `DEF / (DEF + 100 + 5 × nível)` (`combat_math.py:315-318`). A constante nova é **proporcional à curva** (vale 7,5 no Nv.1 e 120 no Nv.60). Com isso a DEF reduz sempre na mesma faixa: Comum ~38–40%, personagem ~44% (Nv.30 e Nv.60; 52% no Nv.1 por causa do ceil das peças).
- **Dano direto:** `ceil(ATQ × coeficiente × [1,5 se crítico] × (1 − Redução) × (1 − mitigação ativa))`, mínimo 1. Hoje é `floor` (`combat_math.py:344`).
- **DoT (Veneno, Queimadura…):** mesma conta com 50% da DEF e ceil (hoje `floor`, `combat_math.py:363`).
- **Crítico:** chance base 5 p.p. e dano ×1,5 **não mudam**. Penetração, Esquiva, Bloqueio e tetos de PvP **não mudam** (são pontos percentuais, não dependem da escala).
- **Defender:** 45% de redução, **não muda**.
- **Poção de Cura:** 22% do HP máximo, com ceil (hoje `floor`, `combat.py:6956`).

### 1.8 Vigor

A fórmula atual (`vigor.py:21-36`) usa o HP e a AGI da Classe. Com a escala nova, o Vigor máximo do Nv.1 cairia de ~32 para **8**. Isso mudaria uma decisão do autor (2026-11-30) sem ele pedir.

**Proposta:** desacoplar. O Vigor máximo continua **exatamente o de hoje**, calculado com a tabela de Classe antiga congelada dentro de `vigor.py` (com nome próprio, por exemplo `VIGOR_CLASS_60` e `VIGOR_GROWTH_BASE = 4`). Valores de hoje, que ficam iguais:

| Classe | Nv.1 | Nv.10 | Nv.30 | Nv.60 |
|---|---|---|---|---|
| Sentinela | 34 | 42 | 67 | 135 |
| Errante | 32 | 40 | 63 | 128 |
| Tecelão | 31 | 38 | 61 | 123 |

Única mudança: `ROUND_HALF_UP` vira ceil (pode subir 1 ponto em alguns níveis).

### 1.9 XP

- **XP para subir do nível n:** `XP(n) = ceil_10(100 + 15n)` (ceil para o múltiplo de 10 de cima). Hoje: `round_100(4000 + 750n + 43n²)` (`progression.py:14-17`).
- **XP por criatura:** `ceil(XP(n) / (20 × H(n)) × Categoria × FatorNível × Vigor × Legado × …)`. Os fatores (Comum 1,00; Incomum 1,35; Elite 2,75; Chefe 6,00; diferença de nível; Vigor ×0,5; Legado; Powerlevel) **não mudam**. Some o `round_10` (`road.py:3701`), que com números pequenos distorce até 40%.
- **Ritmo preservado:** como a XP da criatura é derivada de XP(n), a quantidade de criaturas por nível segue a mesma lógica de hoje (20 × H(n)). Total do Nv.1 ao Nv.60: **32.600 XP** (hoje 4.582.500).

| Nv. | 1 | 5 | 10 | 20 | 30 | 40 | 50 | 59 |
|---|---|---|---|---|---|---|---|---|
| XP para subir (hoje) | 4.800 | 8.800 | 15.800 | 36.200 | 65.200 | 102.800 | 149.000 | 197.900 |
| XP para subir (novo) | **120** | **180** | **250** | **400** | **550** | **700** | **850** | **990** |
| XP por Comum | 6 | 7 | 7 | 8 | 8 | 8 | 8 | 8 |
| XP por Incomum | 9 | 9 | 10 | 10 | 10 | 11 | 11 | 11 |
| XP por Elite | 17 | 18 | 19 | 20 | 21 | 21 | 21 | 21 |
| XP por Chefe | 36 | 40 | 41 | 44 | 45 | 45 | 46 | 46 |
| Comuns para subir | 20 | 26 | 36 | 50 | 69 | 88 | 107 | 124 |

**Penalidade de morte (a ser especificada pelo game-designer):** com esta curva, perder "o XP do nível atual" custa no máximo 990 XP, que é sempre **menos de um nível** e nunca derruba o nível. Em número de lutas, a perda vai de até 20 Comuns (Nv.1) a até ~124 (Nv.59). Como a curva é linear e pequena, o número exibido ("você perdeu 340 XP") fica fácil de ler e recuperar. Ponto de atenção para o game-designer: no Nv.50+, perder 100+ lutas de progresso numa morte com 37% de chance só no ataque básico é duro; a recuperação estilo Souls (voltar e pegar o XP de volta) é o que torna isso aceitável.

**Outras fontes de XP que acompanham sozinhas** (já são frações de XP(n)): XP fixa de Missão por percentual (`application/road.py:7983`), Descoberta de 2,5% (`tdo_explore.py:26`), Expedição, Juramento. Sobre a Masmorra, ver tabela da seção 4.

### 1.10 Coroas

- **Unidade:** `C(n) = 10 + 1,5n`, **exato, sem arredondar**. Hoje: `round_10(100 + 15n)` (`economy.py:13-15`). Vale 11,5 no Nv.1 e 100 no Nv.60 (hoje 120 e 1.000: a economia pessoal fica **÷10**).
- **Todo valor derivado:** `ceil(fator × C(n))`, um ceil só.
- **Coroas por criatura** (fatores não mudam: Comum 0,05; Incomum 0,08; Elite 0,25; Chefe 0,60):

| Nv. | 1 | 5 | 10 | 20 | 30 | 40 | 50 | 60 |
|---|---|---|---|---|---|---|---|---|
| C(n) | 11,5 | 17,5 | 25 | 40 | 55 | 70 | 85 | 100 |
| Comum | 1 | 1 | 2 | 2 | 3 | 4 | 5 | 5 |
| Incomum | 1 | 2 | 2 | 4 | 5 | 6 | 7 | 8 |
| Elite | 3 | 5 | 7 | 10 | 14 | 18 | 22 | 25 |
| Chefe | 7 | 11 | 15 | 24 | 33 | 42 | 51 | 60 |

Distorção do ceil com números pequenos: a Comum paga 1 Coroa no Nv.1 (o exato seria 0,575) e 2 no Nv.10 (exato 1,25). É no máximo **+1 Coroa por luta**, e só pesa nos primeiros níveis. Hoje o `round_10` faz pior: paga 10 onde o exato é 6.

### 1.11 Custos e recompensas (todos ceil)

| Item | Fórmula nova | Nv.1 | Nv.30 | Nv.60 |
|---|---|---|---|---|
| Troca de Caminho | ceil(1,5 × C) | 18 | 83 | 150 |
| Respec de Talentos (e de Doutrinas, `doctrines.py:771/943`) | ceil(2 × C) | 23 | 110 | 200 |
| Reroll de secundária | ceil(0,50…2,00 × C(nível do item)) | 6–23 | 28–110 | 50–200 |
| Trocar Ofício / inverter | ceil(1,00 / 0,50 × C) | 12 / 6 | 55 / 28 | 100 / 50 |
| Taxa de Receita de Ofício | ceil(C(nível do item) × SW × fator de raridade) | — | — | — |
| Aprimoramento | ceil(Base[Grau] × SW/10 × raridade × passo), Base = **3, 6, 10, 16, 24, 34** (hoje 30…340) | Principal Comum +1: 6 | — | 2H Mítico +10 Grau VI: **564** |
| Expedição / Juramento / Flagelo / Evento Mundial / Promoções | ceil(fator × C) (fatores atuais) | — | — | — |
| Salão de Guerra (Guilda) | ceil(0,10 × C(30) × nível da Obra) = 6/11/17/22/28 | — | — | — |
| Bônus PvPvE (`pvpve.py:931`) | ceil(0,05 × C) | 1 | 3 | 5 |
| Taxa do Mercado | ceil(5% do total vendido), mínimo 1 | — | — | — |

Custos fixos (não dependem do nível). Regra: ÷10, com teto de ~1.000 no que passaria muito disso.

| Custo | Hoje | Novo (PROPOSTA) | Observação |
|---|---|---|---|
| Armadura Veste / Leve / Média / Pesada | 500 / 1.000 / 4.000 / 10.000 | **50 / 100 / 400 / 1.000** | Pesada = item mais caro (~1.000) |
| Proficiência de Arma 2ª / 3ª / 4ª / 5ª / 6ª+ | 1.000 / 2.500 / 5.000 / 10.000 / 20.000 | **100 / 250 / 500 / 750 / 1.000** | ÷10 daria 2.000 na 6ª; ver pergunta 7.4 |
| Renomear personagem | 2.500 | **250** | |
| Respec de Marcas de Legado | 5.000 | **500** | |
| Legado II / III / IV / V | 10.000 / 20.000 / 40.000 / 80.000 | **125 / 250 / 500 / 1.000** | mantém o "dobra a cada Legado"; ver pergunta 7.3 |
| Fundar Guilda | 5.000 (pendente na fonte) | **500** | ver pergunta 7.2 |
| Renomear Guilda | 15.000 | **1.000** | ÷10 daria 1.500 |
| Obras de Guilda Nv.1–5 | 20.000 / 35.000 / 60.000 / 100.000 / 160.000 | **200 / 350 / 600 / 1.000 / 1.600** | economia da Tesouraria ÷100; ver pergunta 7.5 |
| Tesouraria por Expedição | 1.500 / 3.000 / 5.000 | **15 / 30 / 50** | ÷100, junto com as Obras |
| Tesouraria por Juramento | 2.000 / 4.000 / 7.000 / 10.000 | **20 / 40 / 70 / 100** | ÷100, junto com as Obras |
| Preço mínimo no Mercado | 1 | 1 | não muda |
| Viagem / Deslocamento | sem custo | sem custo | `SOURCE_AUTHORITY.md` linha 388 |

### 1.12 Ofícios (PXP)

| Regra | Hoje | Novo |
|---|---|---|
| PXP para subir o Ofício (`professions.py:1496-1500`) | round_10(100 + 20n + 5n²): 120 / 800 / 2.500 (Nv.1/10/20) | **ceil(10 + 2n + 0,5n²): 13 / 80 / 250** |
| PXP por Receita (`professions.py:1524-1525`) | (80 + 20L) × mult / 100 | **ceil((8 + 2L) × mult / 100)** |

O ritmo (Receitas por nível de Ofício) fica igual; só o número fica ÷10.

---

## 2. Tabelas por nível (PROPOSTA)

### 2.1 Personagem por Classe — HP / ATQ / DEF / AGI

Com o kit inicial do nível (arma da Classe + 4 peças de armadura Comum +0, regra do kit de 2026-12-01), raça neutra, sem Caminho e sem Talento. Entre parênteses, a Classe pura (sem equipamento).

| Classe | Nv.1 | Nv.5 | Nv.10 | Nv.20 | Nv.30 | Nv.40 | Nv.50 | Nv.60 |
|---|---|---|---|---|---|---|---|---|
| Sentinela | 52/9/9/6 (44/7/6/5) | 64/12/10/7 | 82/14/12/8 | 127/21/18/13 | 203/33/26/20 | 325/53/43/32 | 520/84/68/50 | 826/131/105/79 (698/109/89/73) |
| Errante | **47/10/8/7** (39/8/5/6) | 58/13/9/8 | 74/16/11/10 | 114/24/16/15 | 182/37/23/24 | 292/60/39/37 | 467/94/61/59 | **742/148/93/93** (614/126/77/87) |
| Vigia | 48/11/8/7 (40/8/5/6) | 59/13/9/8 | 75/16/11/10 | 116/25/17/14 | 186/39/24/23 | 297/62/39/37 | 475/99/62/58 | 755/155/95/91 (627/125/79/85) |
| Tecelão | 46/12/8/6 (38/9/5/5) | 57/13/9/7 | 73/17/11/9 | 112/25/16/14 | 179/40/23/22 | 287/64/38/34 | 459/102/59/54 | 729/160/91/85 (601/130/75/79) |
| Oráculo | 48/10/8/7 (40/8/5/6) | 60/12/10/8 | 76/15/11/9 | 118/23/17/14 | 189/36/24/23 | 302/57/40/36 | 483/90/63/56 | 767/141/96/88 (639/119/80/82) |
| Luminar | 50/10/9/6 (42/8/6/5) | 62/12/10/7 | 79/14/12/9 | 122/22/17/13 | 195/34/25/21 | 312/55/41/33 | 499/87/65/52 | 793/136/100/82 (665/114/84/76) |

Leitura: HP do Errante vai de 47 para 742 (×16); ATQ de 10 para 148. Hoje vai de 618 para 2.470 (×4).
Nota: os valores do Nv.1 a Nv.20 já incluem o +1 de DEF por peça causado pelo ceil (regra 1.1, item 3).

### 2.2 Criaturas por categoria (arquétipo Equilibrado) — HP / ATQ / DEF / AGI

| Categoria | Nv.1 | Nv.5 | Nv.10 | Nv.20 | Nv.30 | Nv.40 | Nv.50 | Nv.60 |
|---|---|---|---|---|---|---|---|---|
| Comum | **40/14/5/5** | 49/16/6/6 | 62/21/7/8 | 98/33/11/12 | 157/52/18/19 | 251/83/29/30 | 401/132/46/48 | **640/210/72/76** |
| Incomum | 44/14/5/5 | 54/16/6/7 | 68/21/8/8 | 108/33/12/13 | 172/52/19/20 | 276/83/30/32 | 441/132/48/51 | 704/210/76/80 |
| Elite | 60/12/6/6 | 73/14/7/7 | 92/18/9/8 | 147/28/13/13 | 235/44/21/20 | 376/71/33/32 | 601/113/53/52 | 960/180/84/82 |
| Chefe | 80/12/6/5 | 97/14/7/7 | 123/18/9/8 | 196/28/14/13 | 313/44/22/20 | 501/71/35/32 | 801/113/56/51 | **1.280**/180/88/80 |

Hoje, para comparar: Comum Equilibrada Nv.1 = 451/83/66/72 e Nv.60 = 1.805/332/265/289.

Por que a Elite e o Chefe têm ATQ menor que a Comum: o perigo deles vem do **kit de ações** (golpes preparados de 1,6× ou mais, sangramento, veneno, barreira, cura). Na simulação, com o ATQ igual ao da Comum, eles matavam quase 100% mesmo de quem usa os recursos. Os multiplicadores acima foram escolhidos pelo resultado da simulação (seção 3), não pela conta isolada.

### 2.3 Equipamento por raridade

O núcleo é igual em todas as raridades; a raridade muda o **número de secundárias** (Comum 0, Raro 1, Épico 2, Lendário 3, Mítico 4). Abaixo, o núcleo e o valor de **uma** secundária plana típica.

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

Observação: com números pequenos, uma secundária plana de Raro e de Mítico vale quase o mesmo (+1 a +2). Isso já é assim hoje (o orçamento da raridade é dividido entre as secundárias); a raridade alta se diferencia por ter **mais** secundárias, inclusive as de ponto percentual (CRIT, PER, Esquiva, Bloqueio), que não sofrem com o arredondamento.

---

## 3. Simulação do combate-alvo

### 3.1 Como foi simulado

- Usei o **motor real** do jogo (`create_road_combat`, `start_combat`, `act`, `use_heal_consumable` de `domain/road.py` e `domain/combat.py`), com crítico, Esquiva, Bloqueio, ciclo de ações e efeitos das criaturas como estão no código.
- Troquei só as fórmulas desta proposta (curva, Classe, K, categorias, DEF, ceil), por um script fora do repositório. Nada em `src/`, `tests/` ou `alembic/` foi alterado.
- Personagem: Classe com o kit do nível (arma da Classe, 4 peças da classe de armadura da Classe, Comum +0) e 3 Poções de Cura (o kit inicial dá 3). Raça neutra.
- Criaturas: as criaturas reais da Região de cada nível (Nv.1 e 10: Terras do Ocaso; Nv.30: Nareth; Nv.60: Confins), no **mesmo nível** do personagem. 20 combates por par Classe × criatura.
- Dois jeitos de jogar:
  - **Só ataque básico:** aperta "Atacar" todo turno.
  - **Usando os recursos:** usa a Arte sempre que ela está pronta; bebe poção com HP ≤ 45% (até 3); defende com HP ≤ 30% quando não há Arte pronta. É uma estratégia simples; um jogador atento (que defende no golpe preparado) vai melhor.
- Hoje (escala atual), com essa mesma simulação, a taxa de morte contra a Comum só no ataque básico é **0%** em todos os níveis.

### 3.2 Golpes para matar e para morrer (Errante, criatura Equilibrada do mesmo nível, sem crítico)

Formato: dano do Errante por golpe / golpes para matar × dano sofrido por golpe / golpes para morrer.

| Nv. | Comum | Incomum | Elite | Chefe |
|---|---|---|---|---|
| 1 | 6/7 × 7/7 | 6/8 × 7/7 | 6/10 × 6/8 | 6/14 × 6/8 |
| 5 | 8/7 × 9/7 | 8/7 × 9/7 | 8/10 × 8/8 | 8/13 × 8/8 |
| 10 | 10/7 × 11/7 | 10/7 × 11/7 | 9/11 × 10/8 | 9/14 × 10/8 |
| 20 | 15/7 × 18/7 | 15/8 × 18/7 | 15/10 × 15/8 | 14/14 × 15/8 |
| 30 | 23/7 × 30/7 | 23/8 × 30/7 | 22/11 × 25/8 | 22/15 × 25/8 |
| 40 | 38/7 × 46/7 | 37/8 × 46/7 | 36/11 × 39/8 | 35/15 × 39/8 |
| 50 | 59/7 × 73/7 | 58/8 × 73/7 | 56/11 × 63/8 | 54/15 × 63/8 |
| 60 | 93/7 × 119/7 | 91/8 × 119/7 | 88/11 × 102/8 | 86/15 × 102/8 |

Exemplo do Nv.1 contra a Comum: o Errante tira 6 por golpe e precisa de 7 golpes (HP 40); a Comum tira 7 por golpe e precisa de 7 golpes (HP 47). Como o personagem ataca primeiro, ele vence "no limite" se nada der errado; um crítico da criatura ou um golpe forte do kit dela vira a luta. Hoje: 7 golpes para matar e 15 para morrer.

Outras Classes contra a Comum (Nv.1 / Nv.30 / Nv.60): Sentinela 7×8 / 8×8 / 8×8; Tecelão 5×7 / 7×6 / 7×7 (golpes para matar × golpes para morrer).

Redução por DEF com a constante proporcional: Comum 40% (Nv.1), 38% (Nv.30), 38% (Nv.60); Errante 52% (Nv.1, por causa do ceil das peças), 44% (Nv.30 e Nv.60).

### 3.3 Taxa de morte estimada

Média das 6 Classes contra as criaturas reais da Região, no mesmo nível. 20 lutas por par Classe × criatura (cerca de 600 a 1.000 lutas por célula).

| Categoria (multiplicador) | Jeito de jogar | Nv.1 | Nv.10 | Nv.30 | Nv.60 | Média |
|---|---|---|---|---|---|---|
| Comum (1,00/1,75) | só ataque básico | 23% | 31% | 38% | 56% | **37%** |
| Comum | usando os recursos | 0% | 0% | 15% | 23% | **9%** |
| Incomum (1,10/1,75) | só ataque básico | 20% | 39% | 90% | 99% | **62%** |
| Incomum | usando os recursos | 2% | 11% | 49% | 69% | **33%** |
| Elite (1,50/1,50) | só ataque básico | 73% | 90% | 98% | 89% | **88%** |
| Elite | usando os recursos | 6% | 23% | 79% | 65% | **43%** |
| Chefe (2,00/1,50) | só ataque básico | 98% | 100% | 100% | 100%* | **~99%** |
| Chefe | usando os recursos | 44% | 73% | 92% | 88%* | **~74%** |

\* O Regente Fraturado (Chefe Nv.60) não ataca quando é montado como combate de Caçada comum (o kit dele depende da montagem de campanha). Ele foi tirado da média do Nv.60.

Errante sozinho contra a Comum, só ataque básico: 46% (Nv.1), 34% (Nv.10), 30% (Nv.30), 43% (Nv.60). Usando os recursos: 0%, 0%, 18%, 26%. Poções gastas em média: 2,1 por luta contra a Comum, 2,9 contra a Elite (das 3 do kit).

Para comparar outras opções testadas (Comum, só ataque básico): ATQ ×1,60 → 20%; ATQ ×1,70 com HP ×1,05 → 38%; ATQ ×1,75 → 37% (escolhida). Elite ×2,00/×1,85 → 100% de morte mesmo usando os recursos (rejeitada). Chefe ×1,80/×1,40 → 29% usando os recursos (mais fácil que a Elite, rejeitada); ×2,20/×1,60 → 87%.

### 3.4 Leitura

1. **Comum:** bate o alvo do autor. Só no ataque básico o jogador morre **~1 em 3** (37%). Usando Arte e poção, vence quase sempre nos primeiros níveis; no Nv.30+ ainda morre ~1 em 6, porque as Comuns de Nareth e dos Confins têm kits mais fortes (pendência 4).
2. **Elite:** só no ataque básico mata **~9 em 10**. Usando os recursos, a estratégia simples ainda morre ~4 em 10 (bem menos no começo, bem mais em Nareth). Um jogador que defende no golpe preparado deve ir melhor do que a simulação.
3. **Chefe:** só no ataque básico é morte certa. A estratégia simples (Arte quando pronta, poção com 45%) **perde ~3 em 4**: é o "exige combos certos". Não deu para simular o combo ideal de cada Chefe; isso precisa de teste manual por Chefe na pendência 4.
4. **Variação entre níveis:** a taxa sobe com o nível (23% no Nv.1 → 56% no Nv.60 na Comum). Dois motivos: o ceil das peças deixa o começo um pouco mais fácil (+2 de DEF), e as criaturas do fim do jogo têm kits mais fortes. Se o autor quiser a mesma taxa em todos os níveis, o ajuste certo é por criatura (pendência 4), não por categoria.
5. **Limite da simulação:** a estratégia "usando os recursos" é simples e não usa Defender no momento certo nem Artes extras de Caminho/Talentos. Na mão de um jogador atento, as taxas com recursos devem ser menores.

---

## 4. Antes → depois (para o programmer implementar depois)

Todos os caminhos são relativos a `src/asterion/`.

### 4.1 Combate e atributos

| Arquivo:linha | Antes | Depois (PROPOSTA) |
|---|---|---|
| `domain/combat_math.py:20-27` `CLASS_60` | Sentinela 2808/368/324/276 … | Tabela 1.4 (Sentinela 698/109/89/73 …) |
| `domain/combat_math.py:77-82` `growth` | `4 ** ((n-60)/59)` | `16 ** ((n-60)/59)` |
| `domain/combat_math.py:85-93` `class_stats` | `round_half_up` por atributo | sem arredondar (exato); ceil só em `finalize_primary_stats` |
| `domain/combat_math.py:123-139` `finalize_primary_stats` | `ROUND_HALF_UP` | ceil (com corte em 9 casas) |
| `domain/combat_math.py:259-273` `neutral_stats` | 7735/3, 1216/3, 294,5, 304 | 640, 120, 80, 80 |
| `domain/combat_math.py:276-289` `enemy_stats` | `ROUND_HALF_UP` | ceil, recebendo também os fatores de grupo/dificuldade |
| `domain/combat_math.py:315-318` `defense_reduction` | `DEF/(DEF+100+5×nível)` | `DEF/(DEF+120×G(nível))` |
| `domain/combat_math.py:344` `direct_damage` | `ROUND_FLOOR` | ceil |
| `domain/combat_math.py:363` `dot_damage` | `ROUND_FLOOR` | ceil |
| `domain/combat_math.py:66-75` | `CURRENT_COMBAT_RULESET = "gdd-1.4.9-baseline-1.0"` | ruleset novo (ex.: `"baseline-2.0"`) |
| `domain/combat.py:6956` cura da poção | `ROUND_FLOOR` | ceil |
| `domain/combat.py` demais `ROUND_FLOOR` (33 ocorrências, ex.: 552, 1328, 2597, 2784, 2804) | floor | ceil (revisar uma a uma) |
| `domain/combat.py:1159`, `:6519` HP de revive | sem arredondar | ceil |
| `domain/road.py:322-327` `CATEGORY` | tabela de hoje | tabela 1.6 |
| `domain/road.py:4356-4366` `_apply_stat_multipliers` | multiplica sem arredondar | remover; fatores entram em `enemy_stats` antes do ceil |
| `domain/road.py:1859` `CORE60` | tabela de hoje | tabela 1.5 |
| `domain/road.py:1856` `TEMPLATE_CORE60` (Escudo) | HP 25, DEF 10 | HP 16, DEF 6 |
| `domain/road.py:1958` núcleo do item | `ROUND_HALF_UP` | ceil |
| `domain/road.py:1974` secundária plana | `ROUND_HALF_UP` | ceil |
| `domain/equipment_modifications.py:190-194` `SECONDARY_SCALE` | HP 8,5; ATQ 1,35; DEF 2,30; AGI 3,00 | HP 5,5; ATQ 0,86; DEF 1,5; AGI 2,25 (PER/CRIT/Esquiva/Bloqueio iguais) |
| `domain/vigor.py:21-36` | usa `class_stats` | tabela antiga congelada em `vigor.py`; ceil |

### 4.2 XP

| Arquivo:linha | Antes | Depois (PROPOSTA) |
|---|---|---|
| `application/progression.py:14-17` `level_xp` | `round_100(4000+750n+43n²)` | `ceil_10(100+15n)` |
| `domain/road.py:3668-3701` `enemy_xp` | curva própria e `round_10` | usar `level_xp`; ceil inteiro, sem `round_10` |
| `domain/dungeons.py:146-147` | cópia própria da curva antiga | usar `level_xp` |
| `domain/prologue.py:27-28` | `REWARD_XP = 320`; `LEVEL_TWO_XP = 4800` | **8**; **120** |
| `bot/prologue_ui.py:38` | "320 XP", "3 Coroas" | "8 XP", "1 Coroa" |
| `application/dungeons.py` (6 blocos `completion_xp_by_difficulty`/`first_clear_xp_by_difficulty`, ex.: 615-623) | ex.: Pedreira 12.590 / 15.430 / 24.240 | ceil(valor × XPnovo(n)/XPantigo(n)), n = nível da Masmorra; Pedreira (Nv.47): **76 / 94 / 147** e 1ª vez **122 / 150 / 235** |
| `application/bestiary.py:596-650` `configured_xp` | 474, 1.086, 1.956, 6.114 | mesma conversão |
| `domain/contracts_config.py:63-88` `REWARD_PROFILES` | XP 1.080–38.525; Coroas 27–215 | ver 4.4 |
| `domain/professions.py:1496-1500`, `:1524-1525` | PXP de hoje | tabela 1.12 |

### 4.3 Coroas e custos

| Arquivo:linha | Antes | Depois (PROPOSTA) |
|---|---|---|
| `domain/economy.py:8-15` `round_10`, `crowns_per_level` | `round_10(100+15n)` | `10 + 1,5n` exato (Decimal); helper `ceil_crowns(fator, n)` |
| `domain/economy.py:18-19` Troca de Caminho | `round_10(1,5×C)` | `ceil(1,5×C)` |
| `domain/road.py:3730-3738` `crowns` | `round_10((100+15n)×fator)` | `ceil(C(n)×fator)` |
| `application/talents.py:90`, `:184`; `application/doctrines.py:771`, `:943` | `2 × round_10(C)` | `ceil(2×C)` |
| `domain/equipment_modifications.py:42` `ENHANCEMENT_BASE` | 30, 60, 100, 160, 240, 340 | 3, 6, 10, 16, 24, 34 |
| `domain/equipment_modifications.py:243`, `:362` | `round_10` | ceil |
| `domain/professions.py:1546`, `:1591` | `round_10` | ceil |
| `domain/expeditions.py:385`, `domain/oaths.py:499`, `domain/flagelos.py:601`, `domain/world_events.py:366`, `domain/engagement.py:221`, `application/pvpve.py:931` | `round_10(fator×C)` | `ceil(fator×C)` |
| `domain/guild_works.py:31` `WAR_HALL_BATTLE_CROWNS` | 0, 55, 110, 165, 220, 275 | 0, 6, 11, 17, 22, 28 |
| `domain/armor_proficiency.py:38-41` | 500 / 1.000 / 4.000 / 10.000 | 50 / 100 / 400 / 1.000 |
| `domain/weapon_proficiency.py:289-290` | 1.000 / 2.500 / 5.000 / 10.000 / 20.000 | 100 / 250 / 500 / 750 / 1.000 |
| `domain/legacy.py:19-25` | 0 / 10.000 / 20.000 / 40.000 / 80.000 | 0 / 125 / 250 / 500 / 1.000 |
| `domain/legacy_marks.py:30` | 5.000 | 500 |
| `application/account.py:40` | 2.500 | 250 |
| `domain/guilds.py:32` | 5.000 | 500 (pergunta 7.2) |
| `domain/guilds.py:137` | 20.000 … 160.000 | 200 / 350 / 600 / 1.000 / 1.600 (pergunta 7.5) |
| `domain/guilds.py:148` | 15.000 | 1.000 |
| `domain/expeditions.py:68-72` `TREASURY_BY_RESULT` | 0 / 1.500 / 3.000 / 5.000 | 0 / 15 / 30 / 50 |
| `domain/oaths.py:51` `TREASURY_BY_TIER` | 2.000 / 4.000 / 7.000 / 10.000 | 20 / 40 / 70 / 100 |
| `domain/market.py:78-84` `cumulative_fee` | `floor(total × 5%)` | `ceil(total × 5%)` |
| `application/prologue.py:51`, `:55` | Bolsa 18; vitória 3 | 2; 1 |
| `domain/chronicle.py:536-555` (Crônica pausada) | 250 … 900 Coroas | ceil(÷10): 25 … 90 |
| `domain/engagement.py:60-66` | 100 / 150 / 250 | 10 / 15 / 25 |
| `application/dungeons.py` `crowns_by_difficulty` (ex.: 625-629) | ex.: 650 / 970 / 1.800 | ceil(÷10): 65 / 97 / 180 |

### 4.4 Contratos (`domain/contracts_config.py:63-88`)

Regra: manter a proporção de hoje com a curva nova, `ceil(valor × XPnovo(n)/XPantigo(n))` e `ceil(valor × Cnovo(n)/Cantigo(n))`, com n = nível de topo da Região (10, 20, 30, 40, 50, 59).

| Região | Caça (XP / Coroas) | Coleta | Entrega | Investigação |
|---|---|---|---|---|
| R1 | 19 / 3 | 18 / 3 | 19 / 3 | 18 / 3 |
| R2 | 49 / 7 | 44 / 6 | 46 / 7 | 44 / 6 |
| R3 | 82 / 11 | 74 / 10 | 78 / 10 | 74 / 10 |
| R4 | 117 / 14 | 106 / 13 | 111 / 14 | 106 / 13 |
| R5 | 153 / 18 | 138 / 17 | 145 / 18 | 138 / 17 |
| R6 | 193 / 22 | 174 / 20 | 184 / 21 | 174 / 20 |

Materiais dos Contratos não mudam. Missões principais e secundárias foram removidas (2026-12-02); quando forem refeitas, a proposta é pagarem por fração de XP(n) e de C(n), como a Missão percentual já faz.

### 4.5 Números absolutos em conteúdo que precisam de nova medição

| Onde | O quê | Proposta |
|---|---|---|
| `domain/flagelos.py:174-380` (6 `FlageloDefinition`) | HP/ATQ/DEF/AGI absolutos (ex.: Varkhenn Nv.10: HP 35.060, ATQ 138, DEF 100, AGI 94) | refazer pela proporção com a Comum do mesmo nível (hoje Varkhenn = 63× o HP da Comum Nv.10 → ~3.900 HP na escala nova). Remedir com `docs/balance/FLAGELOS_BALANCEAMENTO_V1.md` |
| Crônica I (pausada), Arena, Salas PvP | medidos no motor atual | remedir quando forem retomados |
| `tdo_explore.py:26`, Missão percentual | já são % de XP(n) | nada |

---

## 5. Banco de dados e migration

### 5.1 Personagens e itens existentes — DECIDIDO pelo autor

**Decisão (2026-12-04):** haverá **migration** que recalcula personagens e itens atuais para a escala nova, para os testadores já sentirem a diferença. O Beta será zerado depois.

O que a migration precisa fazer (proposta técnica para o programmer):

1. **Janela de manutenção.** Bot parado durante a migration.
2. **Combates abertos:** encerrar todos sem recompensa e sem penalidade (inclui Masmorras em andamento, Juramentos, Expedições, Flagelos e Eventos ativos). Motivo: um combate guarda os atributos do momento em que começou; misturar escalas quebraria a conta.
3. **HP:** `HP máximo` recalculado com a escala nova. `HP atual = ceil(HP atual antigo / HP máximo antigo × HP máximo novo)` (mantém a porcentagem).
4. **XP dentro do nível:** `ceil(XP atual × XPnovo(n) / XPantigo(n))` (mantém a porcentagem do nível). O nível não muda.
5. **Coroas na carteira:** `ceil(Coroas / 10)`. **Tesouraria das Guildas:** `ceil(valor / 100)` (se a pergunta 7.5 for aprovada como está).
6. **Itens:** recalcular `core` pelo `CORE60` novo e pelo `item_level`; secundárias planas por `ceil(valor antigo × fator novo/antigo do SECONDARY_SCALE × …)` ou, mais simples, recalcular pela fórmula com a mesma semente. Secundárias de ponto percentual, Runas, Encantamentos, aprimoramento e Classe de Armadura **não mudam**.
7. **Mercado:** anúncios abertos com preço `ceil(preço / 10)`.
8. **PXP de Ofício:** `ceil(PXP atual × novo/antigo)` do nível do Ofício.
9. **Vigor:** não muda (seção 1.8).
10. Gravar o ruleset novo em tudo que for criado depois da migration.

---

## 6. Riscos

| # | Risco | O que fazer |
|---|---|---|
| 6.1 | **Vigor** cairia junto com HP/AGI (Nv.1: 32 → 8). | Desacoplar e manter os valores de hoje (seção 1.8). |
| 6.2 | **DEF:** se a constante continuasse `100 + 5×nível`, com HP/ATQ pequenos a DEF quase não reduziria nada (no Nv.1: DEF 8 contra 105 = 7%). | Constante proporcional `120 × G(n)` (seção 1.7). |
| 6.3 | **Itens gravados no banco** guardam núcleo e secundárias já calculados (`equipment_stats.py:240-300`). | Recalcular na migration (seção 5.1, item 6). |
| 6.4 | **Combates em andamento** guardam os atributos do início. | Encerrar na janela de manutenção + ruleset novo (seção 5.1, item 2). |
| 6.5 | **Diferença de nível nas Terras do Ocaso.** O override TDO item 7 põe a criatura no nível **máximo** do Local. Com +4,8% por nível, a diferença pesa o dobro de hoje. Errante Nv.1 contra Comum Nv.10: mata em **11** golpes e morre em **4** (hoje 11 e 11). Contra Comum Nv.5: 9 e 6. Contra Comum Nv.3: 8 e 6. | Ver pergunta 7.6. |
| 6.6 | **Chefes passam de 1.000 de HP** no fim do jogo (1.280 no Nv.60; seção 2.2). Flagelos (inimigos de grupo) passam bem mais. | Ver pergunta 7.1. |
| 6.7 | **Talentos de +1%** (12 Talentos: Aço Desperto, Carne de Pedra, Fio Afiado, Passo Prudente, Mão Firme, Sobrevivente das Trilhas, Fio Potente, Trama Vital, Visão Cruel, Pressentimento Vital, Luz Incisiva, Vitalidade Solar — `talents.py:398-409`). Com ATQ 10, +1% = 0,1: com o ceil único às vezes o atributo sobe 1, às vezes não sobe nada. Em média está certo, mas o jogador pode escolher o Talento e não ver mudança. Os de +2% DEF e +3% AGI (`talents.py:410-427`) têm o mesmo efeito, mais fraco. | Ver pergunta 7.7. Talentos e Artes em ponto percentual (CRIT, PER, Esquiva) e por coeficiente de ATQ não precisam ser reescalados. Não achei Talento ou Arte com valor absoluto (ex.: "cura 30"); todos usam % do HP, coeficiente de ATQ ou p.p. |
| 6.8 | **Ceil infla valores pequenos.** DoT de 12% sobre ATQ 10 vira 2 em vez de 1,2; XP de criatura muito abaixo do nível (×0,05) dá sempre pelo menos 1; Coroas da Comum no Nv.1 = 1 (exato 0,575). | Aceitável: no máximo +1 por evento. Não abre loop de recurso (1 XP contra 120 por nível). |
| 6.9 | **Taxa do Mercado com preço baixo:** hoje é `floor`; com preços ÷10, vendas pequenas pagariam taxa 0. | Ceil, mínimo 1 Coroa (seção 1.11). |
| 6.10 | **Criaturas com kit próprio forte.** A simulação mostra que, com o mesmo multiplicador de categoria, algumas criaturas (principalmente Incomuns de Nareth e dos Confins) matam bem mais que outras. | É a pendência 4 (criaturas): revisar ações uma a uma depois desta escala. |
| 6.11 | **Testes:** todos os vetores fixos da Baseline v1.0 mudam. | Escala nova = Baseline v2.0; atualizar testes junto. |
| 6.12 | **Ritmo mais letal muda a economia de Poções.** Com a Comum ameaçando, o jogador gasta ~2 poções por luta difícil (simulação). O kit dá 3. | O game-designer precisa definir como o jogador repõe Poções de Cura (Ofício, drop, compra) antes de liberar. |

---

## 7. Perguntas ao autor (cada uma com recomendação)

**7.1 Inimigos acima de 1.000.** Com o ritmo da simulação (Chefe pede ~15 golpes), o HP do Chefe Nv.60 fica em **1.280** (a Elite Nv.60 fica em 960). Flagelos (inimigos de grupo) passam bem mais (~3.900 HP no Nv.10 pela proporção de hoje).
- (a) Aceitar: só Chefes a partir do Nv.55 e os Flagelos passam de 1.000.
- (b) Encolher tudo de novo (personagem Nv.60 com ~400 HP e ~80 ATQ) para o Chefe caber em 1.000.
- (c) Chefe com menos HP e mais mecânica (fases, barreira).
- **Recomendo (a).** O teto de ~1.000 fica valendo para o personagem, XP e Coroas.

**7.2 Custo de fundar Guilda.** O código usa 5.000 (`domain/guilds.py:32`), mas `SOURCE_AUTHORITY.md` (sinc. 2026-11-26) registra esse custo como **pendente**: nenhuma fonte fecha o número.
- (a) 500 (÷10 do código atual).
- (b) 1.000 (igual à Armadura Pesada, o "item mais caro").
- (c) Outro valor.
- **Recomendo (a) 500**: em Coroas por Comum no Nv.30 é o mesmo esforço de hoje.

**7.3 Legado II–V.** ÷10 daria 1.000 / 2.000 / 4.000 / 8.000 (passa do teto).
- (a) 125 / 250 / 500 / 1.000 (mantém "dobra a cada Legado"; fica 8× mais barato em esforço).
- (b) 250 / 500 / 750 / 1.000.
- (c) Aceitar 1.000 / 2.000 / 4.000 / 8.000.
- **Recomendo (a)**, e o Legado continua caro pelo requisito de Nv.60.

**7.4 Proficiências de Arma.** ÷10 daria 2.000 na 6ª+.
- (a) 100 / 250 / 500 / 750 / 1.000.
- (b) 100 / 250 / 500 / 1.000 / 1.000.
- **Recomendo (a).**

**7.5 Economia da Guilda (Obras e Tesouraria).** Hoje as Obras custam 20.000 a 160.000 e a Tesouraria recebe 1.500 a 10.000 por atividade. Não achei doação de Coroas pessoais para a Tesouraria, então ela é uma economia separada.
- (a) ÷100 na Tesouraria e nas Obras (Obras 200 / 350 / 600 / 1.000 / 1.600).
- (b) ÷160 (Obras até 1.000, valores quebrados: 125 / 219 / 375 / 625 / 1.000).
- **Recomendo (a).** Só a Obra Nv.5 passa de 1.000 (1.600).

**7.6 Terras do Ocaso com a curva nova.** O Nv.1 contra criatura Nv.10 morre em 4 golpes.
- (a) Manter o override TDO item 7 (é "Souls": a área é perigosa, volte depois).
- (b) Inimigo no nível do jogador, limitado à faixa do Local (`unlock_level` a `max_level`).
- (c) Baixar os `max_level` das criaturas das Terras do Ocaso (pendência 4).
- **Recomendo (b)** só nas Terras do Ocaso, porque é a Região de entrada; mantém o perigo da diferença de nível nas Regiões seguintes.

**7.7 Talentos de +1%.** (ver risco 6.7)
- (a) Manter +1% (certo na média; às vezes não muda o número na tela).
- (b) Subir para +3% os 12 Talentos de +1% (sempre aparece a partir do Nv.10 mais ou menos).
- **Recomendo (a)** nesta etapa, e revisar no balanceamento de Talentos.

**7.8 O bug D1 das Coroas some com a escala nova?** **Sim.** O D1 era o código calcular `100 + 15n` sem o `round_10` que o GDD manda fazer antes de multiplicar. Na escala nova o C(n) **não é arredondado** (`10 + 1,5n` exato) e cada recompensa tem um ceil só. Não existe mais "arredondar antes ou depois", então a divergência deixa de existir. Pergunta: posso registrar o D1 como **resolvido pela Baseline v2.0** (sem correção separada na v1.0)? **Recomendo sim**, porque corrigir a v1.0 agora seria trabalho jogado fora.

**7.9 Ceil por peça de equipamento.** (regra 1.1, item 3) Cada linha de peça tem ceil próprio; no Nv.1 o kit dá DEF 8 em vez de 6.
- (a) Aceitar (deixa o começo um pouco mais fácil, e some a partir do Nv.20).
- (b) Guardar o valor exato da peça e mostrar só o total (contraria a regra "nada com decimal guardado").
- **Recomendo (a).**

---

## Anexo — Como os números foram gerados

Scripts de análise fora do repositório (pasta temporária da sessão) importaram as funções reais do código (`resolve_combat_stats`, `road_enemy_stats`, `create_road_combat`, `start_combat`, `act`, `use_heal_consumable`, `enemy_xp`, `crowns`, `level_xp`, `max_vigor_for`, `enhancement_crown_cost`, `REWARD_PROFILES`) e substituíram em memória só as funções e constantes desta proposta. Nenhum arquivo de `src/`, `tests/` ou `alembic/` foi alterado.
