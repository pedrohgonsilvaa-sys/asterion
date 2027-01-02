# Registro de decisões do autor

Este arquivo é o **diário de decisões** do projeto. Cada decisão tem data, texto e o que ela muda. Regras de uso:

- Só se **acrescenta**. Decisão antiga não é apagada nem reescrita. Se uma decisão nova mudar uma antiga, a nova diz qual substitui e a antiga ganha a marca "substituída por".
- Este arquivo **registra**, não promove. Quem escolhe a versão válida de cada documento continua sendo o `SOURCE_AUTHORITY.md`.
- Número, regra ou conteúdo que o autor ainda não aprovou **não entra aqui**. O que falta decidir fica em "Pendências abertas".

## Decisões anteriores que continuam valendo

Resumo de decisões já registradas em outros arquivos. O texto completo continua nos arquivos de origem, que não foram alterados.

| Data | Decisão | Onde está o texto |
|---|---|---|
| 2026-11-11 | Bíblia Canônica v4.0.7 rege Lore, identidades, NPCs e limites (substitui a v3.0 e, por sucessão, a v3.2 e a v3.3). | `SOURCE_AUTHORITY.md` |
| 2026-11-12 | Coop de Missão é exclusivo de Chefes; objetivos comuns, Elites e encontros roteirizados são Solo. Sobrescreve o GDD v1.6.0 §51.3/§55.1. | `SOURCE_AUTHORITY.md`, seção "Camada narrativa" |
| 2026-11-12 | Sistema de Ação × Consequência v1.0.0 rege as 72 Missões; `rapport_state` fica `neutral` até o autor definir as transições; textos de reação seguem a v1.0.1, subordinados ao contrato. | `SOURCE_AUTHORITY.md`, seção "Camada narrativa" |
| 2026-11-12 | TDO v1.0.17 adotada (resolve a divergência com a v1.0.16). | `PLANO_DE_ACAO.md`, Trilha C |
| 2026-11-12 | Balanceamento dos kits da Crônica (C6) fechado sem mudar valores; ajuste fino de TTK fica para a telemetria do Beta. | `HANDOFF.md` §8 item 4 |
| 2026-11-13 | GDD Estrutural v1.7.0 e Contrato de Weapon Metadata v1.1.0 viram a fonte vigente (depois, v1.7.1 e v1.1.1 conforme o índice). | `SOURCE_AUTHORITY.md` |
| 2026-11-13 | Contratos Regionais: lacunas de design e balanceamento fechadas na v1.0.0 (existe no código; a flag segue desligada). | `SOURCE_AUTHORITY.md`, `docs/specs/ASTERION_CONTRATOS_REGIONAIS_DECISOES_FECHADAS_v1_0_0.md` |
| 2026-11-13 | Fase 2E: 3 pendências de Game Design aprovadas, mas o pacote v1.9.x segue **candidato e não canônico**; importação, migration, flag, merge e deploy continuam NO-GO. | `docs/FASE2E_DECISOES_GD_2026-11-13.md` |
| 2026-11-13 | Proficiências de arma: arma inicial Comum, Treinador no Refúgio do Ocaso, Maça como Arma do Contrapeso. | `SOURCE_AUTHORITY.md`, seção "Proficiências de Armas" |
| 2026-11-14 | Armaduras regionais ficam só como nome (sem `armor_class` nem efeito) até o autor aprovar efeitos, Treinador e tabela de templates antigos. | `HANDOFF.md` §9 item 8 |
| Antes de 2026-11-11 | Monetização (§35): Patrono R$ 14,90 e Passe R$ 24,90; entra por último. | `HANDOFF.md` §9 item 6, `PLANO_DE_ACAO.md` |

---

## 2026-11-14 — Bloco 1 do Beta

O autor fechou as decisões abaixo para o Beta. Nenhuma delas altera código por si só; o trabalho de cada uma está planejado em etapas e depende de autorização (ver "Próximos passos").

### D-BETA-01 — Gênero e catálogo de assets

- Gênero **entra no Beta**.
- O modelo de gênero do Beta é **masculino/feminino**. Isso descreve a versão Beta e **não impede** uma expansão futura por nova migration.
- A migration `0051`, o `asset_catalog.py` e o `tests/test_asset_catalog.py` devem entrar **juntos no mesmo PR**.
- Critérios de validação do QA antes do merge:
  1. `alembic upgrade head` → `downgrade` → `upgrade` sem erro;
  2. `alembic check` limpo;
  3. testes passando (banco de teste ligado, pois teste pulado não conta);
  4. Ruff limpo;
  5. personagem antigo com `gender = NULL` continua funcionando.
- A **procedência e a licença dos assets** devem ser verificadas pelo QA antes do merge.

### D-BETA-02 — Prólogo e Contratos

- **Documento A (Prólogo): APROVADO COM AJUSTES** (`docs/specs/ASTERION_DECISOES_PROLOGO_E_CONTRATOS_v1_0_0.md`, parte A do arquivo; a parte B é o Documento B). Definição oficial, dada pelo autor em 2026-11-14:
  - **2 escolhas** no Prólogo, com **3 opções** cada.
  - **6 reações** de Alda/Oren (os 6 ganchos do documento: cada escolha tem uma reação em P1, S1 e S5).
  - O `choice_id` de cada escolha deve ser compatível com o contrato oficial da spec Ação × Consequência.
  - Cada escolha deve ter `future_hook`.
  - O Prólogo **não concede XP nem Coroas e não inicia combate**.
  - `rapport_state` permanece `neutral` no Beta.
  - Os textos finais continuam **sujeitos à aprovação do autor**.
  - Regra já escrita no contrato: nenhuma camada nova cria memória sem registrar o `choice_id` ou `future_hook` nele. Integração ao contrato: Etapa 3 do plano, ainda não feita.
- **Documento B (Contratos Regionais): fica para depois do Beta.**

### D-BETA-03 — Beta fechado e "Dia 1"

- Data-alvo do Beta fechado: **05/12/2026**. É um **alvo de desenvolvimento**, não uma promessa pública.
- "Dia 1 do lançamento" significa o **lançamento público**, e não o início do Beta fechado.
- O Beta pode funcionar **sem iniciar a temporada competitiva da Crônica**.

### D-BETA-04 — Telemetria de TTK

- Criar telemetria mínima de TTK (tempo para derrotar, *time to kill*) **antes** do Beta.
- Registrar, no mínimo: duração do combate, quantidade de ações, criatura, região, dificuldade e resultado.
- Objetivo: permitir ajuste de balanceamento depois, com dados reais do Beta (cumpre o "ajuste fino de TTK fica para a telemetria do Beta" da decisão C6).

### D-BETA-05 — Conteúdo dos catálogos

- O Beta cobre as **6 regiões**.
- Conteúdo **mínimo**: 6 Eventos (1 por região), 4 Provações, 4 Rotas.
- **Eventos**: o autor quer **criar criaturas novas** quando isso melhorar o conteúdo. Não se limita a criaturas existentes.
  - Narrative Designer: identidade e lore das criaturas novas.
  - Game Designer: perfil e ações.
  - Systems Designer: valida regras e balanceamento.
  - Autor: aprova o conteúdo narrativo/conceitual.
  - QA: valida a implementação.
