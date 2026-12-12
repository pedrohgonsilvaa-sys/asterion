# Pendências do Asterion

Coisas que o autor quer fazer, mas **não agora**. Para retomar, abra uma conversa e diga:
**"quero implementar o que está pendente"**. Aí o Claude lê este arquivo e mostra a lista.

Atualize o status quando um item começar ou terminar. Itens concluídos e já no jogo saem da lista.

---

## 0. Em andamento: spec de Recursos de Classe e Passivas

- **Arquivo:** `docs/specs/ASTERION_SPEC_RECURSOS_DE_CLASSE_E_MENU_PASSIVAS_v0.2.0_PARA_APROVACAO.md`
- **Já no `main`:** PR #298 (commit `7818644`): Brecha, Urdidura, menu 📜 Passivas, botões do Personagem, telas de Legado e Marcas de Legado. Textos em `docs/specs/ASTERION_TEXTOS_PASSIVAS_LEGADO_v0.1.0_VARIANTES.md`.
- **Decisões já tomadas (2026-12-09):** D-PEND-01 a 03 (Legado, Marcas, Caminho no Nível 10); botão de voltar é `↩️ Retornar`; Retaliação do Sentinela feita pela Opção 1 (só texto).
- **Falta:**
  - **Coroas:** o código cobra Legado 0 / 125 / 250 / 500 / 1.000 e remoção de Marca 500; a spec mostrava 10.000 e 5.000. Rever com o `systems-designer`. Não mudar número sem aprovação.
  - **Barreira de Fortaleza do Bastião:** 4% (GDD) ou 4,4% (código)? Decisão do autor.
  - **Raças:** texto técnico do catálogo (hoje) ou narrativo (o `narrative-designer` escreve as 5). Decisão do autor.
  - **Regra 4.0 (ordem Dano → Duração → restante):** Artes e Talentos não têm linha de Duração. Decidir se cria.
  - Smoke test no Telegram real.

## 2. Balanceamento geral e números

