# A Ruptura do Véu — decisões técnicas (lacunas da v1.3.0)

Fonte: especificação final v1.3.0. Onde ela não define a regra, vale o comportamento existente
mais próximo do repositório. Nada abaixo muda número canônico. Janela de decisão: 30 s, ou
antes se todos os presentes agirem (exceção autoral de 2026-12-11, abaixo; antes era 10 s por
decisão autoral posterior à v1.3.0, e a spec cita 20 s).

## Decisões do autor de 2026-12-23: luta única, telas e avisos

Prevalecem sobre o que estiver abaixo neste documento.

- Um Núcleo aberto por vez, com todos nele. Fases I e II sorteiam 2 dos 3 Núcleos por ocorrência
  (`drawn_nuclei`); a Fase III abre direto o Chefe (Núcleo I). Quem está no Núcleo vencido passa
  junto para o seguinte. Não há mais troca de Núcleo nem Núcleo remanescente.
- N é recontado a cada Núcleo e cresce quando alguém entra, mantendo a porcentagem de vida já
  tirada; sair não o reduz.
- O bot cria `VeuEventService` com `EngineRoundSimulator`. Sem ele, a rodada fechada pelo último
  clique resolvia sem dano.
- Telas no formato dos Flagelos (`world_event_veu_ui.py`; textos em `domain/veu_lore.py`). Uma só
  tela de luta, `veu:fight`, que se redesenha sozinha; os botões antigos `veu:n:`, `veu:r:` e
  `veu:p:` levam a ela. A arte alterna a cada turno entre as criaturas e, depois, as variantes.
- Ranking somado de `VeuEventRound.result["metrics"]` (dano, defesa, cura); sem coluna nova.
- Avisos de 10 e 5 min removidos. O grupo recebe, pelo Outbox (`veu.community_notice`), abertura,
  Fase 2, Chefe e fim, no tópico `ASTERION_COMMUNITY_VEU_TOPIC_ID` (padrão 294), separado do
  tópico dos Flagelos. Sem grupo configurado, só o bot em produção
  avisa, no grupo oficial (`veu_notice_target`).

## Exceção autoral de 2026-12-11: nova batalha (spec `ASTERION_RUPTURA_DO_VEU_BATALHA_v0.1.0.md`)

Substitui, só no Véu, a v1.3.0 §13, §14 e §17 (janela e entrada). Registrada em
`SOURCE_AUTHORITY.md`. Decisões delegadas aos agentes na mesma data estão marcadas.

- Rodada de 30 s (`DECISION_WINDOW`). Fechamento antecipado: ao registrar uma ação, se todos os
  presentes que agem (Núcleo atual, sem saída voluntária, sem remoção, `acts_from_round` <= rodada)
  já agiram, `decision_deadline = agora` e a rodada resolve na hora. Sem presentes agindo, não
  fecha. Sair do Núcleo ou do Evento reavalia o fechamento.
- Entrada: `enter_nucleus` abre a rodada (e grava as decisões da IA) se o Núcleo está ATIVA e não
  há rodada não resolvida; o jogador age na rodada aberta (`acts_from_round` = rodada aberta, ou
  a próxima se a janela já passou). Troca de Núcleo sem bloqueio (`SWITCH_BLOCKED_ROUNDS = 0`).
  Quem abre a rodada entra entre os alvos; quem entra com a rodada já aberta não é alvo nela
  (decisão delegada: preserva a semente determinística).
- Sair do Núcleo (e trocar de Núcleo, e sair do Evento) apaga a ação da rodada aberta e devolve o
  Consumível (decisão delegada: impede agir num Núcleo e trocar para outro na mesma janela).
- Quem não age em 30 s perde a vez, sem ação automática; AFK 1/3, 2/3, 3/3 inalterado.
- Consumíveis: seis famílias do Flagelo, só `COMBAT_PVE`, recarga CD2 (mesmo Núcleo), no máximo 3
  por luta. Luta = desde a última derrota na ocorrência (decisão delegada: sair e entrar de
  Núcleo não zera o limite). O gasto ocorre ao registrar; Cura/Barreira de Consumível não contam
  como contribuição (`credited=False` no motor). `ck_veu_action_type` aceita `consumable` e
  `ck_veu_round_window` aceita `opened_at <= deadline <= opened_at + 30 s` (migration
  `20261211_0074`).
- Reentrada após derrota (2 min): volta com HP cheio e estado limpo (`hp = None`,
  `combat_state = {}`). Corrige falha existente (voltava com HP 0 e era ignorado pelo simulador).
- Tela: quem está na luta vê sempre Atacar, Defender, Artes, Consumíveis, Participantes,
  Atualizar (`veu:r:`, só leitura) e Núcleos; Consumíveis em `veu:c:<chave>:<rodada>:<item>`.
- O helper de Consumível foi duplicado em `application/world_event_veu.py` (e não extraído de
  `application/flagelos.py`) para não tocar o Flagelo; extrair num módulo comum é opcional.

- Início: no horário da agenda (§3.3, sem lobby parado). Fim: prazo de 60 min marca FRACASSADO;
  CONCLUIDO/FRACASSADO são acertados e viram ENCERRADO no mesmo ciclo do scheduler.
- Snapshot de N da Fase I: congela na primeira entrada em um Núcleo (quando a participação
  começa), contando quem já entrou no Evento; Fases II e III congelam ao avançar (§12.2).
- Núcleo RESOLVIDA: todas as criaturas derrotadas; em D e E basta a principal. RESOLVENDO volta a
  ATIVA se o objetivo não foi concluído. COLAPSADA não é usada (§61).
- Núcleo remanescente ao avançar de fase: fica como está.
- Arquétipos sem perfil de motor: Resistente→armored, Técnico→controller, Suporte e
  Equilibrado/Controlador→balanced. Barreira dos kits: 2 turnos (como `creature_kits`).
- IA: ação válida escolhida por semente determinística; prioridade explícita só onde a fonte
  fixa (Tecelão: Trama Óssea com 3+ participantes). "Maior contribuição recente" não tem janela
  definida: o alvo segue a semente. Fronteira de 70% do VEU-18 não tem comportamento (só há
  nomes de forma, sem regra).
- Efeitos dos kits: só os explícitos (ATQ/DEF/AGI/PER −10% por 2T), no tipo `combat.Effect`;
  o impacto vem de `Fighter.stat`. Efeito novo vale a partir da rodada seguinte e dura os
  turnos do kit.
- Suporte direto: medido pelo motor em instância de grupo (apoiador + até 3 aliados);
  cura/Barreira/proteção aplicadas em lote. Conta como Ação Significativa: cura efetiva,
  Barreira efetivamente absorvida e proteção que reduziu dano real.
- Ações contextuais: a fonte só dá exemplos e não liga nenhuma Núcleo a elas; nenhuma foi criada.
- Bestiário: `bestiary.veu.NN_*` no `BestiaryRecorder`, grupo "Bestiário do Véu" separado das
  Regiões; primeira observação quando a criatura participa com ação válida.