- **Provações e Rotas**: sempre que possível, reaproveitam criaturas existentes, para reduzir escopo.

### D-BETA-06 — Smoke test

- Smoke test **interno**, no **bot de staging**.
- O autor participa da execução do fluxo principal.
- O QA prepara e acompanha o checklist.
- **Não abrir teste externo** antes da validação interna.

### D-BETA-07 — Lore e textos

- **Auditoria completa da Crônica contra a Bíblia v4.0.7** antes do Beta fechado.
- Ordem: o Narrative Designer audita primeiro. Cada achado traz **arquivo, linha, trecho, regra da Bíblia, problema e correção**.
- O autor faz a aprovação final dos textos canônicos e do tom. O Programmer aplica as correções. O QA valida.
- O `flavor_catalog.py` entra nessa revisão.
- A proposta **v0.2 da Crônica NÃO** é promovida agora ao `SOURCE_AUTHORITY.md`. Só se promove uma versão **revisada e aprovada**.

### Etapa 3a — Documento A no contrato (2026-11-14)

Decisões do autor para a implementação:

1. Os 6 textos de reação entram **literalmente** como estão no Documento A, em terceira pessoa, marcados como **rascunho sujeito à aprovação final do autor**.
2. Gancho **baseado na memória do personagem** (`basis = character_memory`): nada é gravado em Alda ou Oren.
3. `FutureHook` ganha `when_option`: cada opção tem exatamente 1 reação (1:1).
4. IDs mantidos: `PRO_choice_aftermath` e `PRO_choice_first_fire`. `rapport_state` segue `neutral`.
5. Os 72 nós oficiais não mudam (catálogo regerado byte a byte igual).
6. `SOURCE_AUTHORITY.md` registra só a aprovação do Documento A; a Crônica v0.2 continua sem promoção.
7. A Etapa 3b (mostrar as reações nas cenas P1, S1 e S5) **não** foi implementada e depende de nova autorização.

### Etapa 4b — Telemetria de TTK (2026-11-14)

Decisões do autor para a implementação (detalhes em `docs/TTK_DESENHO.md`):

1. Fontes: Caçada Manual (`hunt_manual`), Ronda de Caça (`round_auto`, todos os encontros) e expiração/abandono. Eventos Públicos, Provações, Missões, Masmorras, PvP e PvPvE ficam fora; Eventos e Provações podem entrar numa segunda entrega. Os dois `source` nunca se misturam.
2. Sem campo `difficulty`: usar `creature_category`, `player_level` e `enemy_level` (desnível calculado na consulta).
3. `player_actions` (ações válidas do jogador, consumíveis incluídos) é o proxy observável do Beta. **Não** é automaticamente as "ações equivalentes" do GDD; a referência de 12–18 do Chefe é só referência, sem aprovado/reprovado automático.
4. Duração é auxiliar; ações e rodadas são a métrica principal.
5. Retenção: durante todo o Beta; depois de encerrada a análise, mais 90 dias e então remover.
6. Versionamento sem mexer no `pyproject.toml`: `build_version` (`ASTERION_BUILD_VERSION`) e `ruleset_version` (o `Combat.ruleset` já existente).
7. Chave `ASTERION_TTK_TELEMETRY` (padrão desligada).

### Pendências abertas (nada disto foi inventado; precisa do autor)

1. ~~Ajustes do Documento A.~~ Resolvido em 2026-11-14: a definição oficial está em D-BETA-02. Falta só conferir, na Etapa 3, que o texto do documento bate com ela (por exemplo, os `choice_id` hoje são `PRO_choice_aftermath` e `PRO_choice_first_fire`; o contrato e o catálogo ainda não os conhecem).
2. **Criaturas novas dos Eventos.** Nomes, perfil, ações e números não existem ainda. Nada será inventado: seguem o fluxo da D-BETA-05.
3. **Staging (busca feita em 2026-11-14).** Procurei no código, docs, CI (`.github/workflows`), `docker-compose*.yml`, `Caddyfile`, `.env.example`, `scripts/` e no histórico do Git. **Não existe bot nem ambiente de staging definido.** A única menção é a auditoria `GLOBAL-AUD-028` (docs/audits), que recomenda criar um bot de teste separado e diz que não havia staging. Nada foi criado nem alterado. O autor precisa dizer se o bot de staging existe fora do repositório ou se será criado depois; isso bloqueia o smoke test (D-BETA-06).
4. **Data do Dia 1.** A data do Dia 1 da Crônica continua configurável e **indefinida**. A D-BETA-03 só fixa o significado da expressão.

### Divergências encontradas entre estas decisões e o estado do repositório

Registradas em 2026-11-14. As de `HANDOFF.md`, `PLANO_DE_ACAO.md` e `BRIEFING_CONTEUDO.md` foram corrigidas na Etapa 1; as demais seguem abertas.

- **Gênero já está na `main`.** A migration `20261113_0051_character_gender.py` (commit `ee11812`) e o `src/asterion/bot/asset_catalog.py` (commit `cad7167`) já estão em `origin/main`, e as migrations `0052` e `0053` já foram empilhadas sobre a `0051`. Já a decisão pede os três arquivos "juntos no mesmo PR". Por isso, a decisão vira **gate de validação do QA sobre o que já está na `main`** (e correção por novo PR se algo falhar), e não um PR novo de implementação. O `HANDOFF.md` §9 item 7 ainda diz que gênero e imagens estão "em andamento"; está desatualizado.
- **Catálogos já têm mais que o mínimo.** O `HANDOFF.md` §9 item 4 diz que o catálogo já tem 5 Rotas, 11 Provações e 6 Eventos Públicos. O mínimo do Beta (6/4/4) já é atingido em quantidade; o que muda é a decisão de **criar criaturas novas para os Eventos** e a validação do QA. Falta confirmar no código quais criaturas os 6 Eventos usam hoje.
- **"Dia 1".** O `PLANO_DE_ACAO.md` e o `BRIEFING_CONTEUDO.md` falam do Dia 1 da Crônica como "depois de algumas semanas do Beta". Isso é compatível com a D-BETA-03, mas os textos precisam usar a mesma palavra ("lançamento público").

### Próximos passos

Etapa 1 (só documentação) autorizada e feita em 2026-11-14: `DECISIONS.md`, `HANDOFF.md` (§9 itens 4 e 7), `docs/PLANO_DE_ACAO.md` e `docs/BRIEFING_CONTEUDO.md`. A Etapa 3a (Documento A no contrato) foi feita em 2026-11-14; as Etapas 3b, 4, 5, 6 e 7 aguardam autorização (a Etapa 2 foi absorvida pela 3a no que toca ao Documento A). Nenhum código, migration ou teste foi alterado.

## 2026-12-09 — Decisões do autor sobre as pendências

Respostas do autor ao lote de perguntas (`docs/PENDENCIAS.md`). Cada item registra a resposta dada.

