# Batalha de Guildas simultânea

## Decidido pelo Pedro (23/12/2026)

- Todos da mesma luta jogam ao mesmo tempo, em turnos de até 30 segundos.
- As Frentes ficam como estão: 2v2, 3v3 e, em caso de empate, Campeão 1v1.
- Telas de luta, conclusão e recompensa refeitas, e avisos no grupo do Telegram.

## Telas editadas pelo Pedro (24/12/2026)

- Luta: narração em itálico no topo, `⏳` ou `✅` antes do nome e Histórico no molde do Desbravar.
- Sem "Você escolheu", sem "Você caiu" e sem botão Atualizar: a mensagem da luta se atualiza sozinha.
- Quem caiu aparece com 💀, `0/0` e barra vazia.
- Botão `🏳️ Render` no fim das ações.
- Fim da Frente, conclusão, recompensa e avisos do grupo no molde que ele escreveu.
- **Nenhuma Guilda fica de fora com número ímpar: Trio.** As três últimas do pareamento lutam
  todas contra todas, uma batalha por vez. As outras seguem em duplas (5 = 1 dupla + 1 Trio).
- No Trio, valem a média das 2 batalhas (cada uma dá metade dos pontos) e uma única paga do Salão
  de Guerra.
- Em aberto: o que fazer quando uma única Guilda se inscreve.

## Proposto na conversa e implementado (a confirmar no teste do bot beta)

- O turno resolve antes dos 30 segundos se todos já tiverem escolhido.
- Todas as ações do turno valem, inclusive a de quem cair nele.
- Defender vale antes de qualquer golpe. As outras ações seguem a ordem de Agilidade.
- Golpe em quem já caiu se perde, sem gastar a Recarga.
- A escolha não pode ser trocada. Os outros veem quem já escolheu, nunca o quê.
- Quem não escolhe perde a ação. A retirada por ausência não mudou: 2 seguidas ou 3 no total.
- Render pede confirmação, não tem volta e vale quando o turno resolve. Está disponível desde o
  primeiro turno. Se a equipe inteira se render, a luta termina na hora.
- No Trio, a noite conta como 1 batalha real para a recompensa final; vitórias e derrotas contam
  uma a uma.
- Avisos no grupo: inscrições abertas, confrontos da noite e resultado de cada batalha.

Código: `domain/simultaneous_round.py`, `application/guild_battle.py`, `bot/guild_battle_ui.py`.
