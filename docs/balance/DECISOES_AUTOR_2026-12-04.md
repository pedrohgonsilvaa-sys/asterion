# Decisões do autor sobre o rebalanceamento (2026-12-04)

Respostas às specs da branch `docs/balanceamento-escala`. Valem por cima das recomendações dos documentos `PARA_APROVACAO` onde houver diferença.

## Tela de combate (PENDENCIAS item 7)

- Botão em recarga **nunca some**. Formato: `⏳(emoji da Arte) Nome da Arte (2)`. Exemplo: `⏳🗡️ Golpe Rasgante (2)`. O número entre parênteses é quantos turnos faltam.

## Penalidade de morte em PvE

- **Recuperar o XP caído só no mesmo lugar onde morreu.** Se morreu no Flagelo e venceu um combate no Desbravar, **não** recupera; precisa vencer no Flagelo. Escopo exato de "mesmo lugar": ver pergunta P1 abaixo.
- **Flagelo ENTRA na penalidade** (a spec recomendava deixar fora; o autor recusou).
- **Fugir do combate PvE é obrigatório:** hoje não existe opção de fugir em PvE (verificado em `src/asterion/bot/*_ui.py`, 2026-12-04). Implementar um botão de Fugir em todo combate PvE:
  - fugir **não** perde XP (não aplica a penalidade);
  - fugir perde a recompensa do combate;
  - o que já foi gasto continua gasto: Vigor, consumíveis e materiais.

## Escala nova v0.2.0

- **Chefe Nv.60 com 1.280 de HP: aprovado.** Pode passar de 1.000.
- **Poções:** o jogador repõe Poções de Cura de 4 jeitos: comprando na loja NPC, comprando de outros jogadores no Mercado, criando por Ofício e por drop (incluir Poção na tabela de drop). Ver `docs/BRIEFING_EQUIPAMENTOS_DROPS_RECEITAS_LOJA.md`.
- **Nível das criaturas:** os monstros seguem a média de nível da região, e o nível **não aparece** para o jogador.

## Respostas da segunda rodada (2026-12-04)

- **P1, onde recuperar o XP caído:** no lugar exato. Mesmo Flagelo, mesma Masmorra. No Desbravar, vale a mesma **Região**: quem morreu nas Terras do Ocaso só recupera vencendo um combate do Desbravar nas Terras do Ocaso, e não nos Vales dos Enforcados. Proposta extra, para o autor confirmar na implementação: o primeiro Desbravar naquela Região leva ao Local onde o XP caiu.
- **P2, Guilda:** o autor pediu "o que for mais balanceado". Fica **500 Coroas** (equivale aos 5.000 de hoje na escala nova). As Obras e a Tesouraria da Guilda também foram reescaladas na v0.2.0 (÷100: Obras de 200 a 1.600).
- **P3, nível dos monstros nas Terras do Ocaso:** o autor quer **variar**: "desafiador, nem impossível nem muito fácil". PROPOSTA a medir na implementação: o nível interno de cada monstro é sorteado entre o nível do jogador e o nível do jogador + 2, sempre dentro da faixa do Local. O nível não aparece na tela. O `systems-designer` simula antes de fixar o valor.