### Recursos de Classe e Passivas (item 0)
- **D-PEND-01:** aprovadas as 6 descrições por Legado atual (spec, seção 4.5).
- **D-PEND-02:** aprovadas as telas das Marcas de Legado (seção 4.6).
- **D-PEND-03:** o Caminho é liberado no **Nível 10**.

### Marcas de Legado (item 1)
- **D-PEND-04:** as 10 Marcas ficam como estão. Não há corte nem mudança.

### Equipamentos, receitas e loja (item 3)
- **D-PEND-05:** "especial" é raridade acima de Épico (Lendário), só por drop de Chefe ou de masmorra, sem receita e sem venda na loja, com efeito próprio. Pode ser vendido entre jogadores.
- **D-PEND-06:** a loja vende só equipamento Comum da região onde fica, mais consumíveis básicos.
- **D-PEND-07:** preço da loja = 1,5× o custo de fabricar (materiais + taxa), arredondado para cima.
- **D-PEND-08:** a loja fica nos NPCs dos Refúgios. No Refúgio do Ocaso, fica na Sila.
- **D-PEND-09:** a loja compra itens do jogador por 25% do preço de venda.
- **D-PEND-10:** drop de equipamento tem chance por categoria de criatura (Comum baixa, Chefe alta). A masmorra garante 1 item da região ao vencer o Chefe.

### Balanceamento (itens 2 e 4)
- **D-PEND-11:** Poções de Cura das Regiões 5 e 6 não foram definidas pelo autor. Ficam com o game-designer (o autor pediu para decidir com ele).
- **D-PEND-12:** `oaths.py:449` (média de nível da Provação) e `professions.py:1569` (divisão de materiais) passam para `ceil` (arredonda sempre para cima), como manda a escala.

### Balanceamento: runas (2026-12-12)
- **D-PEND-13:** a Runa Desvio (Esquiva) mantém 0,25 p.p. em Rara, Épica e Lendária nos Graus 1 e 3, pela regra Q(Grau) com arredondamento de 0,25 p.p. e mínimo (GDD v1.8.0 §49.8; Escala Nova v1.0.0). Sem número novo.

### Loja da Sila: venda de itens do jogador (2026-12-22)
- **D-PEND-14:** a Sila compra itens não vinculados a 25% do valor de referência, arredondado para cima. Para o que se fabrica, a referência é 1,5× (materiais × P + taxa da receita); P por região é o da D-PEND-07, Fragmento vale 2× P e Catalisador 4× P. Vale para Materiais, Runas, Encantamentos, Receitas (mesmo valor do item que ensinam) e as poções de Vigor, Proteção, Dissipador e Resguardo. Cura, Antídoto e Purificação seguem a D-PEND-09.
- **D-PEND-15:** não se vende item vestido, vinculado, travado, favoritado, aprimorado ou com Runa ou Encantamento, nem Núcleo, material especial ou de Flagelo, nem peça Lendária ou Mítica.
- **D-PEND-16:** o estoque de equipamentos da Sila é de 3 unidades de cada, renovado a cada dia.

### Dádiva Diária e Classificação (Pedro, 2026-12-25)
- **D-PEND-17:** a Dádiva Diária vale por personagem, e não mais por conta (substitui o escopo "conta + servidor" do GDD §32.1). Personagem novo começa no Dia 1, mesmo que o anterior, apagado, já tenha resgatado no dia.
- **D-PEND-18:** nas listas que usam o Nível, o Legado vem antes: Legado I no Nv. 1 fica acima de qualquer Nível sem Legado. O XP desempata.
- **D-PEND-19** (Pedro, 2026-12-25): os materiais e o Pó de Têmpera da Dádiva Diária seguem o Nível do personagem, e não a Região onde ele está (substitui a decisão de 2026-11-08 só para a Dádiva). Faixas de 10 Níveis, as mesmas do Grau do Pó de Têmpera. A tela não mostra a faixa. Dia ainda não resgatado aparece com ⬜️.

## 2026-12-25 — Recompensa do Flagelo

- O mínimo para receber a recompensa do Flagelo cai de 3 para 1 ponto de participação: basta causar dano, curar, proteger ou aplicar um efeito. Substitui o §5 da especificação final dos Flagelos.
- Na queda do Flagelo, cada participante premiado recebe uma mensagem privada com a recompensa, e o aviso no grupo da comunidade mostra a recompensa e quem levou o item do set.

## 2026-12-25 — Conferência da lista de itens

O autor deixou a escolha com o Claude ("pode fazer o que você achar melhor").

- O relicário Raro da Pedreira do Contrapeso passa a se chamar "Relicário da Pedra-Lastro". "Relicário do Peso Suspenso" fica só para o Lendário do Flagelo Korvann. Substitui a decisão #49 dos Flagelos; os IDs não mudam.
- A receita "Eco do Vigia Partido" passa a declarar o Encantamento de mesmo nome, que já era o entregue na fabricação. Atributo e valor não mudam.
- "Dissipador" e "Preparado de Resguardo" ganham Região (pedido do autor): Vales dos Enforcados, Grau II, 10 Coroas; e Planícies de Nareth, Grau III, 17 Coroas. A escolha das Regiões foi do Claude: são as primeiras que ainda não tinham cada um. Taxas pela Escala nova §2.9. Substitui os Graus mínimos anteriores (III e IV). Os IDs mudaram, e ninguém tinha os itens.
- Masmorra não entrega mais os 12 Lendários próprios: o sorteio Lendário dá a peça da Região. As definições e os efeitos saíram do código. Substitui a D-PEND-05 no que toca à Masmorra.
- As 12 peças de receita especial das masmorras foram desligadas: não caem nem se fabricam. Os 6 Encantamentos de Chefe continuam. Um conjunto novo fica para depois.
- A arma "Faca" passa a se chamar "Adaga de Arremesso". Os IDs não mudam.
- Precisão aparece como "PRE" em todas as telas. A chave gravada continua "PER".

## 2026-12-25 — Conjuntos completos dos Flagelos

- Cada Flagelo passa de 9 para 42 peças: as 20 armas, as 16 armaduras (Veste, Leve, Média e Pesada) e as 6 joias. Toda peça leva o nome do Flagelo ("Espada de Varkhenn", "Orbe de Varkhenn"). Substitui os nomes do §11 da especificação final.
- Nenhum número novo: raridade, SW e custo da receita seguem a tabela por posição que já existia. Veste e Leve são do Curteiro; Média e Pesada, do Ferreiro, como nas peças regionais.
- O sorteio continua igual para todas as peças do conjunto (agora 1 em 42). As 54 originais mantêm IDs e textos. A antiga "Guarda", cujo texto já descrevia um escudo, passa a ser o Escudo.
- A Adaga de Arremesso tem tipo próprio nas telas.
- Esta regra de nome substitui a exceção do "Relicário do Peso Suspenso" acima: o de Korvann agora é "Relicário de Korvann".

## 2026-12-25 — Flagelo: raridade, receitas e chance (etapa 1)

