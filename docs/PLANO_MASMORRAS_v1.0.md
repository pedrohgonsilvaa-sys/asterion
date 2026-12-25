# Plano técnico — Masmorras v1.0

Fonte: `ASTERION_MASMORRAS_VISUAL_E_DECISOES_v1.0.md` (raiz do repo) + briefing de implementação (2026-11-30).
Base: `origin/main` (não a branch `wip/backup-checkout-2026-11-13`). Trabalhar em worktree `feat/masmorras-v1`.

## 0. Fonte
- O doc já está na raiz do repo. Registrar no `SOURCE_AUTHORITY.md` como substituto de §38.1, §38.2, §38.3 e §38.5 de `ASTERION_UI_DECISOES_2026-11-14_FINAL_SYNC_v1.6.1_TDO_v1.0.18_VALES_v1.0.6.md`. §38.4 (elegibilidade preventiva, `Grupo · x/4`, HP/Vigor no lobby) continua valendo.

## 1. Decisões do autor
1. Entrada com Vigor insuficiente/zero: vale a regra geral de Vigor (decisão do autor, 2026-11-30, ao juntar com o PR #243): XP ×0,5, Coroas ×0,5 e chance de materiais e drops (equipamento, runa, receita) ×0,5. Custo de entrada 1 Vigor, consumido na entrada, sem reembolso.
2. `🧭 Explorar`: REMOVIDO (decisão do autor, 2026-11-30). Entrada/Progressão tem só `⚔️ Avançar`.
3. Migration: só adicionar `dungeon_run_members.vigor_short BOOLEAN NOT NULL DEFAULT false`. `vigor_reserved`/`vigor_refunded` ficam no banco, sem leitura/escrita no código.

## 2. Dificuldade
- `domain/dungeons.py`: `DEFAULT_DIFFICULTY = "stable"`. Os perfis Fraturada e Ruptura foram removidos em 2026-12-25 (6ª fase do balanceamento).
- Coluna `difficulty` continua; runs novas sempre `"stable"`. Runs antigas resolvem pelo próprio perfil.
- `application/dungeons.py`: `start_solo(actor, family_id)` e `prepare_group(actor, family_id)` sem `difficulty`. `difficulty_gate` sai do fluxo; só nível mínimo da família. `detail()` não é mais tela de seleção.
- `bot/dungeon_ui.py`: remover `DIFFICULTY_BUTTONS`, `render_dungeon_difficulty`, `_gate_reason`, `RUPTURE_LEVEL`, tela "⚔️ Entrar" (`ENTER_CALLBACK_PREFIX`), `difficulty_label` nos textos.

## 3. Callbacks
| Tela | Botões |
|---|---|
| Lista (texto do doc, título `⛓️ **Masmorras**`, só descobertas, 12 famílias) | `dungeon:m:{key}` · `↩️ Retornar` (`adv:hub`) · `🏠 Menu Principal` |
| Masmorra escolhida | `👤 Solo` `dungeon:solo:{key}` · `👥 Grupo` `dungeon:group:{key}` |
| Entrada/Progressão | `⚔️ Avançar` `dungeon:e:{run}:{v}` (sem Explorar) |

Remover: `dungeon:d:`, `dungeon:enter:`, `dungeon:start:`, `dungeon:queue:`, `dungeon:ready:`, `dungeon:noop`; os 12 handlers por família viram `dungeon:m:{key}`. Callback antigo → `resume()` (nunca cria run, nunca reembolsa, nunca reinicia combate). Emoji da Cripta: `⛓️`.

## 4. Grupo
- Lobby persistente e retomável em `resume()` (já existe).
- Remover: `open_entry_confirmation` ("Confirmar Grupo"), modo `matchmaking`, `join_matchmaking`, status `queued`/`matched`, "Cancelar Pareamento". Tabela `DungeonMatchQueue` fica sem uso.
- Cada membro (líder incluído) tem `✅ Confirmar`. Último a confirmar (mínimo 2) → revalidar todos com `_eligibility_reason` (sem trava de Vigor) → `_materialize_lobby_run` → entrada direta. Entrada/saída de membro zera confirmações.
- Convite: manter `/dungeon_invite Nome` com filtro de elegibilidade; manter `👥 Grupo · x/4`, numeração, HP/Vigor com barra. Remover só frases de dificuldade, reserva de Vigor e Pareamento. Não inventar textos novos.

## 5. Vigor
1. Entrada (solo ou materialização do grupo): `reconcile_character_vigor`; `short = vigor < custo`; `vigor = max(0, vigor - custo)`. Sem bloqueio.
2. Gravar `member.vigor_short`.
3. Apagar `_refund_vigor` e chamadas em `abandon`, `_encounter_defeat`, `_expire`. Remover `vigor < profile.vigor` de `start_solo` e `_eligibility_reason`.
4. `_settle_run`: se `vigor_short`, ×0,5 (decisão 1).
5. Nada disso na UI nem na HUD de combate.

## 6. Progressão, derrotado, abandono, fim
- `ready` → tela Entrada (ordinal 1) / Progressão (>1) no molde do doc: imagem, narrativa, membros com ❤️ + barra 10 blocos, só `⚔️ Avançar`. Remover "Encontro X / 5", "Primeiro Encontro", "Combater", tela de Chefe genérica. Só o líder vê botões.
- Vitória já volta a `ready` (`_encounter_victory`) — manter; nunca iniciar combate automático.
- Braseiro: tela própria; Prosseguir não cura, Descansar cura.
- Derrotado: remover `spectating`; mesma tela com `💀 Nome` · `❤️ 0/max` · `⬜×10`, sem ações.
- Abandono individual: membro `left`, foreground fechada, volta à entrada. Líder sai → liderança passa ao próximo ativo. Nenhum ativo → run `failed`. Remover `abandon_votes`/`abandon_pending`. Texto de confirmação do briefing (`❌ Abandonar Masmorra` / `↩️ Retornar`).
- Fracassada, Expirada, Concluída: textos do doc. `🚪 Sair da Masmorra` → `dungeon:known`. Concluída: receita opcional; `✅ **Feito Desbloqueado** · \`Silêncio entre os Nomes\`` só na primeira conclusão; botões `🗝️ Masmorras` + `🏠 Menu Principal`. Recompensa única já garantida por `RewardEvent`.
- Chefes: não achei "Ordem de Contenção"/"Última Ordem" como título de fase no código de Masmorras da main; revisar logs de fase e remover mensagens sistêmicas.

## 7. Callbacks revalidam
Estado, run, pertencimento, elegibilidade, foreground, `state_version`.

## 8. Testes
Novos: itens A–I do briefing. Ajustar: `test_dungeon_core`, `test_dungeon_multiplayer`, `test_dungeon_telegram`, `test_tdo_crypt`, `test_tdo_galleries`, `test_tdo_full_playthrough`, `test_nareth_dungeons`, `test_varzeas_dungeons`, `test_altos_*_dungeon`, `test_confins_*_dungeon`, `tests/helpers/tdo_playthrough.py`. Lint, `alembic upgrade head` + `alembic check`, arquivos afetados no Postgres da porta 55432.

## 9. Em aberto
- Nada. O doc-fonte (§6) ainda mostra `🧭 Explorar`: ao registrá-lo no repo, anotar que Explorar foi removido por decisão do autor em 2026-11-30.
