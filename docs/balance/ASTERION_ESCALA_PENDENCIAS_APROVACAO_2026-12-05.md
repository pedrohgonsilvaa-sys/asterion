# Asterion — Escala Nv.1→60: conferência com o código e pendências de aprovação (2026-12-05)

- **SUPERADO em 2026-12-05** por `docs/balance/ASTERION_ESCALA_NOVA_v1.0.0_FINAL.md` (Baseline Numérica v2.0). Fica só como histórico.
- Autor da análise: systems-designer
- Base lida (tudo em `origin/main`, commit `a4e0cbf`): `docs/balance/DECISOES_AUTOR_2026-12-04.md`, auditoria v0.1.0, escala nova v0.2.0, spec de penalidade de morte v0.1.0, revisão de Artes/Talentos v0.1.0, `SOURCE_AUTHORITY.md`.
- Estado: **material de análise**. Atualizado em 2026-12-05 com as respostas do autor (itens 1–22, 27, 29, 30 e 31 aprovados). Não é versão final. Nenhum número novo foi criado aqui: todo valor citado vem dos documentos ou do código.

---

## A. A escala v0.2.0 ainda bate com o código do main?

**Sim.** Desde o commit da v0.2.0 (`ffb39cb`) o main recebeu só mudanças de UI, conta, ranking e mapa. Nenhuma fórmula de balanceamento mudou. Os "antes" da seção 4 da v0.2.0 continuam corretos.

### A.1 Curvas atuais (origin/main)

| Curva | Arquivo:linha | Valor hoje |
|---|---|---|
| Atributos de Classe Nv.60 | `src/asterion/domain/combat_math.py:20-27` | Sentinela 2808/368/324/276 … |
| Curva de nível G(n) | `combat_math.py:77-82` | `4 ** ((n-60)/59)` |
| Classe por nível | `combat_math.py:85-93` | `round_half_up` por atributo (linha 90) |
| Fechamento da composição | `combat_math.py:123-139` | `ROUND_HALF_UP` (linha 128) |
| Ruleset | `combat_math.py:67` | `gdd-1.4.9-baseline-1.0` |
| K60 da criatura | `combat_math.py:259-273` | 7735/3, 1216/3, 294,5, 304 |
| Criatura | `combat_math.py:276-289` | `ROUND_HALF_UP` |
| Redução por DEF | `combat_math.py:315-318` | `DEF/(DEF+100+5×nível)` |
| Crítico | `combat_math.py:338` | ×1,5 |
| Dano direto / DoT | `combat_math.py:344` / `:363` | `ROUND_FLOOR`, mínimo 1 |
| Categorias de criatura | `src/asterion/domain/road.py:322-327` | Comum 0,70/0,82/0,90/0,95 … Chefe 2,20/1,10/1,10/1,00 |
| Arquétipos | `road.py:328-335` | sem mudança |
| Núcleo de equipamento | `road.py:1859` (`CORE60`), Escudo `road.py:1856` | Principal ATQ 25 … |
| Núcleo do item / secundária | `road.py:1958` / `road.py:1974` | `ROUND_HALF_UP` |
| Nível do inimigo nas Terras do Ocaso | `road.py:3532-3543` (`hunt_enemy_level`) | `creature.max_level` |
| XP por criatura | `road.py:3668-3700` (`enemy_xp`) | curva própria, `round_10` meio-par |
| XP fixa de Missão Coop | `road.py:3727` (`fixed_quest_xp`) | `ROUND_HALF_UP` |
| Coroas por criatura | `road.py:3730-3738` (`crowns`) | `100+15n` sem `round_10` (bug D1 continua) |
| Multiplicadores sem arredondar (HP 101,4) | `road.py:4356` e `:4482` | continua |
| HP de revive sem arredondar | `src/asterion/domain/combat.py:1159` e `:6519` | continua |
| Poção 22% | `combat.py:6956` | `ROUND_FLOOR`; 33 `ROUND_FLOOR` no arquivo |
| XP para subir | `src/asterion/application/progression.py:14-17` | `round_100(4000+750n+43n²)`, `ROUND_HALF_UP` (D2 continua) |
| Cópia da curva em Masmorra | `src/asterion/domain/dungeons.py:146` | igual |
| Vigor máximo | `src/asterion/domain/vigor.py:28-35` | `class_stats` / 27 + AGI / 9, `ROUND_HALF_UP` |
| C(n) | `src/asterion/domain/economy.py:13-16` | `round_10(100+15n)` |
| Troca de Caminho | `economy.py:19-20` | `round_10(1,5×C)` |
| Respec Talentos / Doutrinas | `application/talents.py:90`, `:184`; `application/doctrines.py:771`, `:943` | `2×C` |
| Reroll / Aprimoramento | `domain/equipment_modifications.py:362` / `:42` | `round_10`; base 30…340 |
| Secundárias planas | `equipment_modifications.py:190-191` | HP 8,5; ATQ 1,35; DEF 2,30; AGI 3,00 |
| PXP de Ofício | `domain/professions.py:1500` e `:1525` | `round_10(100+20n+5n²)`; `//` (floor) |
| Ofício (troca, taxa) | `professions.py:1546`, `:1591` | `round_10` |
| Recompensas por `round_10(fator×C)` | `domain/expeditions.py:385`, `domain/oaths.py:499`, `domain/flagelos.py:601`, `domain/world_events.py:366`, `domain/engagement.py:221`, `application/pvpve.py:931` | `round_10` |
| Armaduras | `domain/armor_proficiency.py:38-41` | 500/1.000/4.000/10.000 |
| Proficiência de Arma | `domain/weapon_proficiency.py:289-290` | 1.000…20.000 |
| Legado | `domain/legacy.py:19-25` | 0/10.000/20.000/40.000/80.000 |
| Respec de Marcas | `domain/legacy_marks.py:30` | 5.000 |
| Renomear personagem | `application/account.py:38` | 2.500 |
| Guilda: fundar / Obras / renomear | `domain/guilds.py:32` / `:139` / `:150` | 5.000 / 20.000…160.000 / 15.000 |
| Tesouraria | `domain/expeditions.py:68-72`, `domain/oaths.py:51` | 1.500…10.000 |
| Salão de Guerra | `domain/guild_works.py:31` | 0…275 |
| Taxa do Mercado | `domain/market.py:84` | `total × bps // 10.000` (floor) |
| Prólogo | `domain/prologue.py:27-28`; `application/prologue.py:51`, `:55` | 320 XP; 4.800; Bolsa 18; vitória 3 |

### A.2 Divergências encontradas