- A chance de Receita do Flagelo cai de 25% para 10% por morte.
- O equipamento que cai sorteia a raridade: 20% Raro, 60% Épico, 19% Lendário, 1% Mítico. Peça de Torso não tem Mítico (GDD §24.6): o sorteio Mítico dá Lendário.
- A Receita aprendida do Flagelo fabrica Épico, Lendário (Ofício 16) e Mítico (Ofício 26); Torso só Épico e Lendário. Custos do GDD §49.11.
- Fator da taxa em Coroas do Mítico: 1,50 (decisão do autor; o GDD não definia).

## 2026-12-28 — Itens, cinto de frascos e Ofícios v0.2.0 (aprovada inteira)

O autor aprovou a proposta `docs/specs/ASTERION_ITENS_CINTO_E_OFICIOS_v0.2.0_PARA_APROVACAO.md` inteira. Ela é programada em etapas (§10). **Etapa 1, programada:**

- Cinto com 3 espaços (o banco aceita até 10; o que abre espaços vem na etapa 2). O limite de frascos da luta é o cinto. Usar gasta o turno e não vale em dois turnos seguidos, como antes.
- O jogador monta uma vez. O cinto se enche com a bolsa quando a luta termina e no Descansar; na Masmorra, entre as lutas; no Flagelo e na Ruptura, depois de uma derrota. Falta frasco: espaço vazio e aviso, sem troca automática.
- A força e o nível exigido vêm da Região do frasco (tabelas do §2, em `domain/consumables.py`).
- Entre jogadores: até 3 frascos por luta, só 1 de cura; cura e Barreira valem 50%; o frasco usado é gasto, também na Arena.
- Todo item que exige nível mostra "Nível"; quem está abaixo lê "Requer nível N".

Escolhas de implementação, que a proposta não detalhava:

- Quem nunca montou o cinto recebe a montagem automática: as Poções de Cura mais fortes que o nível permite. Assim ninguém entra em luta com o cinto vazio sem querer.
- O Juramento inteiro (3 etapas) conta como uma luta só, e a Ruptura também: o cinto não se enche entre as etapas ou os Núcleos.
- Sair do Flagelo encerra a luta daquele jogador, então o cinto se enche, como na derrota (a espera para voltar é a mesma).
- Ajuste mínimo dos Chefes (§10): as poções das Regiões altas curam mais, então o ATQ do Chefe sobe na mesma medida (`balance.belt_attack`): +0% na Região 1 até +18% na 6 em covis e Juramento, e metade disso na Expedição. Nas Masmorras da Região 2 em diante, quem entra sozinho enfrenta inimigos com +30% de ATQ (`balance.DUNGEON_BELT_SOLO_ATTACK`), porque o cinto se enche entre as salas; em grupo nada muda. Os números finos ficam para o balanceamento geral.
- Nenhum dado existente é convertido: as poções continuam na bolsa, e a migração `20261228_0091` só cria colunas.

**Substitui:** os limites de 3 por luta e de 6 na Masmorra; a proibição de consumíveis em PvP; a Poção de Cura fixa em 22%; a decisão de 2026-12-15 de esconder o Nível na recompensa da Masmorra. O limite de 1 Poção de Vigor por dia, os níveis de Ofício 10/16/26 e o vínculo por material só mudam nas etapas 2 e 3.

**Etapa 2, programada em 2026-12-28:** misturas, óleos, arremessáveis, Frasco Reforçado e Odre de Vigor. Os efeitos são os do §2. Custos aprovados pelo autor, que a proposta não trazia (taxa em Coroas da Região 1 à 6; materiais por unidade):

- Raro: 8 a 30, com 3 ervas e 3 resíduos. Épico: 12 a 45, com 4 e 4 e 1 Pó de Têmpera. Lendário: 18 a 70, com 5 e 5 e 1 Catalisador. Mítico: 25 a 100, com 6 e 6 e 2 Catalisadores.
- Frasco Reforçado, do 4º ao 10º espaço: 25, 40, 55, 70, 85, 100 e 200, com 10 ervas e 10 resíduos, e 2 Catalisadores do 6º em diante. Loja NPC: 50 (4º) e 80 (5º).
- Odre de Vigor, da 2ª à 10ª poção: 25, 40, 40, 55, 55, 70, 70, 85 e 100, com 8 ervas, 6 resíduos e 1 Catalisador.

Escolhas de implementação da etapa 2:

- A loja NPC vende 1 Frasco Reforçado de cada por dia.
- A DEF perdida com a Fúria não pode ser removida por Purificação nem por Pureza.
- Cinza Cegante e Quebra-Guarda valem metade também contra o Flagelo e os Núcleos da Ruptura marcados como Chefe.
- Na Ruptura, os acúmulos de óleo e de frasco viram dano na hora, porque lá os inimigos não guardam dano contínuo. No Flagelo e na Ruptura, o arremessável acerta o primeiro inimigo vivo.
- Ajuste mínimo dos Chefes: cada espaço de cinto que o nível já permite abrir, do 4º ao 10º, soma 2% de ATQ ao Chefe em covis e Juramento (`balance.BELT_SLOT_ATTACK`) e 1% na Expedição. Masmorras e PvP ficaram como estavam. Medido com 12 lutas por caso: com 4% por espaço, trios do Nv.58 sem o cinto ampliado caíam para 0% de vitória, por isso ficou em 2%. O cinto cheio de Orvalho, Sangue e Pedra e Último Fôlego ainda vence quase sempre, e grupos de 4 no Nv.58 só com Cura vencem menos do que antes: os dois casos ficam para o balanceamento geral (etapa 6).
- A migração `20261228_0092` só cria colunas.

**Substitui:** 1 Poção de Vigor por dia (GDD v1.8.0 §17), que vira o começo do Odre.

**Etapa 3, programada em 2026-12-28:** Ofícios até o 30, componentes, venda livre, Runas e Encantamentos. Números aprovados pelo autor, que a proposta não trazia:

- Componente: 10 materiais básicos e 2 Catalisadores da Região, com taxa de 13, 20, 28, 35, 43 e 50 Coroas da Região 1 à 6. É o mesmo item em qualquer Região, pode ser vendido entre jogadores e a loja NPC não compra.
- Runa no Grau VI: Comum 3 essências, 1 metal e 20 Coroas; Mítica 14 essências, 6 metais, 4 Catalisadores, 14 Pós de Têmpera e 200 Coroas. Encantamento no Grau VI: Comum 2 essências, 1 metal e 14 Coroas; Mítico 12 essências, 4 metais, 4 Catalisadores, 5 Pós e 140 Coroas. Raro, Épico e Lendário seguem o GDD §49. Graus menores pagam taxa menor, pela regra que já valia.
- Runa Dupla (Mestria do Artífice): 1 Runa Mítica, 1 Runa Épica do mesmo Grau, 1 Banho Alquímico e a taxa de uma Runa Mítica. O segundo atributo vale metade.
- Grande Mistura (Mestria do Alquimista): 2 misturas prontas da mesma Região, 1 Vidro Lapidado e 25 a 100 Coroas. Cada mistura age com 75% da força, e só 1 cabe no cinto.

