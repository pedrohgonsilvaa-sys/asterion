# Asterion

RPG dark fantasy para Telegram. Python 3.12, aiogram 3, FastAPI, PostgreSQL 16, SQLAlchemy async, Alembic.

## Como falar com o autor

- Dev iniciante: responder em português, com passos curtos, explicando cada termo técnico.
- Créditos são limitados: evite leituras e mensagens desnecessárias. Avise quando for hora de abrir uma conversa nova, e com qual modelo.

## Regras do projeto

- Nunca abra nem copie o `.env`. Use `.env.example` para ver os nomes das variáveis.
- Nunca use `git add .`. Adicione arquivos pelo nome: a raiz tem ZIPs, `assets/`, `balanceamento/` e `.worktrees/` que não vão para o Git.
- `balanceamento/` tem um arquivo acima do limite de 100 MB do GitHub.
- Antes de mudar regra de jogo, consulte `SOURCE_AUTHORITY.md`. Ele diz qual versão de cada documento vale. Não escolha pelo nome do arquivo nem pela data.
- Não invente números de jogo. Se a fonte não define um valor, pergunte ao autor.
- Fase 2E (v1.9.x) é candidata e não canônica: não integre nem publique.
- Confirme com o autor antes de `git push`.

## Onde fica cada coisa

- `src/asterion/domain/`: regras puras e catálogos. `application/`: casos de uso. `bot/`: handlers e telas (`*_handlers.py`, `*_ui.py`). `infrastructure/db/`: ORM e codecs.
- `HANDOFF.md`: panorama completo. Tem 99 KB, então leia só a seção necessária.
- Ações de inimigos em `domain/road.py` são tuplas posicionais: o índice 13 é a duração da barreira, e duração 0 não concede barreira.

## Padrões de tela

- Histórico de luta: o do Desbravar é o padrão de todo o jogo (ganho de recurso em uma linha, com os turnos entre parênteses).
- Só emojis coloridos (os de celular). Nunca símbolos de texto como ✦ ◆ ★ ✓.
- Vários inimigos: sempre na mesma ordem em todas as telas, o chefe ou o mais forte primeiro, depois os mais fracos.
- Consumíveis valem em toda luta, inclusive Provações de Classe e PvP. O limite é o cinto do personagem (decisão do Pedro em 28/12/2026); em PvP, até 3 frascos por luta e só 1 de cura.
- Todo item que exige nível mostra o Nível, na lista e no detalhe (`item_lines.level_line`).
- Tela de escolher alvo: narração em itálico (até 3 linhas), depois só os alvos com status, um botão por alvo. Vale para todo o jogo; ver `docs/auditoria_visual/PADRAO_TELA_ALVO.md`.

## Testes

Os testes de banco são pulados sem `ASTERION_TEST_DATABASE_URL`, e pulado não é aprovado. Use um Postgres descartável, na porta 55432, para não tocar no banco do jogo. O Docker Desktop precisa estar aberto.

No Git Bash, `MSYS_NO_PATHCONV=1` é obrigatório neste comando:

```bash
MSYS_NO_PATHCONV=1 docker run -d --rm --name asterion-test-pg --tmpfs /var/lib/postgresql/data -e POSTGRES_DB=asterion_test -e POSTGRES_USER=asterion -e POSTGRES_PASSWORD=asterion -p 127.0.0.1:55432:5432 postgres:16-alpine -c fsync=off -c synchronous_commit=off -c full_page_writes=off -c max_connections=200
```

```bash
ASTERION_TEST_DATABASE_URL='postgresql+asyncpg://asterion:asterion@127.0.0.1:55432/asterion_test' .venv/Scripts/python.exe -m pytest -o addopts='' -v -n 3 -p no:cacheprovider -W ignore --tb=short -rf
```

- A suíte completa leva cerca de 1 hora: rode em segundo plano e grave em arquivo.
- Teste na medida da mudança:
  - Texto, emoji, botão ou tela: lint e testes daquela tela.
  - Regra de combate, item ou missão: lint e testes daquela parte.
  - Banco de dados, compras, recompensas ou mudança grande: suíte completa.
- Não apague testes para ganhar tempo.
- Pare o banco no final: `docker stop asterion-test-pg`.
- `pytest-xdist` (a opção `-n 3`) está instalado no `.venv`, mas não consta no `pyproject.toml`.
- Lint: `.venv/Scripts/python.exe -m ruff check src tests alembic`.
- Migrations: `alembic upgrade head` e `alembic check`, num banco descartável.

## Testes instáveis conhecidos

Comparam o dano de dois golpes sem fixar o crítico, então falham por sorteio:

- `test_talents_tier25_unlock.py::test_publicly_acquired_vigia_tier25_effects_are_per_combat_and_per_target`
- `test_talents_tier15_unlock.py::test_publicly_acquired_sentinela_talents_drive_retalie_and_guard_barrier`

## Regras de publicação (bot de teste e bot de jogo)

O Pedro, dono do jogo, não programa. Fale com ele em português simples e explique qualquer termo técnico. Estas regras valem em toda conversa nova.

1. Toda mudança passa primeiro pelo **bot de teste**. Antes de ir ao ar, ela precisa rodar lá e passar nos testes automáticos do projeto (comandos na seção "Testes" acima).
2. O **bot de jogo** (o que os jogadores usam) só recebe uma mudança depois da confirmação explícita do Pedro, dada na conversa.
3. Alguns jogadores já testam o bot de teste. Antes de qualquer mudança que os afete, avise o Pedro para ele avisar os jogadores.
4. Numere cada atualização com uma versão nova, no formato v1.0, v1.1, v1.2 e assim por diante. Cada versão deve ter uma frase curta em português dizendo o que mudou.
5. Explique tudo em português simples. Se usar um termo técnico (como "ramo", "commit" ou "pull request"), explique em uma frase o que ele significa.
6. Antes de enviar mudanças ao GitHub (`git push`), confirme com o Pedro.

### Fluxo atual (decidido pelo Pedro, dezembro de 2026)

- O **bot beta** é o bot da VPS cadastrada no projeto. Ainda não tem jogadores reais; os jogadores entram depois.
- Ordem: ramo de trabalho → **bot beta** (workflow `beta-deploy`, disparado à mão pela aba Actions, escolhendo o ramo) → se funcionar, PR → `main`.
- Quem publica no beta é o workflow `beta-deploy`. Ele faz backup do banco antes, usa a mesma fila do deploy da `main` e não roda sozinho nos PRs.
- Para saber o que está no beta, veja o último `beta-deploy` na aba Actions (o resumo mostra o ramo). Para voltar, rode `beta-deploy` escolhendo `main`.
- Rever esta regra quando houver jogadores reais no bot de jogo.
- Não apagar nem migrar dados do banco sem perguntar ao Pedro.