1. **APROVADO 2026-12-05.** **Nenhuma divergência de fórmula.** Só deslocamento de linha:
   - `application/account.py` `RENAME_COST`: linha **38** (v0.2.0 diz 40).
   - `domain/guilds.py`: Obras na **139** e renome na **150** (v0.2.0 diz 137 e 148).
   - Spec de morte: `application/road.py` mudou. `_settle_road_defeat` 5964→**6077**; `_settle_hunt` 2918→**2945**; `_settle_exploration` 3234→**3261**; `_expire_activity` 6187→**6318**; `acknowledge_defeat` 2405→**2419**; `ROAD_ACTIVITY_GRACE` 501→**506**; XP de Missão percentual 7983→**8131**.
2. **APROVADO 2026-12-05.** **Valores de Coroas no código que a v0.2.0 não cobre** (ficariam ×10 mais caros que o resto):
   - `domain/engagement.py:125` `RECRUIT_MILESTONES` = 100/200/300 Coroas (Chamado de Asterion, §49.19).
   - `domain/professions.py:699, 759, 781, 888, 909, 971` `fixed_crown_cost` = 400/100/160/220/280/340, e `professions.py:674` (custo de Receita regional vindo do catálogo).
3. **APROVADO 2026-12-05.** **`fixed_quest_xp` (`road.py:3727`)** usa meio-para-cima por decisão do autor de 2026-11-15. A v0.2.0 não diz se vira ceil.
4. **APROVADO 2026-12-05.** **Masmorras:** o código ainda tem 3 dificuldades (`application/dungeons.py:615-629`, "stable/fractured/rupture"). A v0.2.0 converte as três. Só registro; não muda a escala.

---

## B. A v0.2.0 respeita as 4 decisões de 2026-12-04?

| Decisão | Respeita? | Onde falha ou fica aberto |
|---|---|---|
| Teto ~1.000 | **Quase.** Personagem Nv.60 742 HP; XP por nível até 990; custo pessoal máximo 1.000. | Passam de 1.000: Chefe Nv.60 1.280 (**aprovado**); Obra de Guilda Nv.5 1.600 (§7.5, não aprovado); Flagelos ~3.900 HP no Nv.10 (§4.5, não aprovado). |
| Ceil sempre | **Quase.** Regra "um ceil só no fim" (§1.1) e ceil em dano, cura, XP, Coroas e custos. | (1) Os 33 `ROUND_FLOOR` de `combat.py` ficam "revisar uma a uma" (§4.1), sem lista fechada. (2) `fixed_quest_xp` não foi tratado. (3) "Corte em 9 casas antes do ceil" (§1.1 item 4) é regra técnica nova a confirmar. |
| Souls: Comum só no básico mata ~1 em 3 | **Na média sim (37%)**, mas varia: 23% no Nv.1 e **56% no Nv.60** (§3.3). | Simulação feita com criatura no **mesmo nível**; o código e a decisão P3 (nível sorteado entre jogador e jogador+2 no Ocaso) mudam isso. 20 lutas por par é amostra pequena. A revisão de Artes (Defesa Perfeita, Exposição, Barreira) e o botão Fugir mudam as taxas e ainda não foram medidos juntos. |
| Morte em PvE perde XP do nível, recuperável | **A v0.2.0 sim** (§1.9: perda máxima 990 XP, nunca cai de nível). | A **spec de morte v0.1.0 está desatualizada** frente às decisões: (1) recuperar só no **mesmo lugar** (Flagelo, Masmorra, Região do Desbravar), a spec diz "próximo combate PvE"; (2) **Flagelo entra** (spec recomenda fora, L1); (3) **Fugir** obrigatório em todo PvE, sem perda de XP e sem recompensa (spec B4 diz que não existe fuga). Precisa de v0.2.0 da spec. |
| Migration recalcula personagens | **Sim** (§5.1). | Falta somar as colunas de XP caído da spec de morte na mesma migration (decisão técnica do programmer). |

---

## C. Decisões que faltam para a escala virar FINAL

Formato: o que é · opções (números dos documentos) · recomendação · por quê.

### C.1 Núcleo da escala (v0.2.0 §1, ainda sem "aprovado" explícito)