Escolhas de implementação da etapa 3:

- Não há migração. Runas e Encantamentos já guardados passam a usar a tabela nova, porque o valor sai da tabela e não do texto gravado no item.
- Não existe Grande Mistura de Guerra com Fúria: só uma mistura de ataque ou defesa age por vez.
- As receitas de Mestria só aparecem na lista quando o jogador é nível 30 e tem os ingredientes na bolsa. Componentes e Mestria não entram nos Serviços de fabricação.
- "Feito por" aparece só em equipamentos, não em Runas nem em frascos.
- As Mestrias do Ferreiro, do Curteiro e do Joalheiro dependem de elevar raridade e das passivas, e ficam para a etapa 4.
- Chefes medidos antes (Runas e Encantamentos Épicos) e depois (Míticos), com 12 lutas por caso, cinto do nível e misturas de vida: a vitória média mudou no máximo 3 pontos em covis, Juramento e Expedição. Nenhum Chefe foi ajustado. No PvP, as lutas ficaram cerca de 1 rodada mais longas nos níveis 45 e 60.
- Ofício 30 para um jogador ativo (40 lutas por dia, 6 dias por semana): de 54 a 101 dias usando metade dos materiais e das Coroas do dia, e de 74 a 167 dias usando um quarto (`scripts/sim_oficios.py`). O Joalheiro é o mais lento e o Artífice, o mais rápido.

**Substitui:** os níveis de Ofício 10, 16 e 26 (GDD §49), que viram 12, 22 e 28; "item feito com material vinculado sai vinculado" e o vínculo dos equipamentos de Flagelo fabricados (decisão de 2026-11-25), porque tudo o que é fabricado sai livre para venda; e o arredondamento de 0,25 com a dobra de Crítico e Penetração nas Runas e nos Encantamentos.

**Etapa 4, programada em 2026-12-28:** passivas, elevar raridade, Receita Lendária da Região e as Mestrias do Ferreiro, do Curteiro e do Joalheiro. Decisões do autor, que a proposta não trazia:

- A Barreira de Muralha, Último Suspiro e Véu Partido dura 2 turnos.
- O item exclusivo de Missão Principal não recebe passiva: o efeito dele já é a passiva.
- Vínculo: a parte do aliado é extra, não sai da cura de quem usa.
- Elevar raridade dá o mesmo PXP de fabricar a peça na raridade de destino.

Escolhas de implementação da etapa 4:

- Não há migração. A passiva sai do ID da peça, que nunca muda. As peças que os jogadores já têm recebem a sua, e elevar a raridade mantém a mesma passiva.
- Entre jogadores, a passiva vale metade. A cura de Sede e de Vínculo e as Barreiras já são cortadas pela metade pela regra geral de PvP, e não são cortadas duas vezes. Último Suspiro não vale.
- No Flagelo e na Ruptura não existe Bloqueio, então Guarda Alta e Revide não agem lá. Esquiva só existe no Flagelo, então Contragolpe e Passo Leve não agem na Ruptura. Nela, o acúmulo de Sangria, Peçonha e Brasa vira dano na hora, como o do óleo.
- Elevar fica na Forja, em lugar seguro, e aceita peça equipada. O Ofício pedido é 12 para Épico e 22 para Lendário em qualquer Região. Os 10% de chance de poupar materiais valem só para fabricar; o desconto na taxa em Coroas vale para os dois.
- Peça sem receita própria (Troféu, item de missão, item antigo) usa o custo de uma peça do mesmo espaço e Grau.
- A Receita Lendária cai entre as 42 peças da Região com a mesma chance. A repetida cai também e pode ser vendida.
- Mestria: só quem fabricou escolhe a passiva, uma vez, na tela da peça. Até lá, ou se a peça for vendida antes, vale a primeira das 3. Peça feita por Serviço de fabricação não abre a escolha.

Medição da etapa 4 (`scripts/sim_chefes.py`, cinto do nível, misturas de vida e Runas Míticas nos dois lados; o "depois" soma uma passiva Lendária em cada peça, sem mudar os atributos, com `SIM_PASSIVAS`):

| Conteúdo | Vitória antes | Vitória depois | Duração da luta |
|---|---:|---:|---:|
| Covis, 1 a 4 jogadores | 97 a 100% | 100% | 3 a 9% menor |
| Juramento, 1 a 4 jogadores | 94 a 100% | 100% | 6 a 11% menor |
| Expedição, 1 e 4 jogadores | 96 a 100% | 100% | 2 a 10% menor |
| Masmorras, 1 e 4 jogadores | 100% | 100% | 0 a 19% menor |

- Nenhum Chefe foi ajustado: a vitória já estava perto de 100% antes das passivas, por causa das Runas e do cinto cheio. Isso fica para o balanceamento geral (etapa 6).
- Soma de passiva Mítica, mistura e óleo no mesmo personagem (Juramento sozinho, `SIM_MISTURAS=ataque`): de 42% para 83% de vitória no jogador comum, e de 67% para 94% (Alquimia) ou 100% (dano) no jogador bom. A luta não encurta mais que 4%: o ganho vem de sobreviver, não de matar mais rápido.
- PvP (`scripts/sim_pvp.py`, `SIM_FRASCOS=2`, 180 lutas por nível): a luta fica 5 a 8% mais longa. O Vigia no nível 60 caiu de 43% para 28%, mas são só 60 lutas por classe, então pode ser sorteio: medir de novo na etapa 6. Já existia antes, e continua, o Errante forte (75 a 87%) e o Oráculo fraco no nível 30 (3 a 8%). Também fica para a etapa 6.

**Etapa 5, programada em 2026-12-29:** bônus de 2 e 4 peças dos sets do Estandarte, da Vigília e do Véu (§5) e drops novos (§7). Decisões que a proposta não trazia:

- A Barreira das 4 peças do Estandarte dura 2 turnos (autor).
- A mistura do Chefe cai de Chefe na Caçada, no Desbravar e na Masmorra; é Rara em 14% das vitórias e Épica em 6% (escolha delegada pelo autor). Misturas são Sangue e Pedra, Orvalho, Guerra e Pureza.

Escolhas de implementação da etapa 5:

- Não há migração. O set sai do modelo da peça (`template_id`). Os bônus usam o mesmo caminho das passivas: valem metade entre jogadores; o Véu de 4 peças não vale lá.
- Na Ruptura e no Flagelo, a Barreira do Estandarte protege todos os que estão na rodada.
- O óleo ou arremessável de Elite cai na Caçada e no Desbravar, não no baú da Masmorra. Os dois drops seguem a penalidade de Vigor, como os outros drops.

Medição da etapa 5 (`scripts/sim_chefes.py`, cinto do nível, misturas de vida, Runas Míticas e passivas Lendárias; `SIM_SET=vigilia:4,veu:2` e `estandarte:4,veu:2`; 12 lutas por caso):

