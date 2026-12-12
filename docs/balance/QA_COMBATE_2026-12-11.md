# QA do combate (Flagelo e Véu) - 2026-12-11

Método: leitura de código. Nenhum teste rodado (sem banco, por instrução). Spec do Véu só consultada indiretamente, sem trecho sobre ação por jogador na tela.

## Flagelo

| Item | Resultado | Evidência |
|---|---|---|
| Enfrentar entra direto, sem esperar | FALHA | `flagelos.py:614-707` `enter()` não abre rodada; só `tick` abre (`flagelos.py:1894`, job de 2 s em `round_scheduler.py:176-184`). Primeiro a entrar vê `waiting` (`flagelos.py:1772`) e nenhum botão de ação (`flagelo_ui.py:248,254`). Falta: abrir a rodada dentro de `enter()` quando não há rodada aberta (o Véu já faz). |
| Botões Atacar, Defender, Artes, Consumíveis | OK | `flagelo_ui.py:254-260` (só aparecem com rodada aberta, ver acima). |
| Simultâneo: resolve quando todos agem ou em 30 s | OK | `domain/flagelos.py:40-41` (30 s); fechamento antecipado `flagelos.py:848-853`, `_everyone_acted` `flagelos.py:957`. |
| Quem não age em 30 s perde a vez | OK | `flagelos.py:1228-1231` (idle_rounds, remoção em `INACTIVE_ROUNDS=3`). Sem ação, a vez passa. |
| Quem entra no meio age na rodada aberta | OK | `flagelos.py:676-685`. |
| Monstro age após os jogadores e a próxima rodada abre | OK | Ação do monstro dentro de `_resolve_combat` (`flagelos.py:1099+`, `decision` escolhida em `open_round` `flagelos.py:1013-1034`). Nova rodada abre no `tick` seguinte (`flagelos.py:1894`), atraso de até 2 s. |
| Consumível máximo 3 por luta | OK | `flagelos.py:109`, checagem `flagelos.py:874-888`; devolve ao sair `flagelos.py:754`. |
| Tela mostra o que cada um fez | FALHA | `flagelo_ui.py:188-208` e `240-246`: o histórico só tem dano ao Flagelo, dano ao jogador, esquiva e dano contínuo. Não registra nem mostra ataque, defesa, arte ou consumível por jogador. Falta: gravar a ação de cada jogador no `result.history` e renderizar. |

## Véu

| Item | Resultado | Evidência |
|---|---|---|
| Enfrentar entra direto, sem esperar | OK | `world_event_veu.py:483-487`: sem rodada aberta, `enter_nucleus` abre a rodada na hora. Obs.: não existe botão com o texto "Enfrentar" no Véu; o botão é "Entrar de novo" (`world_event_veu_ui.py:383`) e os Núcleos. Confirmar o nome com o autor. |
| Botões Atacar, Defender, Artes, Consumíveis | OK | `world_event_veu_ui.py:374-378`, sempre visíveis a quem está na luta. |
| Simultâneo: resolve quando todos agem ou em 30 s | OK | `domain/world_event_veu.py:48`; `world_event_veu.py:626-631`, `_everyone_acted` `:813-835`, upkeep de 2 s `round_scheduler.py:159-167`. |
| Quem não age em 30 s perde a vez | OK | `afk_after_round` `domain/world_event_veu.py:324` (3 seguidas removem do Núcleo); aplicado em `world_event_veu.py:764`. |
| Quem entra no meio age na rodada aberta | OK | `world_event_veu.py:459-470` (se a janela ainda não fechou). |
| Monstro age após os jogadores e a próxima rodada abre | OK | `resolve_round` `world_event_veu.py:713`; decisões do inimigo em `commit_enemy_decisions` `:1081`; próxima rodada em `_open_rounds` `:1648-1655` (até 2 s). |
| Consumível máximo 3 por luta | OK | `domain/world_event_veu.py:51`; checagem `world_event_veu.py:935-944` (zera após derrota). Mostrado na tela `world_event_veu_ui.py:373`. |
| Tela mostra o que cada um fez | FALHA | `world_event_veu_views.py:493-531` e `world_event_veu_ui.py:355-362`: só dano ao inimigo, barreira absorvida e dano ao jogador. O bloco "Suporte" (`:416-420`) lista só Artes de cura, barreira e proteção. Ataque, defesa e consumível não aparecem. |

## Resumo

- 3 falhas: Flagelo (entrada espera o tick de até 2 s e sem botões), Flagelo e Véu (sem linha por jogador com a ação).
- Não verificado: comportamento real com banco (testes de banco não rodados).