1. **APROVADO 2026-12-05.** **Curva G(n) = 16^((n−60)/59)** (hoje 4). Opções: (a) 16, Nv.1 = 1/16 do Nv.60, +4,8% por nível; (b) r=8 ou r=10 da auditoria v0.1.0 (Nv.1 = 12,5% ou 10%). Recomendo **(a)**: é a única que entrega HP ~50 no Nv.1 e ~800 no Nv.60 pedidos pelo autor.
2. **APROVADO 2026-12-05.** **Nv.60 novo de Classe e criatura**: K(60) = 640/120/80/80; Errante Nv.60 com kit 742/148. Opções: aprovar ou ajustar. Recomendo **aprovar**: mantém a diferença entre Classes igual à de hoje.
3. **APROVADO 2026-12-05.** **Multiplicadores de categoria**: Comum 1,00/1,75/0,90/0,95; Incomum 1,10/1,75/0,95/1,00; Elite 1,50/1,50/1,05/1,02; Chefe 2,00/1,50/1,10/1,00. Alternativas testadas: Comum ATQ ×1,60 (20% de morte) ou ×1,70 com HP ×1,05 (38%). Recomendo **os da v0.2.0**: batem 37%.
4. **APROVADO 2026-12-05.** **Taxa de morte que sobe com o nível** (Comum só no básico: 23% Nv.1 → 56% Nv.60). Opções: (a) aceitar; (b) acertar por criatura na pendência 4 (criaturas). Recomendo **(b)**: a v0.2.0 mostra que o desvio vem do kit de cada criatura, não da categoria.
5. **APROVADO 2026-12-05.** **Fórmula da DEF**: `DEF/(DEF + 120×G(nível do atacante))`. Opções: (a) aprovar; (b) manter `100+5×nível` (DEF reduziria só 7% no Nv.1). Recomendo **(a)**.
6. **APROVADO 2026-12-05.** **Núcleo de equipamento e secundárias**: tabela §1.5 (Principal ATQ 16, Torso HP 64/DEF 8…) e `SECONDARY_SCALE` HP 5,5 / ATQ 0,86 / DEF 1,5 / AGI 2,25. Recomendo **aprovar**: o kit passa a somar ~20% (hoje ~8%), e trocar de arma é sentido.
7. **APROVADO 2026-12-05.** **Ceil por peça** (§7.9): (a) aceitar (DEF 8 em vez de 6 no Nv.1, some no Nv.20); (b) guardar valor exato da peça. Recomendo **(a)**.
8. **APROVADO 2026-12-05.** **Guardar o valor já inteiro** (§1.2) e corrigir os multiplicadores sem arredondar (`road.py:4356`) e o revive (`combat.py:1159`, `:6519`). Recomendo **aprovar**: tela e regra sempre concordam.
9. **APROVADO 2026-12-05.** **Os 33 `ROUND_FLOOR` de `combat.py`**: (a) todos viram ceil; (b) revisar um a um. Recomendo **(a)** pela decisão "ceil sempre", com exceção só se o autor pedir.
10. **APROVADO 2026-12-05.** **Vigor desacoplado** (§1.8): manter os valores de hoje (Sentinela Nv.1 34, Nv.60 135) congelando a tabela antiga, com ceil. Alternativa: deixar cair (Nv.1 = 8). Recomendo **desacoplar**: a decisão de Vigor de 2026-11-30 não foi reaberta.
11. **APROVADO 2026-12-05.** **XP**: `XP(n) = ceil_10(100+15n)` (120 a 990; total 32.600) e XP de criatura sem `round_10`. Recomendo **aprovar**.
12. **APROVADO 2026-12-05.** **Coroas**: `C(n) = 10 + 1,5n` exato, `ceil(fator×C)` (Comum 1 Coroa no Nv.1, 5 no Nv.60). Recomendo **aprovar**.
13. **APROVADO 2026-12-05.** **PXP de Ofício**: `ceil(10+2n+0,5n²)` e `ceil((8+2L)×mult/100)`. Recomendo **aprovar** (ritmo igual, ÷10).
14. **APROVADO 2026-12-05.** **Aprimoramento**: base 3/6/10/16/24/34 (máximo 564 no 2H Mítico +10). Recomendo **aprovar**.
15. **APROVADO 2026-12-05.** **Custos fixos ÷10**: Armaduras 50/100/400/1.000; Renomear 250; Marcas 500; Renomear Guilda 1.000 (÷10 daria 1.500). Recomendo **aprovar**. Observação: a Veste 500 de hoje era "sujeita à revisão do autor" (`SOURCE_AUTHORITY.md` linha 7).
16. **APROVADO 2026-12-05.** **Legado II–V** (§7.3): (a) 125/250/500/1.000; (b) 250/500/750/1.000; (c) 1.000/2.000/4.000/8.000. Recomendo **(a)**: mantém "dobra a cada Legado" e respeita o teto.
17. **APROVADO 2026-12-05.** **Proficiência de Arma 2ª–6ª+** (§7.4): (a) 100/250/500/750/1.000; (b) 100/250/500/1.000/1.000. Recomendo **(a)**: mantém a subida degrau a degrau.
18. **APROVADO 2026-12-05.** **Economia da Guilda** (§7.5): (a) ÷100, Obras 200/350/600/1.000/**1.600**, Tesouraria 15/30/50 e 20/40/70/100; (b) ÷160, Obras 125/219/375/625/1.000. O registro do autor cita (a), mas sem "aprovado" explícito. Recomendo **(a)** e confirmar a Obra Nv.5 acima de 1.000.
19. **APROVADO 2026-12-05.** **Flagelos acima de 1.000 de HP** (§4.5/§7.1): proposta ~3.900 HP para Varkhenn Nv.10 (mesma proporção de hoje com a Comum). O autor aprovou só o Chefe 1.280. Recomendo **aceitar** e remedir com `FLAGELOS_BALANCEAMENTO_V1.md`.
20. **APROVADO 2026-12-05.** **Talentos de +1%** (§7.7): (a) manter; (b) subir os 12 para +3%. Recomendo **(a)** agora e revisar na etapa de Talentos.
21. **APROVADO 2026-12-05.** **Bug D1 e D2** (§7.8): registrar como resolvidos pela Baseline v2.0, sem corrigir a v1.0. Recomendo **sim**.
22. **APROVADO 2026-12-05.** **Conteúdo convertido**: Prólogo 8 XP / Bolsa 2 / vitória 1; Contratos (tabela §4.4); Masmorras `ceil(valor×XPnovo/XPantigo)` e Coroas ÷10; Bestiário mesma conversão; Engajamento 10/15/25; Crônica ÷10. Recomendo **aprovar a regra de conversão** em bloco.

### C.2 Valores que a v0.2.0 não cobre (fonte não define)

23. *(proposta na seção D)* **Marcos do Chamado** (`engagement.py:125`, hoje 100/200/300 Coroas). Fonte não define o valor novo — autor decide. Opção mecânica: ÷10 (10/20/30), como os outros custos fixos.
24. *(proposta na seção D)* **Custo fixo de Receitas de Ofício** (`professions.py:699…971`, hoje 100 a 400, e o custo das Receitas regionais). Fonte não define — autor decide. Opção mecânica: ÷10.
25. *(proposta na seção D)* **XP fixa de Missão Coop** (`road.py:3727`): passa de meio-para-cima (decisão de 2026-11-15) para ceil? E o valor base? Fonte não define o valor novo — autor decide. Recomendo ceil, pela decisão "ceil sempre".
26. *(proposta na seção D)* **Preço da Poção na loja NPC e chance de Poção no drop.** Decididas as 4 fontes, mas sem número. Fonte não define — autor decide (pendência 3, `docs/BRIEFING_EQUIPAMENTOS_DROPS_RECEITAS_LOJA.md`). Bloqueia a escala porque a simulação gasta ~2 Poções por luta e o kit dá 3.
27. **APROVADO 2026-12-05.** **Corte em 9 casas antes do ceil** (§1.1 item 4). Regra técnica nova. Recomendo **aprovar**: evita 7,000000001 virar 8.

### C.3 Nível das criaturas

28. *(proposta na seção D)* **Nível nas Terras do Ocaso** (P3): proposta "sorteio entre nível do jogador e jogador+2, dentro da faixa do Local", ainda **a simular**. Conflita com dois registros: o override TDO item 7 (`SOURCE_AUTHORITY.md` linha 194, código `road.py:3542`: sempre `max_level`) e a frase "monstros seguem a média de nível da região". Opções: (a) jogador..jogador+2 só no Ocaso; (b) jogador..jogador+2 em todas as Regiões; (c) média da Região. Recomendo **(a)** e simular antes de fixar; precisa revogar o item 7 no `SOURCE_AUTHORITY.md`.

### C.4 Specs ligadas (mudam a taxa de morte; aprovar antes de fechar a simulação)

29. **APROVADO 2026-12-05 (L2 a L9 como recomendado; as 3 perguntas novas seguem em D.6).** **Spec de morte v0.2.0** com: recuperar no mesmo lugar; Flagelo dentro; Fugir (sem perda de XP, sem recompensa, gastos ficam). Abertos: L2 (segunda morte: XP atual vira novo caído, recomendo A), L3 (morte parcial em grupo que vence: nem perde nem recupera, recomendo A), L4 (Missão Coop entra; Provação e Juramento fora, recomendo B), L5 (Retry de Masmorra sem perda, recomendo A), L6 (abandonar Masmorra com luta aberta conta como morte, recomendo A), L7 (XP caído sobrevive à subida de nível, recomendo A), L8 (vale para Caçada solo e Ronda, recomendo sim), L9 (mostrar o número, recomendo sim). **Novos, fonte não define:** Fugir pode falhar? Fugir em Grupo e Masmorra funciona como? Expirar por inatividade (B6) conta como morte ou como fuga? — autor decide.
30. **APROVADO 2026-12-05 (a recomendação: fechar a escala com o combate de hoje e remedir depois; L1–L14 da revisão de Artes seguem no documento próprio).** **Revisão de Artes v0.1.0**: L1 a L14. Os que mudam a taxa de morte: L2 Defesa Perfeita (+20 p.p.), L3 Janela (+20%), L5 Comuns com Ação Preparada (~1 em 3), L7 Exposição, L8 Barreira Rec 3→4, L9 Cura seguida, L10 limite de Poção (recomendo sem limite). Recomendo **aprovar a escala com o combate de hoje**, e remedir a taxa depois da revisão de Artes.

### C.5 Registro

31. **APROVADO 2026-12-05.** **Baseline Numérica v2.0**: depois das aprovações, registrar no GDD e no `SOURCE_AUTHORITY.md` (hoje só a v1.0 fechada vale, linhas 81-84) e trocar o ruleset para um novo (ex.: `baseline-2.0`). Sem isso, o código não pode mudar.

---

## D. Propostas para os itens sem fonte (2026-12-05, todas PROPOSTA)

Pedido do autor: o systems-designer propõe os valores. Cada número sai das unidades já aprovadas: `C(n) = 10 + 1,5n`, `XP(n) = ceil_10(100 + 15n)`, custos fixos ÷10, ceil, teto ~1.000 e meta Souls de 1 em 3. **O autor dá a palavra final.**

Simulação: os mesmos scripts da v0.2.0, rodados sobre uma cópia do `origin/main` (`a4e0cbf`) com as fórmulas aprovadas trocadas em memória. São 20 lutas por par Classe × criatura e média das 6 Classes. Conferência: o caso base repetiu a v0.2.0 exatamente (Comum usando recursos, com 3 Poções: 9,4% de morte e 2,1 Poções por luta). Nada em `src/` foi alterado.

### D.1 Item 23: Marcos do Chamado (`engagement.py:125`)

- **Proposta: 10 / 20 / 30 Coroas** (Nv.10 / 30 / 60).
- Conta: hoje 100, 200 e 300 ÷10 = 10, 20, 30. Em unidade de Coroas dá o mesmo: 100/C_antigo(10)=250 = 0,40 → 0,40 × C(10)=25 = 10; 200/550 = 0,364 → × 55 = 20; 300/1.000 = 0,30 → × 100 = 30.
- Alternativa: frações fixas de C(n) (0,40·C / 0,36·C / 0,30·C), que dão o mesmo resultado.

### D.2 Item 24: custo fixo de Receitas de Ofício (`professions.py:699…971`)

- **Proposta: 10 / 16 / 22 / 28 / 34 / 40 Coroas** (Grau I a VI).
- Conta: hoje 100/160/220/280/340/400 (`40 + 60 × Grau`). Com ÷10 vira `4 + 6 × Grau`.
- As Receitas sem custo fixo já usam `C(nível do item) × SW × fator` (item 12 aprovado) e escalam sozinhas.
- Alternativa: trocar o valor fixo por `ceil(C(nível do item) × SW × fator de raridade)`, como as outras Receitas.

### D.3 Item 25: XP fixa de Missão Coop e XP percentual

- **Proposta: ceil**, pela decisão "sempre para cima". Vale para `fixed_quest_xp` (`road.py:3727`) e `_fixed_percent_xp` (`application/road.py:8131-8135`, que também usa meio-para-cima).
- **Valor base: nenhum número novo agora.** Hoje nenhuma Missão chama `fixed_quest_xp`: as Missões foram removidas em 2026-12-02. Quando voltarem, a proposta é pagar `ceil(0,08 × XP(n))`, a mesma fração de 8% que o código já usa na XP percentual (`application/road.py:4714`). Exemplos: Nv.10 = ceil(0,08 × 250) = 20; Nv.30 = ceil(0,08 × 550) = 44; Nv.59 = ceil(0,08 × 990) = 80.
- Alternativa: igual à XP de 1 Chefe do nível (fator 6,00; Nv.10 = 41).

### D.4 Item 26: Poção de Cura (loja e drop)

**Resultado da simulação (Comum do mesmo nível, usando Arte, Poção e Defender):**

| Poções no Inventário | Morte média | Nv.1 | Nv.10 | Nv.30 | Nv.60 | Poções gastas por luta |
|---|---|---|---|---|---|---|
| 0 | 34% | 15% | 25% | 40% | 56% | 0 |
| 1 | 25% | 8% | 12% | 31% | 48% | 0,98 |
| 2 | 16% | 1% | 2% | 24% | 36% | 1,75 |
| 3 | 9% | 0% | 0% | 15% | 23% | 2,1 |

Elite com 3 Poções: 43% de morte e 2,91 gastas. Elite com 5 Poções: 26% de morte e 4,1 gastas.

Leitura: a Poção é o recurso que mais muda a taxa de morte. Cada Poção a mais tira ~8 a 9 pontos de morte. Quem joga só no ataque básico (sem Poção) morre 34%, que é a meta de 1 em 3. Para a meta continuar valendo, a Poção precisa ser **escassa**: se o jogador tiver sempre 3, a Comum quase não mata. Por isso a loja não pode ser a fonte principal.

- **Preço na loja (proposta): `ceil(0,25 × C(n))`**, com n = nível máximo da Região da Poção (Refúgio e Terras do Ocaso: n = 10).
  - Conta: 0,25 é o fator de Coroas da Elite (já aprovado). Uma Poção custa o que paga uma Elite, ou seja, ~5 Comuns. Região 1 = ceil(0,25 × 25) = **7**; R2 = **10**; R3 = **14**; R4 = **18**; R5 = **22**; R6 = **25**.
  - Por quê: o jogador ganha ~0,05·C por Comum e gasta ~2 Poções por luta difícil. Comprar na loja custa ~10 lutas de renda. A loja fica como reserva, "mais cara que fabricar" (briefing, item 3), e o Mercado e o Ofício ficam mais baratos.
  - Alternativa: `ceil(0,10 × C(n))`, de 3 a 10 Coroas (2 Comuns por Poção). Com ela a loja vira fonte principal e a taxa de morte cai para ~9%.
- **Chance de drop (proposta): Comum 5%, Incomum 8%, Elite 25%, Chefe 60%**, 1 Poção da Região.
  - Conta: são os mesmos fatores das Coroas (0,05 / 0,08 / 0,25 / 0,60), usados como chance. Em média sai 1 Poção a cada 20 Comuns, ou a cada ~1,7 Chefe.
  - Com Vigor 0 a chance cai à metade (regra de Vigor já aprovada: ×0,5 em drops).
  - Alternativa: o dobro (10% / 16% / 50% / 100%, Chefe sempre dá).

### D.5 Item 28: nível dos monstros

**Como resolver a contradição:** "seguir a média de nível da Região" e "jogador até jogador+2" não brigam se a Região define a **faixa** e o jogador define o **ponto dentro da faixa**.

- **Proposta (a):** `nível do monstro = sorteio uniforme de jogador+0, +1 ou +2, limitado entre o unlock_level e o max_level da criatura`. Só entram no sorteio criaturas com `unlock_level ≤ jogador + 2`. O nível não aparece na tela. Vale só para as Terras do Ocaso; as outras Regiões ficam como hoje (`min(jogador, max_level)`).
- Por quê: a "média da Região" fica respeitada porque o limite é a faixa do Local. O "+0 a +2" dá o desafio pedido.

**Simulação nas Terras do Ocaso (Comum, só ataque básico, criaturas reais da Região, níveis 1/3/5/7/10):**

| Regra | Morte média | Nv.1 | Nv.3 | Nv.5 | Nv.7 | Nv.10 |
|---|---|---|---|---|---|---|
| Mesmo nível do jogador | 14% | 10% | 18% | 22% | 11% | 10% |
| **(a) jogador +0 a +2** | **27%** | 41% | 25% | 35% | 22% | 10% |
| Hoje: `max_level` (override TDO item 7) | 48% | 94% | 62% | 48% | 28% | 10% |

Usando recursos: mesmo nível 4%; (a) **8%** (Nv.1 5%, Nv.3 12%, Nv.5 16%, Nv.7 6%, Nv.10 0%); `max_level` (regra de hoje) **34%** (Nv.1 79%, Nv.3 45%, Nv.5 30%, Nv.7 16%, Nv.10 0%).

- Leitura: (a) chega perto da meta (27%, contra 33%). O `max_level` de hoje mata 94% dos Nv.1. O Nv.10 dá 10% nos três casos, porque todas as criaturas já estão no teto da faixa.
- Pico no Nv.1 (41%): o Cão Cinéreo e o Corvo de Fuligem vão até o Nv.3/4 e pegam +2 cheio. Se o autor achar alto, a alternativa é +0 a +1 no Nv.1–2.
- Alternativas: (b) a mesma regra em todas as Regiões (não simulada; recomendo simular antes); (c) média fixa da Região (todos no meio da faixa, sem olhar o jogador).
- Exige revogar o override TDO item 7 (`SOURCE_AUTHORITY.md` linha 194; `road.py:3542`).

### D.6 Item 29: as 3 perguntas novas do Fugir

1. **Fugir pode falhar? Proposta: não falha, mas custa a vez.** O jogador aperta Fugir, o inimigo faz a ação dele, e só então o jogador sai. Se essa ação matar, conta como morte (com penalidade).
   - Por quê: sem custo, quem estiver perdendo foge sempre, e a penalidade de morte (aprovada) deixa de existir. Assim não entra número novo (nem chance, nem AGI).
   - Alternativas: (b) fuga imediata, sem golpe; (c) fuga com chance (fonte não define número; não recomendo).
2. **Fugir em Grupo e em Masmorra.**
   - Grupo: cada membro foge sozinho, com a mesma regra (o inimigo age antes). Quem foge sai sem recompensa e sem perder XP. O grupo continua. Se todos fugirem, a Caçada termina como fuga, e não como derrota.
   - Masmorra: Fugir encerra a run como Masmorra Falhada, sem recompensa da run e sem penalidade de XP. O Vigor gasto não volta.
   - **Conflito a confirmar:** L6 (aprovada) diz "abandonar a Masmorra com combate aberto conta como morte". Proposta: com combate aberto, o botão Abandonar passa a ser o Fugir (o inimigo age antes). Assim L6 vale para quem fecha a luta sem fugir, e o Fugir tem o custo do golpe. No lobby, entre combates, Abandonar continua sem custo.
3. **Inatividade até expirar: proposta = morte.** Se contasse como fuga, fechar o Telegram seria uma fuga grátis, sem nem o golpe do inimigo. Isso confirma o B6 da spec. Em Grupo, vale para os membros ainda ativos quando o grupo expira (spec §7.2 item 3).

---

## E. Números fixos fora da escala (2026-12-05, PROPOSTA)

Sistemas com números absolutos que a fatia 1 não converteu. Todos os valores abaixo são **derivados** das fórmulas aprovadas na escala v1.0.0 FINAL (§2.1, §2.2, §2.7, §2.12). Nada aqui está aprovado.

### E.1 XP dos Feitos (`src/asterion/domain/achievement_rewards.py:81`)

- **Origem dos números de hoje** (`docs/auditoria_visual/MOLDES_FASE_C1_CORRECOES.md` §10.4): XP = porcentagem do XP para subir no **nível de referência** (topo da Região; Prólogo = Nv.1), arredondada de 10 em 10. Pequeno 8%, Médio 15%, Grande 30%. Conferência na curva antiga: 8% × 4.800 = 384 → 380; 8% × 15.800 (Nv.10) = 1.264 → 1.260; 15% × 15.800 = 2.370; 30% × 15.800 = 4.740; 15% × 65.200 (Nv.30) = 9.780. Bate em todos.
- **Problema:** a curva antiga continua embutida no valor. 380 XP com o Nv.1 pedindo 120 sobe o personagem vários níveis.
- **Proposta (mesma regra, curva nova, ceil da §1):** `XP_Feito = ceil(porte × XP(n_ref))`, com `XP(n) = ceil_10(100 + 15n)`.

| n_ref | XP(n) | Pequeno 8% | Médio 15% | Grande 30% |
|---|---|---|---|---|
| 1 (Prólogo) | 120 | 10 | 18 | 36 |
| 10 (Ocaso) | 250 | 20 | 38 | 75 |
| 20 (Vales) | 400 | 32 | 60 | 120 |
| 30 (Nareth) | 550 | 44 | 83 | 165 |
| 40 (Várzeas) | 700 | 56 | 105 | 210 |
| 50 (Altos) | 850 | 68 | 128 | 255 |
| 59 (Confins/Crônica) | 990 | 80 | 149 | 297 |

  Exemplos: Cinzas na Estrada 380 → **10**; Sob a Superfície 1.260 → **20**; A Última Guarda 2.370 → **38**; Terras do Ocaso 4.740 → **75**; Nareth Médio 9.780 → **83**; Nareth Pequeno 5.220 (8% × 65.200) → **44**.
- **Alternativa (autor decide):** manter o arredondamento de 10 em 10 da §10.4, com `ceil_10`: Nv.1 10/20/40; Nv.10 20/40/80; Nv.30 50/90/170. A proposta usa ceil simples porque a §1 da escala tirou o `round_10` do XP por criatura.
- Materiais e Pó de Têmpera **não mudam** (não dependem da curva).

### E.2 Provas de Classe (`src/asterion/domain/class_trials.py`, nível 10)

- **Origem dos números de hoje:** TDO v1.0.12, fixos para Nv.10 na curva antiga. Comparados com a Comum Equilibrada antiga do Nv.10 (557,46 / 102,66 / 81,87 / 89,20), os inimigos têm HP 1,04 a 1,36 × Comum, ATQ 0,88 a 1,07 ×, DEF 1,04 a 1,65 ×, AGI 0,84 a 1,06 ×. Ou seja: foram desenhados como "Comum um pouco mais resistente".
- **Proposta A (recomendada): a mesma regra já aprovada para os Flagelos (§2.12).** `novo = ceil(valor × Comum_nova(10) / Comum_antiga(10))`, por atributo, com a Comum exata. Razões: HP 0,10953; ATQ 0,19515; DEF 0,08390; AGI 0,08128 (Comum nova Nv.10 = 61,06 / 20,03 / 6,87 / 7,25). Mantém a proporção de cada inimigo com a Comum, logo a Prova fica um pouco acima da meta Souls (Comum mata ~1 em 3 só com ataque básico).

| Estágio | Hoje | Proposta A |
|---|---|---|
| Sentinela 1 / 2 / 3 | 650/105/90/80 · 620/90/135/75 · 700/105/100/85 | 72/21/8/7 · 68/18/12/7 · 77/21/9/7 |
| Errante 1 / 2 / 3 | 580/95/85/90 · 620/105/85/90 · 620/100/90/95 | 64/19/8/8 · 68/21/8/8 · 68/20/8/8 |
| Vigia 1 / 2 / 3 | 600/95/125/85 · 650/90/90/85 · 650/100/90/90 | 66/19/11/7 · 72/18/8/7 · 72/20/8/8 |
| Tecelão 1 (ativo; 2 passivos) | 560/95/90/85; 180/0/70/0 | 62/19/8/7; 20/0/6/0 |
| Tecelão 2 (cada um) / 3 | 230/55/65/80 · 680/100/90/90 | 26/11/6/7 · 75/20/8/8 |
| Oráculo 1 / 2 / 3 | 620/105/90/90 · 650/110/90/90 · 680/110/95/95 | 68/21/8/8 · 72/22/8/8 · 75/22/8/8 |
| Luminar 1 / 2 / 3 | 600/95/85/85 · 680/95/90/85 · 760/100/95/90 | 66/19/8/7 · 75/19/8/7 · 84/20/8/8 |

- **Aliado do Luminar** (480 HP, DEF 80, passivo): não é criatura. Proposta: converter pela razão da **Classe** (HP 640/2.578,33 × G_novo(10)/G_antigo(10) = 0,07666; DEF 80/294,5 × 0,30886 = 0,08391): **37 HP / DEF 7**. Alternativa: razão da Comum (53 / 7).
- **Conta de sanidade (sem simulação):** Errante com kit Nv.10 (74/16/11/10) contra Errante 2 (68/21/8/8): o jogador causa ceil(16 × (1 − 8/19,45)) = 10 por golpe básico (7 golpes); o inimigo causa ceil(21 × (1 − 11/22,45)) = 11 (7 golpes). Empate no ataque básico; Artes e as condições da Prova decidem. Contra a Comum Nv.10 (62/21/7/8) o jogador também precisa de 7 golpes.
- **Proposta B (autor decide):** razão da **Classe** (preserva o duelo jogador × Prova desenhado no TDO, sem a meta Souls). ATQ fica ~9 a 10 no Nv.10, metade da Comum nova: Prova bem mais fácil que o Desbravar.
- Os tetos de ações, camadas de proteção (Vigia 2: 3 × 12%) e percentuais **não mudam**.
- Simulação: não rodada (as Provas têm ações roteirizadas e condições; uma simulação fiel pede o motor de `class_trials`). Recomendo o QA medir a taxa de vitória da Proposta A antes do merge.

### E.3 Prólogo: de onde vem o 244 (`tests/test_combat_ui.py:62,386-388`; `tests/test_prologue_persistence.py:149-150,551`)

- `244/50/45/56` = Cão Cinéreo do **primeiro combate solo** (`PROFILE`, `src/asterion/domain/prologue.py:240`) **na curva antiga**: `enemy_stats(1, CATEGORY_COMMON, PREDATOR, PROLOGUE_MULTIPLIERS)`, com a Comum **local** do Prólogo (0,70/0,82/0,90/0,95, `prologue.py:29`), Predador (0,90/1,10/0,90/1,20) e multiplicador do Prólogo (0,60/0,55/0,75/0,65). Conta antiga do HP: 7.735/3 × 4^(−59/59) × 0,70 × 0,90 × 0,60 = 243,7 → 244 (ATQ 50,3 → 50; DEF 44,7 → 45; AGI 56,3 → 56).
- **O código da fatia 1 já deriva:** com `K(1) = 40 / 7,5 / 5 / 5` a mesma composição dá 15,12 / 3,72 / 3,04 / 3,71 → ceil **16/4/4/4** (conferido rodando `PROFILE` no worktree). O P1 (sem `PROLOGUE_MULTIPLIERS`) dá 26/7/5/6, a mesma regra.
- **Proposta:** os testes devem esperar **16/16** no HUD e `(16, 4, 4, 4)` nos stats. `hp_bar(132, 244)` vira um caso proporcional, p.ex. `hp_bar(8, 16)` = 5 cheios. Nenhum número novo: só a atualização do teste.
- **Pendência (autor decide):** o Prólogo usa a Comum **antiga** (0,70/0,82/…) como constante local, e não a Comum nova (1,00/1,75/0,90/0,95). Com a Comum nova o Cão solo seria 22/8/4/4 e o P1 36/15/5/6. Opções: (a) manter a Comum local (recomendado: o Prólogo é tutorial e a §2.12 trata o Prólogo como conteúdo fixo); (b) trocar pela Comum nova (Prólogo passa a seguir a meta Souls desde o primeiro golpe).

### E.4 Flagelos

- HP ~3.900 do Varkhenn Nv.10 = **item 19, APROVADO 2026-12-05**; valores na tabela 3.7 da escala (Varkhenn 3.841/27/9/8 … Vaelith 38.241/254/88/88).
- O código ainda tem os valores antigos (`src/asterion/domain/flagelos.py:179`, `35_060`): a conversão **não** entrou na fatia 1 e fica para a próxima fatia. Não há decisão nova; só implementar a tabela 3.7 e remedir com `docs/balance/FLAGELOS_BALANCEAMENTO_V1.md`.

## F. XP fixa residual e Sentinela Nv1 (2026-12-06, PROPOSTA)

Nada aqui está aprovado. Fórmulas da escala v1.0.0 FINAL: `XP(n) = ceil_10(100 + 15n)`, `ceil` sempre.

### F.1 Vales/Várzeas (`src/asterion/application/bestiary.py:35-47`; `dungeons.py:2490` usa 3084 e o ~2488 usa 2718)
- **Origem:** 6% do XP do nível de referência na curva ANTIGA, arredondado para cima (687 = 6% de 11.450, Nv.14; 876 = Nv.17; 1.086 = Nv.20; 2.718 = Nv.37; 3.084 = Nv.40). O código já tem o padrão: sem `configured_xp`, usa `ceil(0,06 × level_xp(ref))`.
- **Proposta:** apagar os números fixos e usar o padrão de 6%.
- **Conta:** Nv.14 = ceil(0,06×310) = 19; Nv.17 = ceil(0,06×360) = 22; Nv.20 = 24; Nv.37 = ceil(0,06×660) = 40; Nv.40 = ceil(0,06×700) = 42.
- **Alternativa:** manter tabela fixa, mas com os valores acima (menos risco de regressão, mesma conta).

### F.2 Alfa 198 (`bestiary.py:1222`, ref. Nv.3)
- **Origem:** 6% de 3.300 (XP antigo do Nv.3) = 198. Mesmo padrão de F.1.
- **Proposta:** `ceil(0,06 × XP(3))`.
- **Conta:** XP(3) = ceil_10(145) = 150; 0,06×150 = **9**.
- **Alternativa:** vitória "maior" do Alfa valer 8% (porte Pequeno dos Feitos): ceil(0,08×150) = 12.

### F.3 Marco 456 e Luzes 143 (`road.py:3438,3453`; spec ROAD_HUNT_EXPLORE_V1.4.3 §13.1)
- **Origem:** número solto na spec; sem porcentagem documentada. 456/143 não batem com a curva nova. O 143 coincide por acaso com o piso da Meta de Exploração (7,70% × 1.850), mas aquele é o total, não a Luzes.
- **Decisão do autor.** Opção A (recomendada, padrão dos Feitos, ref. Nv.10 = 250): Marco = Grande 30% → **75**; Luzes = Médio 15% → **38**.
- **Opção B:** Marco 8% do Nv.1→11 (1.850) = 148 e Luzes 4% = 74, mantendo a proporção da Meta de Exploração.
- Conferir também a soma da Exploração do Ocaso contra a meta 7-9% (144-167 XP no total).

### F.4 Sentinela Nv.1 sem equipamento perde sempre para o Cão Nv.3
- **Esperado, não viola a meta Souls.** A meta ("Comum do mesmo nível mata ~1 em 3") vale só para nível igual. Nv.3 contra Nv.1 é inimigo 2 níveis acima.
- **Verificar:** se o Cão Nv.3 aparece no Nv.1 do jogador na Estrada, é questão de mapa (nível de referência da Região), não de balanceamento. Se o autor quiser Nv.1 vencendo às vezes, a decisão é o nível mínimo de spawn do Cão (opção: Nv.1-2 na Estrada).
- O teste deve usar Cão do mesmo nível, ou aceitar derrota.

## G. Provas de Classe calibradas (2026-12-06, PROPOSTA)

Nada aqui está aprovado. Meta do autor: ~60 a 70% de vitória por estágio para quem joga bem (faixa aceitável 55-75%; nenhum <55% nem >80%). Regra A (§E.2) mantida como base: `valor_novo = ceil(valor_TDO × razão Comum)`. Em cima dela entra **um multiplicador de ajuste por Prova** (e por estágio), aplicado depois da regra A, com `ceil`.

### G.1 Método e limites da simulação
- Script: `tsim.py`, `sweep.py` e `final.py` no scratchpad da sessão (copiam o motor, sem tocar em `src/`). Reaproveita `create_*_trial_combat`, `reset_trial_combat`, `trial_event_from_combat_event` e as funções `*_conditions_for_event` do `ClassTrialService`. **Vitória só conta se as condições roteirizadas foram cumpridas** (mesma regra do `_checkpoint_locked`, `application/class_trials.py:1118-1157`).
- Jogador: kit sem equipamento (Sentinela 82/14/12/8, Errante 74/16/11/10, Vigia 75/16/11/10, Tecelão 73/17/11/9, Oráculo 76/15/11/9, Luminar 79/14/12/9), Nv.10, HP cheio. 3 Artes escolhidas por estágio para cumprir a condição.
- Bot "joga bem": responde a ação preparada (Defender, Passo Velado, Véu), usa a Arte da condição, cura abaixo de 55-75% de HP (Luminar). Coluna `EPS=0` = bot sem erro; `EPS=0.1` = 10% dos turnos viram Ataque Básico (jogador humano). 300 lutas por célula, erro de ±3 pontos (sem semente fixa).
- **O combate é quase determinístico** (pouco crítico/esquiva): a vitória é um degrau, não uma curva. Subir 1 ponto de ATQ do inimigo costuma levar de ~80% para ~20%. Os valores abaixo foram escolhidos no topo do degrau; o programmer deve tratá-los como pares ATQ/HP/DEF fechados, não como "multiplicador aproximado".
- Equipamento e Talentos do Nv.10 deixam o jogador mais forte que o kit: a Prova fica mais fácil que o medido. Não validei com equipamento.

### G.2 Defeitos de mecânica (independem do número)
1. **Cura do inimigo do Luminar não foi convertida** (`class_trials.py:1442-1455`, `heal_coefficient` 0,80 e 0,60 sobre ATQ). A cura é `ATQ × coeficiente` (`combat.py:6119-6125`), e a razão ATQ (0,195) é 1,78× a razão HP (0,1095). Resultado: o Eco do estágio 2 cura ~15 por ciclo contra ~19 de dano do jogador em 2 turnos; luta empata (26+ rodadas, 0% de vitória). Corrigir o coeficiente (fator 0,5613 = razão HP/razão ATQ, mais o ajuste da tabela G.3).
2. **HP do aliado do Luminar** (`class_trials.py:1259-1263`) = 37, e o Eco bate 12 por golpe só no aliado: morre em 3 golpes, e o jogador precisa de ~7 turnos para matar o Eco. A razão usada é a do personagem médio, mas o dano do Eco usa a razão Comum (ATQ ×1,75). Ajuste na G.3.
3. **Barreira do aliado: sem defeito.** Égide Solar aplica 13 (`barrier_value=13`), absorve o golpe de 12 e o restante some no mesmo turno (`barrier_remaining` fica 2, mas o valor já gastou). Checkpoint e condições: o bot cumpriu todas (0 vitórias sem condição). A barreira de 13 vale 1 golpe; não é bug, é número.
4. Lutas longas do Luminar (estágio 2 ~18 rodadas, estágio 3 ~25 com o bot): efeito da cura do Eco + turnos gastos em suporte. Não é defeito; decisão de ritmo do autor.
5. Testes que fixam valores de Prova (`tests/test_class_trials.py`, `test_oraculo_luminar_trials.py` etc.) provavelmente vão quebrar com os números novos. Não verifiquei.

### G.3 Valores propostos (sobre a regra A atual)
Comum Nv.10 = 61/20/7/7 (referência). Multiplicador `m` aplicado ao atributo indicado; os demais ficam como hoje.

| Prova/estágio | HP | ATQ (hoje → novo, m) | DEF | Outros |
|---|---|---|---|---|
| Sentinela 1 | 72 | 21 → **28** (×1,32) | 8 | - |
| Sentinela 2 | 68 | 18 → **21** (×1,12) | 12 | - |
| Sentinela 3 | 77 | 21 → **24** (×1,10) | 9 | - |
| Errante 1 | 64 | 19 → **33** (×1,72) | 8 | - |
| Errante 2 | 68 | 21 → **20** (×0,92) | 8 | - |
| Errante 3 | 68 → **82** (×1,2) | 20 → **35** (×1,72) | 8 | - |
| Vigia 1 | 66 | 19 → **20** (×1,04) | 11 → **13** (×1,15) | - |
| Vigia 2 | 72 | 18 → **24** (×1,28) | 8 → **10** (×1,15) | - |
| Vigia 3 | 72 → **80** (×1,1) | 20 → **15** (×0,72) | 8 | - |
| Tecelão 1 | 62 (+2×20) | 19 → **28** (×1,44) | 8 | - |
| Tecelão 2 | 26 (×3) | 11 → **14, 14, 15** (×1,26/1,26/1,28) | 6 | 3º Eco com ATQ 15 |
| Tecelão 3 | 75 | 20 → **30** (×1,46) | 8 | - |
| Oráculo 1 | 68 | 21 → **24** (×1,12) | 8 → **10** (×1,2) | - |
| Oráculo 2 | 72 | 22 → **25** (×1,12) | 8 | - |
| Oráculo 3 | 75 → **83** (×1,1) | 22 | 8 | - |
| Luminar 1 | 66 | 19 → **18** (×0,90) | 8 | Aliado HP 37 → **74** (×2,0) |
| Luminar 2 | 75 | 19 → **30** (×1,53) | 8 | cura 0,80 → **0,30** |
| Luminar 3 | 84 | 20 → **30** (×1,5) | 8 | cura 0,60 → **0,15**; Aliado HP **74** |

Justificativas (uma por Prova):
- **Sentinela**: a regra A deixa o Eco com ATQ ≈ Comum (21 vs 20), mas o kit tem 82 HP e Defender/Muralha/Retaliar: o bot vence 100%. Sobe ATQ para o nível em que 1 erro de resposta custa a luta.
- **Errante**: estágios 1 e 3 são 100% (Eco fraco: 64-68 HP, ATQ ≈ Comum, jogador causa 7-10 por golpe em 5 rodadas); sobe ATQ ~1,7×. O estágio 2 (Golpe de Ruptura preparado, 1,65×) já era duro: ATQ cai de 21 para 20.
- **Vigia**: estágio 1 e 2 ficam um pouco acima; o estágio 3 (Eco com redução de dano de 25% quando "protegido") estava 0% (7 rodadas, o jogador não tem dano para matar); ATQ ×0,72 e HP ×1,1 (mais rodadas para a janela "exposto").
- **Tecelão**: o estágio 1 exige matar 3 alvos; estágio 2, 3 Ecos de 26 HP que caem rápido (100%); estágio 3 é o duelo da Trama. A diferença 14/14/15 existe porque o degrau 14 → 15 sozinho vai de 98% para ~20%; ficou assimétrico de propósito. Se o autor preferir simetria: ATQ 14 nos três (~98%, fácil) ou 15 nos três (~20%, difícil).
- **Oráculo**: estágio 1 ficou muito fácil com Sinal Funesto (−8% ATQ); estágios 2 e 3 já estavam ~70-85%, e subiu só 12%.
- **Luminar**: os 3 estágios saíam 0% por causa dos defeitos 1 e 2. Aliado = 2× (74 HP, igual ao HP do kit); cura do Eco menor que a regra A; ATQ ajustado por estágio.

### G.4 Resultado simulado (300 lutas, bot que cumpre condições)
| Prova | Estágio | QA antes (melhor de básico/Artes) | Bot nos valores atuais | Proposta EPS=0 | Proposta EPS=0,1 |
|---|---|---|---|---|---|
| Sentinela | 1 / 2 / 3 | 99 / 70 / 84 | 100 / 100 / 100 | 79 / 77 / 75 | 66 / 72 / 54 |
| Errante | 1 / 2 / 3 | 98 / 100 / 100 | 100 / 35 / 100 | 79 / 54 / 77 | 53 / 61 / ~78 |
| Vigia | 1 / 2 / 3 | 98 / 100 / 4 | 95 / 100 / 0 | 78 / 73 / 68 | 75 / ~79 / 57 |
| Tecelão | 1 / 2 / 3 | 9 / 100 / 100 | 100 / 100 / 100 | 80 / 66 / 73 | 61 / 55 / 53 |
| Oráculo | 1 / 2 / 3 | 28 / 74 / 83 | 100 / 100 / 70 | 75 / 74 / 75 | 63 / 47 / 49 |
| Luminar | 1 / 2 / 3 | 0 / 0 / 0 | 0 / 0 / 0 | 51 / 53 / 68 | 48 / 44 / 78 |

Leitura: com bot perfeito todas ficam em 51-80%; com 10% de erro, 44-78%. Pontos fora da faixa 55-75: Luminar 1 e 2 (51/53 no bot perfeito), Sentinela 1 e Tecelão 1 (79-80%), Errante 1 (79%), Oráculo 2 e 3 com erro (47-49%). São bordas de degrau: mover 1 ponto de ATQ passa para ~20% ou ~100%.

### G.5 O que não foi validado
- Jogador com equipamento, Talentos e Poções do Nv.10 (só kit sem equipamento).
- Humano real: o bot é uma aproximação; EPS=0,1 é só uma sensibilidade.
- Errante 3, Vigia 2 e o EPS=0,1 do Errante 3/Vigia 2 mediram variações vizinhas (ATQ 36 e DEF 8; ATQ 24 sem DEF 10), não o par final exato.
- Condições de Oráculo estágio 3 e Luminar estágio 3 dependem da ordem das ações; o bot cumpriu, mas outros caminhos de jogo não foram enumerados.
- Duração: Luminar 2 e 3 ficam em ~18-25 rodadas (ritmo, G.2 item 4).