- Covis, Juramento, Expedição e Masmorras, com 1 e 4 jogadores: 100% de vitória antes e depois. A luta fica até 8% mais curta com o conjunto ofensivo. Nenhum Chefe foi ajustado.
- Soma no mesmo personagem (Juramento sozinho, cinto de ataque, passivas Míticas, 48 lutas por nível): jogador comum vai de 74 a 79% de vitória sem set para 81 a 90% com set; jogador bom, de 97 a 99% para 99 a 100%.
- PvP (`scripts/sim_pvp.py`, `SIM_FRASCOS=2`, 180 lutas por nível, os dois lados com o mesmo conjunto): duração quase igual (até 1 rodada a mais com o defensivo). O Errante continua forte (60 a 87%) e o Oráculo fraco no nível 30 (3% antes; 7 a 10% depois). Fica para a etapa 6.

**Etapa 6, metas aprovadas pelo autor em 2026-12-29** (balanceamento geral). "Iniciante" é o personagem típico, sem Runas, com 3 Poções de Cura; "veterano" usa Runas Míticas, passivas Lendárias e o cinto cheio de misturas de vida. Vitória:

| Luta | Iniciante bom | Veterano bom | Veterano comum |
|---|---:|---:|---:|
| Covil e Juramento | 60 a 70% | 80 a 90% | 60 a 75% |
| Expedição | 70 a 85% | 85 a 95% | 70 a 80% |
| Masmorra | 90 a 100% | 90 a 95% | 80 a 90% |

- O iniciante comum não piora em relação à linha de base; no Covil e no Juramento do nível 58 sobe para pelo menos 35%.
- PvP: cada Classe com média de 40 a 60% nos níveis 10, 30, 45 e 60; nenhum confronto acima de 80%.

**Etapa 6, programada em 2026-12-29** (opção do autor: o Chefe cresce com o equipamento; os itens não mudam):

- Em Covil, Juramento, Expedição e Masmorra, HP e ATQ dos inimigos sobem pela média do grupo de passivas, Runas, Encantamentos, frascos além de 3 e misturas no cinto (`domain/gear_threat.py`). Quem não tem nada disso não sente. Não há migração.
- Alívio para o iniciante: ATQ menor no Covil dos Atos 2, 3 e 6, na Provação do nível 51 em diante (3%) e na Expedição de 6 (4%).
- PvP: fatores de Classe (`PVP_CLASS_DAMAGE`) recalibrados nos níveis 10 a 60 com todos os frascos. Quem já escolheu Caminho usa `PVP_PATH_DAMAGE`, que não mudou.
- Medido (24 lutas por caso no Juramento e Covil, 16 no resto): veterano bom 82% Juramento, 86% Covil, 89% Expedição, 87% Masmorra; iniciante bom 74%, 78%, 85%, 100%. PvP: Classes entre 38 e 56%; um confronto em 78%.
- Ficou fora da meta: iniciante comum abaixo de 35% em parte do Covil e do Juramento no nível 58 (21 a 50%); Covil de 4 no nível 58 com veterano bom em 21% (o jogador simulado "bom" vai pior que o "comum" nessa luta).

**PvP do Desbravar, 2026-12-29:**

- A busca por rival dura 20 s (antes 10 s). Substitui a decisão de 2026-12-23.
- A busca abre se outro jogador desbravou a Região nos últimos 5 minutos (antes 2).
- A tela da luta mostra a aparência e a moldura do adversário. Em grupo, um adversário por turno, em rodízio.
- O botão da ação escolhida na rodada recebe ✅.

## 2026-12-30 — v1.159: PvP mais equilibrado e explicação do Chefe na ajuda

- Iniciante "comum" no Covil e no Juramento do Nv.58 abaixo de 35%: o autor decidiu não mexer. Facilitar subiria o iniciante "bom", que já está acima da meta.
- Covil de 4 no Nv.58: a falha era do jogador simulado (`scripts/sim_chefes.py`), que fazia todos Defenderem um golpe que mira um só. Corrigido; o veterano "bom" passou de 15% para 83%.
- `PVP_PATH_DAMAGE` recalibrada nos níveis 10, 30, 45 e 60, com e sem frascos juntos. Vitória por Caminho: 41 a 57% com frascos e 42 a 61% sem; nenhum confronto acima de 80%.
- Texto aprovado "Chefes e Equipamento" na ajuda de combate.
- Fora da meta, para depois: PvP com frascos nos níveis 20, 35 e 40 (Caminhos de 38 a 70%, confrontos até 88%; já era assim), níveis 50 e 55 não medidos, e iniciante "bom" em grupo no Nv.58 com 75 a 96% (meta 60 a 70%).

## 2026-12-30 — v1.160: atalhos no botão Menu do Telegram e Contratos mais limpos

- O botão azul "Menu" lista, nesta ordem: Atualizar, Menu Principal, Personagem, Aventura, Arena, Guilda e Mercado. `/start` segue funcionando, fora da lista.
- Cada atalho age como o botão do Menu Principal, com as mesmas travas. O 🔄 Atualizar das telas continua.
- No Quadro e no progresso, Contrato de Busca mostra "Encontrar o Alvo".
- O aviso "⚠️ Limite" virou uma linha em itálico, sem emoji, abaixo do pedido ("Limite de 1 por dia.").

## 2026-12-30 — v1.161: PvP nos níveis que faltavam e grupo no Nv.58

- `PVP_PATH_DAMAGE` recalibrada nos níveis 20, 35, 40, 50 e 55, com e sem frascos juntos (`scripts/precisao_pvp.py --frascos 0,2`). Média dos dois casos: 40 a 60% por Caminho nos 9 níveis. Cada caso separado: 37 a 64%, diferença do tamanho da margem de sorte (3,4 pontos). Confrontos suspeitos remedidos com 400 lutas: no máximo 65% na média e 76% só com frascos.
- PvP do Desbravar medido antes e depois: praticamente igual.
- Grupo no fim do jogo (`gear_threat.GROUP_BLOWS`): o golpe sem aviso dói mais e o avisado menos. Juramento do Nv.51 em diante com 2 a 4 jogadores: ×1,25 e ×0,60. Covil do Regente com 2: ×1,10 e ×0,60. Iniciante "bom": Juramento de 84 a 91% para 69 a 74%; Covil de 2 de 78% para 66%. Iniciante "comum" igual dentro da margem de sorte (cerca de 5 pontos).
- O autor decidiu não mexer no Covil de 3 e de 4 no Nv.58 (iniciante "bom" em 95 a 96%): baixar para a meta derrubava o "comum" de 27 a 38% para 15 a 19%.

## 2026-12-30 — v1.162: compras padronizadas e Tipo nos itens

- Item que exige nível mostra sempre "📈 Nível · N", mesmo para quem está abaixo dele.
- Mercado, Sila e Mercador usam a mesma tela de confirmação, com Preço, Total, "👛 Carteira" e Cancelar.
- Telas de compra dizem "Preço" (venda continua "Valor"). Artefato, Acessório, equipamento e Runa mostram o Tipo.

## 2026-12-30 — v1.163: início do Desbravar solo menos frustrante