- **Escala FINAL v1.0.0:** implementada no `main` (PRs #288, #289, #290 e migration `0071`).
- **Falta:**
  - **Poções R5 e R6:** receita de Ofício das duas (a fonte não define) e confirmação dos nomes "Poção de Cura da Cinza" e "do Limiar" pelo autor (D-PEND-11). Spec: `docs/specs/ASTERION_POCOES_R5_R6_v0.1.0.md`.
  - **Remedir Flagelos, Arena e Crônica** com a escala nova.

## 3. Equipamentos, drops, receitas, especiais e loja

- **Já fechado:** equipamentos e drops por região (branch `feat/equipamentos-grupos-drops`, 2026-12-07).
- **Falta:**
  - **Receitas Regionais:** a spec v1.0.0 está aprovada, mas não foi implementada nem reescalada.
  - **Equipamento Especial:** spec própria (`game-designer` + `narrative-designer`). Regra já decidida: Lendário só de Chefe ou masmorra.
  - **Loja NPC nos Refúgios:** não implementada. O `shop_ui.py` atual é da tela "Apoiar Asterion", não uma loja de NPC. Regras já decididas (D-PEND-05 a 10): Comum da região + consumíveis básicos, preço 1,5× o custo de fabricar, compra por 25%.
  - **Tabela de drops:** ver item 4.
- Briefing: `docs/BRIEFING_EQUIPAMENTOS_DROPS_RECEITAS_LOJA.md`.

## 4. Balancear todas as criaturas

- **Já feito:** calibração do dano e da barreira de 87 criaturas para a meta de morte de cada categoria (commit `62b7d15`, no `main` via PR #302).
- **Falta:**
  - **Incomuns** e **criaturas dependentes de campanha**, Crônica (cr01) e Flagelos, que ficaram fora da meta.
  - **Meta de Recursos (decidida em 2026-12-10: 25% com 1 Poção, Escala FINAL §2.10).** A medição de kits usava 3 Poções e meta de 9%; ela vira só comparação interna. Falta medir todas as Comuns com 1 Poção e recalibrar os kits que ficaram abaixo da meta. Caso de referência: Pombo de Selo (Bastilha de Carga), 0% com 3 Poções nos níveis 43 e 47 (Lagarto de Escória: 0,0% e 0,1%).
  - **Medição das 10 criaturas dos Locais vazios: feita.** Antes/depois da troca do kit de Nareth: 32 de 40 linhas idênticas, só Lebre de Marco Torto e Aferidor Solto mudaram (ataque básico no nível 21: 10% → 40%). Registrado no PR #304.
  - **Pombo de Selo: kit da Sanguessuga Pálida (Confins), decisão do autor (opção D, 2026-12-10).** Medido com 1 Poção e 200 execuções: básico 30,8% (Nv.41) e 38,3% (Nv.44); recursos 15,7% e 22,8%. O kit do Lagarto (com barreira) dava recursos abaixo de 3%. Falta confirmar as metas propostas de 15–35% (recursos) e 24–44% (básico) e recalibrar as outras criaturas listadas na proposta de recalibração.

## 5. Refazer missões e contratos

- **Missões principais e secundárias: FEITO.** Removidas do código no commit `9676cc5`.
- **Contratos: auditoria feita em 2026-12-09** (`docs/audits/AUDITORIA_CONTRATOS_2026-12-09.md`). Falta:
  - alvos de Caça (3 criaturas) e limite de 3 aceites por dia: conferem com a proposta vigente (`docs/audits/AUDITORIA_CONTRATOS_PONTOS_PENDENTES_2026-12-10.md`);
  - Coleta: não existe no código e saiu do escopo diário na proposta;
  - `CON_TDO_02` e `CON_PDN_02` não existem no código; a proposta vigente paga só XP e Coroas, sem Material. Sem divergência a corrigir;
  - **base da faixa de 20–30%: decidida pelo autor (2026-12-10): opção A, mistura real do pool de Caçada da região (pesos de cada criatura) × 3 criaturas.** Resultado atual: XP entre 0,9× (R1) e 7,2× (R6) da base; Coroas entre 0,7× e 1,2×. Nenhum perfil está em 20–30%. Falta: (a) o autor dizer se os 20–30% são o total do contrato ou um bônus, e se aceita o corte de XP; (b) recalcular os valores propostos com o código (`docs/balance/PROPOSTA_BASE_RECOMPENSA_CONTRATOS_v0.1.0.md`);
  - a v1.0.0 diz 3 contratos ativos; a proposta vigente diz 3 aceites por dia, sem limite de ativos. O código segue a proposta. Falta o autor confirmar qual vale;
  - sincronizar `SOURCE_AUTHORITY.md` com a caça diária e o teto de 3 por dia (a decisão já foi aprovada).

## 6. Caçada em Grupo e sistema social de grupo (PT)

- Decisão do autor (2026-12-04): a penalidade de morte em PvE vale também para a Caçada em Grupo.
- **Já existe no código:** convite, aceitar e recusar de grupo (`application/groups.py`), botão "Caçada em Grupo" (`bot/groups_ui.py`) e timeout de turno da caçada.
- **Falta:** a spec `docs/specs/SPEC_PARTY_E_CONTEUDO_EM_GRUPO.md` está em rascunho, com itens **[A DEFINIR]** sem decisão. Depois da decisão, aplicar a penalidade de morte na Caçada em Grupo.

## 7. Unificar a tela de combate de todos os modos

- Pedido do autor (2026-12-04). Hoje, o combate do Desbravar, do Prólogo e das Masmorras mostra telas diferentes. Nas Masmorras, o botão da Arte e o do Defender somem em recarga.
- Regra: o botão **nunca some**. Em recarga, continua com a ampulheta e a recarga entre parênteses, como `⏳ Nome da Arte (2)`.
- Não encontrei um renderizador único de combate no código. Primeiro passo: comparar as telas dos modos e propor o molde.
- Conflita com a Fase C3 (telas): começar depois que ela for mergeada.

## 8. Criar criaturas para Locais sem ocorrência de luta no Desbravar

- **Já feito:** 10 criaturas Comum criadas para os Locais vazios (commit `e93f588`), com nomes confirmados pelo autor. Posto de Nareth segue sem criatura, como decidido.
- **Falta:**
  - rodar de novo o levantamento de pools vazios;
  - confirmar se o jogador consegue escolher esses Locais nos níveis abaixo do mínimo (regras de acesso por região; ainda não verificado).

## 9. Equilíbrio de combate: pendências depois do §2.3 (PR #296)

Contexto: o inimigo das Terras do Ocaso passou a sair pelo §2.3 (`clamp(referência + k, unlock, max)`). Medição de ataque básico, Comum Nv.1, kit do §3.3: 46% de morte, contra 41% do doc. Ver `docs/balance/ASTERION_ESCALA_NOVA_v1.0.0_FINAL.md`.

- **Dano de 20 por golpe do trace original, não explicado.** Pela fórmula (`domain/combat_math.py:319-342`), o Cão Nv.3 com ATQ 16 contra DEF 9 dá cerca de 8. Falta um log de combate completo que feche a conta.
- **Medir com Artes, defesa e consumíveis.** A medição atual é só de ataque básico.
- **Raça do personagem de teste.** Os testes usam Remanescente (+1,5% em tudo). O §3.3 pede raça neutra.
- **Derrota com zero ações não existe no Desbravar.** `road.py` passa `player_first=True`. Decidir se o desenho quer uma abertura do inimigo.
- **Acesso aos Locais abaixo do nível mínimo.** Não verificado (ver item 8).
- **Testes de telemetria com criatura fixa.** A fixture fixa o Cão e o nível k=0. Revisar se a telemetria virar critério de balanceamento.

## 10. Pendências de processo (PRs e commits)

- **PR #304** (`fix/nareth-kit-e-testes`): troca do kit de Nareth, barreira do Pombo, teste de NPC, status da seção 8, script `ids`/`SIM_POTIONS`. Falta: merge, com confirmação do autor.
- **Teste de contagem de NPCs** (PR #304): o teste passou a contar os arquivos em `assets/npcs`, em vez do número fixo 30. Falta o autor aceitar essa mudança.
- **`PENDENCIAS.md` e `scripts/sim_criaturas_morte.py`:** alterações não commitadas no branch `fix/nareth-kit-e-testes`, com a decisão de meta de Recursos e o modo `SIM_POTIONS`. Falta commit e push, com confirmação do autor.

---

**Ordem sugerida:** 0 → 2 → 4 → 3 → 5. A escala de números (2) vem antes de criaturas e equipamentos, porque eles dependem dela. O autor decide a ordem final.
