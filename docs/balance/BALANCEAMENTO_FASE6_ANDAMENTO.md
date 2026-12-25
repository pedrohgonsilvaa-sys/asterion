# Balanceamento, 6ª fase: andamento (2026-12-25)

Nada foi enviado ao GitHub nem ao bot. Ramo `feat/balanceamento-geral-5`, main já juntada (PR 488).

## Pronto
- Fraturada e Ruptura removidas (`98192cfa`, conserto em `8041edee`). Banco do beta: 28 Masmorras, todas `stable`.
- Agilidade, 19 Talentos, 7 Artes, 5 Raças, 5 Lendários, Antídoto/Purificação (+10% de cura), textos e testes.
- Crônica I: 8 Encontros calibrados. Validação (normal/bom): 72 a 96% / 83 a 100%; Encontro 8 com 4 jogadores 88/62, depois aliviado de novo e não remedido.
- Ruptura do Véu Nv. 10 a 30 com 5 jogadores: 97 para 47 min (`VEU_LOW_LEVEL_AID` 2,20).
- Flagelos: 12 a 15 min com 5 jogadores no nível certo.
- Eventos mundiais: 100% de vitória, 1 a 2 quedas por jogador (8 lutas por caso).
- Tabelas novas gravadas e **ainda não validadas**: `PVP_PATH_DAMAGE`, `GUILD_PATH_DAMAGE` (2x2), `GUILD_TRIO_DAMAGE` (3x3).

## Falta
1. Validar a Arena (Nv. 15, 30, 45, 60; Épico +6; nenhum par acima de 75%, atenção a Rúnico x Bastião): `sim_caminhos.py 16 --pvp --niveis 15,30,45,60 --style -1 --semente val2`.
2. Ler a validação das Guildas e gravar `GUILD_DUEL_DAMAGE` (scratchpad, pastas `gv` e `duelo`).
3. PvPvE: preencher `PVPVE_DUEL_DAMAGE` (hoje vazia) com `calibrar_batalha.py NIVEL --tamanho 1 --motor arena --vida 40`, dividindo pelo fator da Arena; medir 2x2, 3x3 e 4x4.
4. Remedir Desbravar solo e em grupo, Masmorras, Expedição, Juramento, covil e `compasso`.
5. Relatório `BALANCEAMENTO_GERAL_2026-12-25_FASE6.md` (já citado em SOURCE_AUTHORITY; apagar este arquivo depois).
6. Suíte completa com banco, `alembic check`, parar o contêiner `asterion-test-pg-bal6`, versão nova, pergunta sobre PR e beta.