- Os jogadores relataram dificuldade nos níveis iniciais. O autor pediu: desafiador, sem frustrar, só no Desbravar solo.
- Meta: quem só ataca, com o kit do nível, perde cerca de 30% (antes: 31% no Nv.2, 47% no Nv.3, 67% no Nv.5; depois: 27 a 35% do Nv.2 ao Nv.10).
- `balance.early_solo_factors`: ATQ e HP do inimigo menores do Nv.2 ao Nv.10, pelo nível do jogador. Nv.1, Nv.11 em diante, grupo, Masmorra e Chefes não mudam.
- Com o kit inicial (sem trocar peças), quem só ataca ainda perde 36 a 51% do Nv.2 ao Nv.10.

## 2026-12-31: Runas e Encantamentos (fase 4 da revisão de drops)

O autor pediu bônus que apareçam de fato entre as raridades e delegou os números. Substitui, para HP/ATQ/DEF/AGI, a tabela de `ASTERION_ITENS_CONJUNTOS_E_RARIDADES_v0.1.0` §4. PER, CRIT, Esquiva e Bloqueio não mudam.

- Runa no Grau VI, do Comum ao Mítico: HP e ATQ 1 / 2 / 3 / 4 / 5%; DEF e AGI 1,5 / 3 / 4,5 / 6 / 7,5%.
- Encantamento no Grau VI: metade da Runa.
- Grau I: cerca de 55% do Grau VI; Graus II a V pela proporção que já existia.
- Queda em criaturas: chance sem mudança (0,5% / 1,5% / 5%). Raridade: Comum e Incomum 60 / 32 / 7,5 / 0,5 (Comum, Rara, Épica, Lendária); Elite 30 / 48 / 18 / 3,9 / 0,1 (até Mítica).
- Masmorra: 20% sem mudança; Rara 60, Épica 32, Lendária 7,5, Mítica 0,5.
- Flagelo (premiado): 25%; Épica 75, Lendária 22, Mítica 3.
- Ruptura do Véu (premiado): 15%; Rara 40, Épica 48, Lendária 11, Mítica 1.

## 2026-12-31 — Revisão de drops, fase 5 (equipamentos comuns)

- Loja: o nível da peça passa a ser o nível do personagem, limitado à faixa da Região (antes: nível máximo da Região, que não dava para equipar). Preço pela mesma fórmula, no nível da peça; o Ocaso mantém o fator 0,55.
- Quedas (10/18/40% em comum/incomum/Elite), raridades e estoque (3 por peça por dia): sem mudança.
- Encontros: o equipamento passa a usar os pesos oficiais por tipo de peça das quedas (antes: sorteio igual entre as 42 peças).

## 2026-12-31: fase 4b da revisão de drops

Substitui as quedas de Runa de Masmorra, Flagelo e Ruptura da fase 4. Criaturas sem mudança.

- Queda de Runa ou Encantamento (metade para cada), Rara/Épica/Lendária/Mítica: Masmorra 12% 70/27/3/0; Flagelo 12% 0/85/14/1; Ruptura 8% 65/31/4/0.
- Runas de efeito (Épica/Lendária/Mítica): Caçador 3/5/7% de dano em Elite e Chefe; Sede 2/3/4% do dano em criaturas vira cura; Duelista 2/3/4% de dano em jogador; Couraça 2/3/4% menos dano de jogador.
- Encantamentos de efeito (PvE e PvP): Fôlego Barreira inicial 4/6/8% da Vida; Antídoto 10/15/20% menos Veneno, Sangramento e Queimadura; Execução 4/6/8% de dano em alvo abaixo de 30% da Vida; Revide 4/6/8% de dano com Vida abaixo de 30%.
- Alquimista: Óleo do Caçador (Épico, Ofício 12, 3 golpes +15% em Elite e Chefe, só PvE); Tônico de Duelo (Épico, Ofício 12, 10% menos dano de jogador por 3 turnos, só PvP); Bomba de Mordaça (Lendário, Ofício 22, rival sem frasco por 2 turnos, só PvP). Ingredientes e taxa iguais aos das misturas da mesma raridade (o autor delegou).
- Barreira na barra de Vida: quadrados 🟦 da direita para a esquerda, cobrindo primeiro a Vida que falta.

Escolhas de implementação (autor pode mudar): os de efeito só caem em Masmorra, Flagelo e Ruptura, com o mesmo peso dos demais; não são fabricados; mesma Runa ou Encantamento em duas peças não soma; não entram na Runa Dupla; o valor não cai pela metade no PvP; a Barreira do Fôlego dura 2 turnos; o Óleo do Caçador não entra no Flagelo nem na Ruptura.

## 2026-12-31: fase 6 da revisão de drops (sets de Flagelo e de Masmorra)

- 6 sets de Flagelo (um por Flagelo, peças que já existem) e 12 de Masmorra (42 peças novas cada). Bônus com 2 e 4 peças: textos e valores em `domain/content_sets.py` (aprovados pelo autor).
- Entre jogadores os bônus valem metade (os de "sim ou não" acontecem em metade das vezes). Arena e guilda sem mudança.
- Masmorra: além do item garantido da Região, um sorteio por membro: 8% peça do set ou 15% Receita do set. O corte de Vigor vale para ele.

Escolhas de implementação (autor pode mudar): Receita do set é Lendária, com o mesmo custo do Lendário regional e o Núcleo da própria Masmorra; sufixos das peças em `DUNGEON_SET_SUFFIX`; "Veneno dura mais" e outros efeitos valem também em Flagelo e Ruptura quando usam o combate comum.

## 2026-12-31: Receita cai mais que o item pronto

- Desbravar: equipamento 6/10/20% em comum/incomum/Elite (antes 10/18/40); Receita 9/15/30% no total, mantendo a proporção entre raridades (Receita Lendária regional de Elite: 0,9%).
- Flagelo: por participante premiado, um sorteio: 8% peça ou 15% Receita do Flagelo ainda desconhecida. Acaba o vencedor único.
- Ruptura do Véu, por participante: um sorteio, 8% peça Épica do Véu ou 15% Receita de uma peça do Grau do personagem. Receitas do Véu: uma Épica por peça e por Grau (252, autor escolheu), com o custo da Épica regional equivalente; o nome leva o Grau.

## 2026-12-31: Receita pode cair repetida

Decisão do autor: nenhuma fonte bloqueia Receita já sabida ou carregada (Desbravar, Masmorra, Flagelo, Ruptura do Véu, missão secundária e Pesquisa). Substitui "Receita ainda desconhecida" e "sem Receita nova cai a peça". A Pesquisa segue limitada pelo nível do Ofício e cobra mesmo que venha repetida.

## 2027-01-01 — v1.169: começo mais justo e números ×10

Pedido do Pedro depois das reclamações dos jogadores (morrer muito no começo, Arte igual ao ataque, Defender que não compensa). Números aprovados por ele, com liberdade para ajustar pelos testes. Substitui os valores anteriores nos mesmos pontos.

