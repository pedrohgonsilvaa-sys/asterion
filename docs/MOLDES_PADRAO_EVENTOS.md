# Moldes padrão de telas do Desbravar (aprovados em 2026-12-02)

Estes moldes são o padrão para qualquer evento novo do Desbravar. Ao criar um evento novo, use este molde. Não refaça o layout do zero.

Referência visual aprovada: `docs/MOLDES_DESBRAVAR_TDO_TELEGRAM_v4.html` (versão para Terras do Ocaso). Os textos das narrações são revisados caso a caso.

## Estrutura de toda tela

1. Arte (do Local da luta, do Braseiro ou do Local da descoberta).
2. Título em **negrito**, com emoji próprio do objeto.
3. Narração em itálico.
4. Linha de HP, quando a tela tiver HP: `❤️ HP · x/y` com barra logo abaixo.
5. `🎁 Recompensas:` com as linhas de recompensa.
6. Botões.

A linha de HP fica sempre abaixo da narração, nunca acima.

## Títulos

- Todo título é em negrito: `<b>🏆 Vitória</b>`, `<b>💀 Derrota</b>`, `<b>🔥 Braseiro do Vento Morto</b>`.
- O emoji do título é o do objeto (Cripta ⛓️, Galerias 🏛️, Caminho 🧭, Marco 🪧, Luzes 🕯️, Pedra 🪨, Estrutura 🏚️, Braseiro 🔥).

## Recompensas

- Descoberta: `🔍 Descoberta · <nome>`. Vale para todas as descobertas.
- Masmorra: não há linha separada. A própria linha `🔍 Descoberta` diz que a masmorra foi liberada. Só use `🗝️ Masmorra · <nome>` quando a descoberta não for a própria masmorra (a confirmar caso a caso).
- Códice: `📖 Códice · <nome>`, sem "atualizado".
- Não existe linha "Caminho Conhecido".

## Botões

- Ordem fixa: `⚔️ Desbravar` sempre primeiro, depois os outros.
- Padrão de descoberta e vitória: `⚔️ Desbravar`, `↩️ Retornar`, `🏠 Menu Principal`.
- Braseiro: `⚔️ Desbravar`, `🔥 Descansar`, `↩️ Retornar`, `🏠 Menu Principal`.
- Derrota: `🔥 Descansar`, `🏠 Menu Principal`. Não tem `Desbravar` nem `Retornar`.

## Descansar

- Derrota: o HP fica em 1, nunca restaura sozinho. Descansar (no Braseiro usado) recupera o HP todo e volta ao menu ⛰️ Aventura. Menu Principal volta à tela inicial, com HP 1.
- Poção também recupera HP (ainda não tem botão no molde).
- No Braseiro: a tela permanece, o HP volta ao máximo e o botão Descansar some. Nada é desbravado automaticamente.
- O título continua o do braseiro. Só a narração e os botões mudam.

## Braseiro já conhecido

Quando o jogador encontra um braseiro que já descobriu, a tela usa a narração de "já conhecido" (sem recompensa de descoberta).

## Pendências fora do molde

- Passagem para outra Região: molde criado (ver v4), com arte do mapa da Região de destino.
- Narrações de luta (criaturas) ainda não foram reescritas.
