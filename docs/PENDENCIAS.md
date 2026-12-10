# Pendências do Asterion

Coisas que o autor quer fazer, mas **não agora**. Para retomar, abra uma conversa e diga:
**"quero implementar o que está pendente"**. Aí o Claude lê este arquivo e mostra a lista.

Atualize o status quando um item começar ou terminar. Itens marcados com ✅ podem sair da lista.

---

## 0. Em andamento: spec de Recursos de Classe e Passivas

- **Arquivo:** `docs/specs/ASTERION_SPEC_RECURSOS_DE_CLASSE_E_MENU_PASSIVAS_v0.2.0_PARA_APROVACAO.md`
- **Já aprovado:** Brecha do Errante (Opção A), Urdidura, menu 📜 Passivas, ordem dos botões do Personagem, Brecha no combate, regra de ordem das linhas (Dano/Bônus → Duração → restante).
- **Aprovado em 2026-12-09** (`docs/DECISIONS.md`, D-PEND-01 a 03): 4.5 Legado (6 descrições), 4.6 Marcas de Legado, e o Caminho liberado no **Nível 10**.
- **Registrado em `SOURCE_AUTHORITY.md`** (sincronização 2026-12-09): a Brecha substitui o GDD v1.6.0 §56.3 e §56.8.
- **Mergeado em `main` em 2026-12-09 (PR #298, commit `7818644`), junto com o balanceamento:** Brecha, Urdidura, menu 📜 Passivas, botões do Personagem, telas de Legado e Marcas de Legado. Ruff passou e 430 testes dos arquivos afetados passaram em Postgres 16 (suíte completa não rodada). Textos em `docs/specs/ASTERION_TEXTOS_PASSIVAS_LEGADO_v0.1.0_VARIANTES.md`.
- **Decisões do autor (2026-12-09):** botão de voltar é `↩️ Retornar` (não `⬅️ Voltar`); o balanceamento de Coroas do Legado e das Marcas precisa ser revisto com o código novo (ver abaixo); Retaliação do Sentinela vai para o game-designer.
- **Falta:**
  - **Coroas:** o código cobra Legado 0 / 125 / 250 / 500 / 1.000 e remoção de Marca 500; a spec mostrava 10.000 e 5.000 como exemplo. Rever com o `systems-designer` junto com a Escala Final (item 2). Não mudar número sem aprovação.
  - **Retaliação:** feito em 2026-12-09 pela Opção 1 (só texto, sem número novo) de `docs/specs/ASTERION_SPEC_RETALIACAO_PASSIVAS_v0.1.0_PARA_APROVACAO.md`. Aberto (L5): a Barreira de Fortaleza do Bastião é 4% (GDD) ou 4,4% (código)? A tela não mostra esse número até o autor decidir.
  - **Raças:** decidir se a tela usa o texto técnico do catálogo (hoje) ou o narrativo (o `narrative-designer` escreve as 5).
  - **Regra 4.0 (ordem Dano → Duração → restante):** só a tela Passivas segue; Artes e Talentos não têm linha própria de Duração. Decidir se cria essa linha.
  - Smoke test no Telegram real e commit.

## 1. Rever as Marcas de Legado

- **Decidido em 2026-12-09 (D-PEND-04):** as 10 Marcas ficam como estão. Item encerrado, sem revisão adicional.

## 2. Balanceamento geral e números

- **Status: Escala FINAL v1.0.0 aprovada 2026-12-05; implementada no `main` (PRs #288, #289, #290; commit `06182aa` e seguintes). Verificado em 2026-12-09: migration `0071` (upgrade, downgrade e check) e testes da escala passam em Postgres 16 Linux. `round_10` sem uso removido. `oaths.py:449` e `professions.py:1569` passaram para `ceil` (D-PEND-12, 2026-12-09); o teste de receita Nareth Grau III foi atualizado (bronze 11→12, pó 5→4). Testes afetados passaram no Linux com Postgres (185). Poções R5 e R6 definidas pelo `game-designer` (spec `docs/specs/ASTERION_POCOES_R5_R6_v0.1.0.md`): "Poção de Cura da Cinza" (R5) e "do Limiar" (R6). Faltam: receita de Ofício das duas (a fonte não define) e confirmação dos nomes pelo autor (D-PEND-11). Abertos da seção 7: remedir Flagelos/Arena/Crônica.** Documentos: `docs/balance/ASTERION_ESCALA_NOVA_v1.0.0_FINAL.md` e `docs/specs/ASTERION_SPEC_PENALIDADE_MORTE_PVE_v0.2.0_FINAL.md` (Baseline Numérica v2.0, registrada em `SOURCE_AUTHORITY.md`). Os documentos `PARA_APROVACAO` abaixo ficam como histórico.
- O autor acha os números **muito altos no nível 1**. Quer uma escala melhor do Nv.1 ao Nv.60.
- Cobre atributos, dano, HP, XP, Coroas e custos.
- **Decisões 2026-12-04:** teto de ~1.000 em tudo; número quebrado sempre arredonda para cima; dificuldade Souls (Comum do mesmo nível, só com ataque básico, mata ~1 em 3 vezes); morte em PvE (Caçada em Grupo incluída) perde o XP do nível atual, recuperável vencendo o próximo combate PvE. O Beta será zerado, mas a migration deve recalcular os personagens atuais para os testadores já sentirem a diferença.
- Documentos: `docs/balance/ASTERION_AUDITORIA_ESCALA_NV1_60_v0.1.0_PARA_APROVACAO.md` (auditoria), `docs/balance/ASTERION_ESCALA_NOVA_v0.2.0_PARA_APROVACAO.md` (escala), `docs/specs/ASTERION_SPEC_PENALIDADE_MORTE_PVE_v0.1.0_PARA_APROVACAO.md` e `docs/specs/ASTERION_REVISAO_ARTES_TALENTOS_SOULSLIKE_v0.1.0_PARA_APROVACAO.md`.
- Começar com o `systems-designer`: ele audita as curvas atuais e propõe uma nova escala, sem inventar números finais sem aprovação.

## 3. Equipamentos, drops, receitas, especiais e loja

- **Status: parte "Equipamentos e drops por região" FECHADA (2026-12-07), no branch `feat/equipamentos-grupos-drops`.** Commits: `ba24474` (contrato v1.2.0, tags de grupo, armaduras), `4c68a9c` (Classe por grupo, depois revertida), `0f5e515` (tabela de drop regional), `a9f4fa7` (sem assinatura por região; Artes de disparo aceitam `ranged`), `1f7d38b` (whitelist original por Classe restaurada), `c3fc5fd` (rótulo das Artes de disparo), `7a7c683` (D8: peças legadas de armadura TDO com `template_id`, sem migration) e `cdac377` (SHA da spec de Proficiências). Continuam abertos neste item: receitas e materiais, Equipamento Lendário só de Chefe (spec própria), loja NPC e a reescala das Receitas Regionais.
- Briefing: `docs/BRIEFING_EQUIPAMENTOS_DROPS_RECEITAS_LOJA.md` (2026-12-04). **Perguntas respondidas em 2026-12-09** (D-PEND-05 a 10): especial = Lendário só de Chefe ou masmorra; loja vende Comum da região + consumíveis básicos, preço 1,5× o custo de fabricar; loja nos NPCs dos Refúgios (no Refúgio do Ocaso, na Sila); loja compra por 25%; masmorra garante 1 item ao vencer o Chefe. Próximo: spec de Equipamentos Especiais (game-designer + narrative-designer) e tabela de drops (item 4).
- Equipamentos por região, drop em monstro e masmorra, receitas e materiais, equipamentos especiais, loja NPC (equipamento e consumível, mais cara que fabricar).
- Mercado é principalmente dos jogadores (Ofícios e drops).
- Depende da escala nova (item 2). A spec de Receitas Regionais v1.0.0 está aprovada, mas não foi implementada e precisa ser reescalada.

## 4. Balancear todas as criaturas

- HP, ATQ, DEF, ações e recompensas de todas as criaturas, alinhados com a nova escala do item 2.

## 5. Refazer missões e contratos

- **Missões principais e secundárias: FEITO.** Removidas do código no commit `9676cc5` (P1–P36 e S1–S36, com telas, handlers, catálogos e testes). O Prólogo, os Locais, as Masmorras e os Chefes continuam.
- **Contratos: a verificar.** Mudaram em `b08671c` (caça diária por região) e `74c5d7c`. Falta auditar se estão de acordo com a fonte, antes de dar o item como feito.

## 6. Caçada em Grupo e sistema social de grupo (PT)

- Decisão do autor (2026-12-04): a penalidade de morte em PvE (perde o XP do nível atual, recuperável no estilo Souls) **vale também para a Caçada em Grupo**.
- Para isso, é preciso retomar o sistema social de grupo: abrir uma PT (party), convidar, formar o grupo e entrar na Caçada juntos.
- O que existe hoje: botão "Caçada em Grupo" em `src/asterion/bot/groups_ui.py:130`, handlers em `bot/groups_handlers.py`, timeout de turno da caçada em grupo (commits `ba9fe8f` e `2120948`).
- Primeiro passo: auditar o que funciona hoje no fluxo de PT e de Caçada em Grupo, e depois escrever a spec do que falta. Fazer depois da escala nova (item 2) e da penalidade de morte.

## 7. Unificar a tela de combate de todos os modos

- Pedido do autor (2026-12-04), novo: não estava na Auditoria Visual (`docs/auditoria_visual/PEDIDO_POR_FASE.md`, Fases A a E) nem nas decisões anteriores.
- Hoje, o combate do Desbravar, do Prólogo e das Masmorras mostram telas diferentes. Nas Masmorras, o botão da Arte e o do Defender **somem** quando estão em recarga.
- Regra: o botão **nunca some**. Em recarga, ele continua na tela com a ampulheta antes e a recarga entre parênteses, como `⏳ Nome da Arte (2)`.
- Um dos modos (Desbravar ou Prólogo) está mais atualizado: ele vira o molde, e **todos** os combates passam a usar esse molde: Desbravar, Prólogo, Masmorras, Caçada em Grupo, Eventos, Flagelo e PvP (Arena, Duelo, Salas).
- Primeiro passo: comparar as telas e os teclados de cada modo (arquivo:linha), dizer qual é o mais atual e propor um renderizador único de combate. Conflita com a Fase C3 (telas): começar depois que ela for mergeada.

## 8. Criar criaturas para Locais sem ocorrência de luta no Desbravar

- Pedido do autor (2026-12-08): criar criaturas em **todos** os Locais que não têm nenhuma criatura na faixa de entrada do jogador (Desbravar solo sem luta possível). Hoje, sem criatura no alcance, o Desbravar luta contra a criatura de menor `unlock_level` do Local, sem mensagem (fallback em `domain/road.py`, `_solo_pool`).
- Lista levantada em 2026-12-08 (criatura mínima e nível em que o Local fica sem criatura):
  - Terras do Ocaso: Ruínas do Vigia (5; sem criatura até o Nv.2 com o alcance +2).
  - Vale (VDE): Baixios Enredados (13; até o 12), Claustro das Raízes (15; até o 14).
  - Nareth: Posto de Nareth (**sem nenhuma criatura**), Campos Invertidos (23; até o 22), Observatório do Eixo (25; até o 24).
  - Varzeas: Hortos Hemaris (33; até o 32), Galerias de Transferência (35; até o 34).
  - Altos: Bastilha de Carga (43; até o 42).
  - Confins: Fraturas do Limiar (52; até o 51), No Central (55; até o 54).
- Ainda não verificado: se o jogador consegue escolher esses Locais nos níveis abaixo do mínimo (regras de acesso por região).
- Depois de criadas, rodar de novo o levantamento de pools vazios.
- **Status (2026-12-10):** as 10 criaturas dos Locais vazios foram implementadas (commit e93f588). Posto de Nareth segue sem criatura. Os nomes foram confirmados pelo autor. Lebre de Marco Torto e Aferidor Solto usam o kit da Sanguessuga de Turfa com materiais de Nareth.

## 9. Equilíbrio de combate: pendências depois do §2.3 (PR #296)

Contexto: o inimigo das Terras do Ocaso passou a sair pelo §2.3 (`clamp(referência + k, unlock, max)`). Medição de ataque básico, Comum Nv.1, kit do §3.3: 46% de morte, contra 41% do doc. Ver `docs/balance/ASTERION_ESCALA_NOVA_v1.0.0_FINAL.md`.

- **Dano de 20 por golpe do trace original, não explicado.** Pela fórmula (`domain/combat_math.py:319-342`), o Cão Nv.3 com ATQ 16 contra DEF 9 dá cerca de 8. Em outro teste, o primeiro golpe tirou 3. Falta um log de combate completo que feche a conta (fórmula, mitigação, bloqueio, Postura de Ferro).
- **Medir com Artes, defesa e consumíveis.** A medição atual é só de ataque básico, e com Artes a morte na Estrada ficou perto de 30%. Falta uma medição com o jogo real (Artes, Defender, Poção).
- **Raça do personagem de teste.** Os testes usam Remanescente (+1,5% em tudo). O §3.3 pede raça neutra. Pequena diferença, mas a medição não está exatamente no protocolo do doc.
- **Derrota com zero ações não existe no Desbravar.** `road.py` passa `player_first=True`, então o jogador sempre age primeiro. O teste `test_opening_defeat...` foi reescrito para jogar até a derrota. Decidir se o desenho quer ou não uma abertura do inimigo.
- **Locais sem criatura no alcance.** Hoje o pool vazio cai nas criaturas de menor `unlock_level` do Local (sem mensagem, conforme pedido). Ver a seção 8 para a lista e a criação das criaturas.
- **Acesso aos Locais abaixo do nível mínimo.** Não verificado se o jogador consegue escolher um Local onde o pool está vazio no nível dele (Explorar revela Locais "sem verificar nível", `SOURCE_AUTHORITY.md:193`).
- **Testes de telemetria com criatura fixa.** A fixture fixa o Cão e o nível k=0 para o desfecho ser previsível. Isso precisa ser revisto se a medição de telemetria virar um critério de balanceamento.
- **Lint do repositório: resolvido no escopo do CI.** `ruff check src tests` passa (conferido em 2026-12-09). O `ruff check .` da pasta inteira ainda acusa 4500 erros, mas quase tudo está em arquivos fora do Git (ZIPs, `claude-home/`, `projeto-claude/`, etc.), que o CI não roda.

---

**Ordem sugerida:** 0 → 2 → 4 → 3 → 1 → 5. A escala de números (2) vem antes de criaturas e equipamentos, porque eles dependem dela. O autor decide a ordem final.