- **Escala ×10.** HP, ATQ, DEF, AGI e dano valem 10 vezes os de antes, para jogadores, monstros, Flagelos e Provações. Coroas, XP, Vigor e valores em % não mudam. Cada linha do núcleo de uma peça ganha +5 fixos, que repõem o que o arredondamento para cima dava.
- **Artes de dano:** +20 pontos de ATQ em todas (+15 ou +16 nas que acertam todos). As iniciais vão de 105 a 120% para 125 a 140%.
- **Defender contra monstros:** corta 60% (era 45%), e segurar qualquer golpe direto abre o Contra-ataque de +60% (antes, só o golpe avisado). Criatura que se defende continua em 45%.
- **Defender entre jogadores:** 60% contra Arte, 45% contra Ataque Básico, Contra-ataque de +40% para quem foi atingido. Da 25ª rodada em diante continua 30%.
- **Teto de Defender + Bloqueio:** 70% (era 65%).
- **Raridade:** Raro +12%, Épico +25%, Lendário +40%, Mítico +65% (eram 7, 15, 24 e 45).
- **Runas e Encantamentos:** Comum e Raro valem o dobro; Épico ×1,75, Lendário ×1,6 e Mítico ×1,5. O dobro em tudo foi pedido, mas no topo decidiria o PvP sozinho.
- **Monstros:** a partir do Nv. 12, mais HP e dano no Desbravar. Chefes de Covil, Juramento, Expedição e Masmorra: +6% HP e +3% ATQ no Nv. 20, +10% e +6% do Nv. 30 em diante. Flagelos: +8% de HP.
- **Monstros do Nv. 2 ao 4, sozinho:** ATQ cerca de 9% menor que o normal (antes 2 a 8%).
- **PvP:** fatores de dano por Caminho e Classe recalibrados. Medições em `docs/balance/BALANCEAMENTO_COMECO_E_ESCALA_2027-01-01.md`.
- **XP:** a derrota não tira XP antes do Nv. 5.
- **Drops do Desbravar até o Nv. 10:** cerca de 70% servem para a Classe, e o 5º inimigo derrotado sem item útil entrega um.
- **Braseiro para feridos:** com menos da metade da vida, 25% de chance por Desbravar, +25% a cada tentativa. A Vitória com vida baixa mostra Descansar.
- **Primeiros Passos:** vencer usando uma Arte, descansar, equipar um item achado e concluir um Contrato. Cada um dá 1 Poção de Cura, uma vez.
- **Ajuda:** página "Como Sobreviver" e dicas no golpe avisado (até o Nv. 4) e na Derrota (até o Nv. 4).
- **Descartado:** durabilidade de equipamento, que continua fora do jogo.

Personagens e itens antigos não são convertidos: o Pedro vai zerar os dados do beta.

## 2027-01-01 — v1.170: queda de peça de set e Conjunto de Varkhenn

Substitui os valores da fase 6 nos mesmos pontos.

- Peça de set na Masmorra, no Flagelo e na Ruptura do Véu: 12% nas três (era 8%; autor quer chances iguais). Receita continua 15%: a Receita tem de cair mais que a peça (autor).
- Varkhenn com 4 peças: Arte de dano tem 50% de chance de aplicar Queimadura (era sempre); entre jogadores, 25%. Medição: a luta 17% mais curta passa a cerca de 9%.
- A peça continua sorteada entre todas do set, não só as da Classe (autor).

## 2027-01-01 — v1.171: fim do muro do Nv. 11 e XP mais rápido no começo

Pedido do Pedro: a v1.169 deixou os monstros fortes demais. Substitui a v1.169 nos pontos abaixo; o resto dela continua.

- **Desfeito:** o aumento de HP e dano dos monstros do Desbravar a partir do Nv. 12, o reforço fixo de Chefes (Covil, Juramento, Expedição e Masmorra) e os +8% de HP dos Flagelos.
- **Desbravar do Nv. 11 ao 59:** HP e dano dos monstros recalibrados nível a nível (`FIELD_HP` e `FIELD_DAMAGE`). No Nv. 10, alívio um pouco maior.
- **Meta aprovada, jogador fraco** (Comum +0, sem joias, 3 níveis atrás): com Arte e Poção, até 10% de derrota do Nv. 1 ao 10 e até 15% depois; só atacando, até 35% e até 60%.
- **XP para subir:** 1x do Nv. 1 ao 5, subindo 0,3 por nível até 2,5x no Nv. 10.
- **Telemetria:** a luta solo do Desbravar passa a ser gravada, com nível, itens e resultado (migration `20270101_0101`). Fuga e grupo não gravam.
- **Fica para outro PR:** números menores e mais diferença entre Arte e ataque básico.
- **Não medido:** Chefes e Flagelos depois de tirar o reforço. Quem tem equipamento bom ficou com o Desbravar bem mais fácil.

## 2027-01-01 — v1.172: monstros mais fracos do Nv. 1 ao 5

Meta aprovada pelo Pedro: até 10% de derrota só atacando, do Nv. 1 ao 5. A v1.171 não mexia nesses níveis, onde estavam todos os personagens; nas lutas reais de 01/01 a derrota era de 22% a 26%.

- Alívio do Desbravar solo (`EARLY_RELIEF`), Nv. 1 ao 5: 0,90, 0,80, 0,80, 0,72 e 0,64 (antes 1,00, 0,90, 0,91, 0,91 e 0,78). O ATQ do inimigo é multiplicado pelo alívio; o HP, pela metade da redução.
- Medido com o jogador fraco, só atacando: 6% a 9% de derrota (antes 27% a 44%).
- Nv. 6 e 7 ficam no meio do caminho até o Nv. 8, que não mudou (cerca de 32%).
- Grupo, Masmorra e Chefes não mudam.

## 2027-01-01 — v1.173: telas de Ofícios e vantagens do Secundário

Aprovado pelo Pedro.

- Secundário (para no Nv. 15): Nv. 8, 5% de chance de poupar os materiais básicos; Nv. 12, taxa em Coroas 5% menor; Nv. 15, fabrica o componente do Ofício. O Principal não mudou.
- Telas de Ofícios, Receitas, Pesquisa, loja e treinadores conforme as telas aprovadas.
- Componentes de Ofício passam a ser vendidos nas lojas das Regiões.

## Ajustes de telas de 2027-01-01 (pedido do Pedro)

- Covil da história: primeiro a câmara e a escolha da soleira, depois Solo ou Grupo. Substitui o Solo/Grupo na tela 3.2.
- Elevar raridade passa a valer também de Comum para Raro, com a mesma fórmula de custo (Receita Rara + Núcleo).
- Receita nas recompensas: `(emoji da raridade) Nome (Receita)`, em monoespaçado.
- Lendário sobe para Mítico (custo da receita Mítica + 1 Núcleo de Masmorra por SW, Ofício 28).
- Receita de consumível usa o emoji da raridade do consumível. "+0" não aparece.
- Faltando material, Coroas ou Ofício: o botão fica e o motivo sai num pop-up.
- Contrato cumprido no Desbravar: pop-up e menu Aventura, sem tela de Continuar.
- Pop-ups e avisos rápidos: todos abrem com um emoji (substitui o "sem emoji" anterior).
- Recompensas: a Receita é a penúltima linha; o Códice fecha a lista.
