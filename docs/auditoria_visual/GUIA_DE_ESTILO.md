# Guia de Estilo das Telas do Asterion

Versão 1.0 (Fase B da auditoria visual, aprovada pelo autor em 2026-12-03). Vale para toda tela nova ou refeita nas
Fases C, D e E. Pedido completo: `PEDIDO_POR_FASE.md`. Decisões do autor: memória
`project-auditoria-visual-decisoes`.

As telas usam o HTML do Telegram: `<b>` é negrito, `<i>` é itálico e `<code>` é monoespaçado.
Os ajudantes ficam em `src/asterion/bot/ui_format.py`.

## 1. Ordem da tela

1. Asset da tela (imagem). A mensagem é sempre **editada**; nunca se abre mensagem nova.
2. Título em negrito.
3. Narração ou descrição em itálico.
4. Linhas de informação.
5. Aviso (se houver, só um).
6. Pedido de digitação (se houver), sempre a última linha do texto.
7. Botões.

## 2. Botões

- Um botão por linha, um abaixo do outro. A exceção são grades já aprovadas (ex.: Alterar
  Principal/Secundário em 2x2).
- Todo botão começa com emoji.
- Os dois últimos são sempre, nessa ordem:
  ```
  ↩️ Retornar
  🏠 Menu Principal
  ```
- O texto do botão traz o nome completo (Arte, Talento, Flagelo), nunca um número.
- Usar `ui_format.BACK_LABEL` (`↩️ Retornar`); não escrever o texto à mão.

Fora do padrão hoje, a corrigir na Fase C:
- `account_ui.py:323`: `Atualizar` sem emoji e lado a lado com `↩️ Retornar`.
- `combat_ui.py:631` e `:694`: `← Consumíveis` / `← Alvos` usam seta em vez de `↩️`.

## 3. Linhas de informação

Formato: `emoji **Nome** · \`valor\``. Em código: `field(emoji, nome, valor)`.

```python
field("⭐", "Nível", "10")        # ⭐ <b>Nível</b> · <code>10</code>
```

- O ponto é o pequeno `·` (U+00B7), com um espaço de cada lado.
- Números com separador de milhar brasileiro: `number(1250)` vira `1.250`.
- Linhas relacionadas ficam juntas, sem linha em branco entre elas.
- Recompensas: título `🎁 <b>Recompensas:</b>` e cada item `emoji \`valor\``
  (`reward_line`), sem `+` e sem `x3`.

Exemplo fora do padrão: `thorin_ui.py:435` monta `📈 Nível · ...` sem negrito no nome.

## 4. Avisos

- Sempre `⚠️`, texto normal (sem negrito), frase completa com ponto final.
- No máximo **um** aviso por tela. Dois problemas viram um aviso só ou telas separadas.
- O aviso fica acima do pedido de digitação.

Exemplo bom: `account_ui.py:276`, `⚠️ Essa ação não pode ser desfeita.`

## 5. Pedido de digitação

Formato único: `✏️ Envie no chat <o quê>.`

- Sempre "Envie no chat", nunca "Digite" nem "Informe".
- Sempre ponto final. Sem negrito.
- Limites vêm numa segunda frase na mesma linha:
  `✏️ Envie no chat o nome da Guilda. Use de 3 a 16 letras.`
- Sem `Ref: ...` visível para o jogador (hoje em `benefits_ui.py` e `market_handlers.py`; a
  Fase C decide se a referência vira dado interno).

Exemplo bom: `market_ui.py:240`, `✏️ Envie no chat a quantidade desejada.`

A lista completa do que mudar está no Apêndice A.

## 6. Barra de XP e outras barras

```
📈 Nível · Nv. 1
✨ XP · 1.436/4.800
🟦🟦⬜⬜⬜⬜⬜⬜⬜⬜
```

- 10 segmentos, sempre com `ui_format.bar(atual, máximo, cor)`.
- Cores: HP `🟩`, Vigor `🟨`, XP `🟦` (`HP_FILL`, `VIGOR_FILL`, `XP_FILL`). Vazio `⬜`.
- Qualquer valor acima de zero mostra pelo menos um segmento.
- Vale também para XP de Ofício (PXP) e de Proficiência.

Barras montadas à mão, a trocar por `bar()` na Fase C: `combat_ui.py:469`, `prologue_ui.py:259`,
`road_ui.py:579`, `road_ui.py:1182`, `flagelo_ui.py:120`.

## 7. Emojis fixos

| Coisa | Emoji |
|---|---|
| Coroas | 🪙 |
| XP | ✨ |
| Nível | 📈 |
| HP | ❤️ |
| Recompensas | 🎁 |
| Vazio / nenhum | 🚫 |
| Pedido de digitação | ✏️ |
| Aviso | ⚠️ |
| Consumíveis (categoria) | 🧪 |
| **Poção de Cura** | **❤️‍🩹** (aprovado, ver §9) |

## 8. Tom das narrações

- Dark fantasy contida: cinza, brasa, fuligem, frio, silêncio. Sem humor moderno, sem gíria.
- Segunda pessoa ("você"), presente do indicativo.
- De 2 a 4 frases. Uma imagem forte vale mais que três adjetivos.
- Mostrar, não explicar: nada de "você ganhou um bônus de 10%" dentro da narração. Números ficam
  nas linhas de informação.
- NPC fala como alguém do mundo, nunca em termos de jogo ("XP", "slot", "cooldown").
- Monstro do Desbravar: a narração **nunca começa** com "Em <Local>,". O Local vai no meio da
  frase ou nem aparece.
- Em itálico (`narrative()`), revisada na ortografia.
- Primeiro 1 versão base aprovada; na Fase D, exatamente 3 variantes sorteadas.

Problemas achados nas narrações atuais (para a Fase C2):
- `road_combat_text.py`: 72 narrações de monstro começam com `"Em {local},"`.
- No mesmo arquivo, strings quebradas em várias linhas sem espaço no fim colam palavras:
  `"... costelas" "à mostra ..."` aparece no jogo como `costelasà mostra`.

### Narração de exemplo (tom aprovado em 2026-12-03)

Tela: encontro com o Cão Cinéreo no Desbravar. Hoje (`road_combat_text.py:28`):

> *Em {local}, um rosnado grave vem da fuligem. Um cão de pelo cinza, costelas à mostra e focinho
> sujo, avança sem pressa, farejando o ar como quem já conhece o seu cheiro.*

Proposta:

> *Um rosnado grave sobe da fuligem antes que você veja de onde vem. Das cinzas de {local} sai um
> cão de pelo cinza, costelas marcando a pele e focinho sujo de brasa. Ele não corre: fareja o ar
> devagar, como quem reconhece um cheiro antigo e já decidiu o que fazer com ele.*

## 9. Emoji novo da Poção de Cura

Hoje a Poção de Cura e a categoria Consumíveis usam `🧪`. Escolha: **Poção de Cura passa a usar
`❤️‍🩹`** (coração com curativo). Ela cura HP, e HP já é `❤️`, então o jogador liga as duas coisas
de cara. `🧪` continua como a categoria Consumíveis e como o padrão dos outros consumíveis.

Pontos do código que hoje dão `🧪` para consumível (a Poção ganha o emoji próprio na Fase C1):
`item_lines.py:77` e `:166`, `inventory_ui.py:537`, `market_ui.py:162` e `:247`,
`craft_service_ui.py:115`, `professions_ui.py:44`.

## Apêndice A: pedidos de digitação para padronizar (Fase C)

Busca por "Digite", "Envie" e "Informe" em `src/` (2026-12-03). Já no padrão: marcado com ✅.

| Arquivo:linha | Hoje | Proposta |
|---|---|---|
| `account_ui.py:210` | ✏️ **Envie o novo nome do personagem.** | ✏️ Envie no chat o novo nome do personagem. |
| `benefits_ui.py:23` | Envie o Código de Asterion. + `Ref: bn:code` | ✏️ Envie no chat o Código de Asterion. |
| `benefits_ui.py:24` | Envie o código de Chamado de quem convidou você. + `Ref` | ✏️ Envie no chat o código de Chamado de quem convidou você. |
| `benefits_ui.py:190` | ✏️ **Digite o código para resgatar.** | ✏️ Envie no chat o código para resgatar. |
| `benefits_ui.py:203` | ✏️ **Digite o código de quem convidou você.** | ✏️ Envie no chat o código de quem convidou você. |
| `character_surfaces_ui.py:152` | 📝 Envie no chat o título desejado. Utilize de 5 a 16 caracteres. | ✏️ Envie no chat o título desejado. Use de 5 a 16 caracteres. |
| `character_surfaces_ui.py:157` | 📝 Envie no chat a história desejada. Utilize de 600 a 1.200 caracteres. | ✏️ Envie no chat a sua história. Use até 1.200 caracteres. (mínimo sai na Fase E1) |
| `craft_service_ui.py:233` | Oferecer {nome} como Serviço. Envie o preço em Coroas (...) | explicação vira descrição; última linha: ✏️ Envie no chat o preço em Coroas. |
| `craft_service_ui.py:241` | Envie o novo preço de {título} em Coroas. (...) | ✏️ Envie no chat o novo preço em Coroas. |
| `craft_service_ui.py:272` ✅ | ✏️ Envie no chat o preço em Coroas. | — |
| `guilds_ui.py:123` | Informe uma quantia inteira de Coroas maior que zero. | ⚠️ A quantia precisa ser um número inteiro de Coroas maior que zero. |
| `guilds_ui.py:344` | *Digite o nome do personagem que deseja convidar.* (narração) | narração sem pedido; o pedido fica só na linha abaixo |
| `guilds_ui.py:346` | ✏️ **Digite o nome do personagem.** | ✏️ Envie no chat o nome do personagem que deseja convidar. |
| `guilds_ui.py:511` | ✏️ **Digite a quantia de Coroas.** | ✏️ Envie no chat a quantia de Coroas. |
| `guilds_ui.py:625` | ✏️ **Digite a quantia de Coroas.** | ✏️ Envie no chat a quantia de Coroas. |
| `guilds_ui.py:652` | ✏️ Envie o novo nome da Guilda. | ✏️ Envie no chat o novo nome da Guilda. |
| `guilds_ui.py:665` | 🏷️ Envie a nova TAG da Guilda. | ✏️ Envie no chat a nova TAG da Guilda. |
| `guilds_ui.py:908` | ✏️ Envie o nome da Guilda no chat. O nome deve ter entre 3 e 16 letras (...) | ✏️ Envie no chat o nome da Guilda. Use de 3 a 16 letras (...). |
| `guilds_ui.py:925` | ✏️ Envie o acrônimo da Guilda no chat. (...) | ✏️ Envie no chat o acrônimo da Guilda. Use exatamente 3 letras (...). |
| `market_handlers.py:73` | Envie o Código da Loja. + `Ref` | ✏️ Envie no chat o código da Loja. |
| `market_handlers.py:74` | Envie o Nome da Loja (até N caracteres). + `Ref` | ✏️ Envie no chat o nome da Loja. Use até N caracteres. |
| `market_handlers.py:76` | Envie a Descrição da Loja (até N caracteres, sem links). + `Ref` | ✏️ Envie no chat a descrição da Loja. Use até N caracteres, sem links. |
| `market_handlers.py:236` | Envie o novo preço em Coroas. + `Ref` | ✏️ Envie no chat o novo preço em Coroas. |
| `market_ui.py:213` | *Informe o código da loja que deseja visitar.* (narração) | narração sem pedido |
| `market_ui.py:216` | ✏️ Digite o código da loja: | ✏️ Envie no chat o código da Loja. |
| `market_ui.py:240` ✅ | ✏️ Envie no chat a quantidade desejada. | — |
| `market_ui.py:241` ✅ | ✏️ Envie no chat o preço por unidade, em Coroas. | — |
| `market_ui.py:486` ✅ | ✏️ Envie no chat a quantidade desejada. Você tem N. | — |
| `market_ui.py:493` | ✏️ Informe o preço por unidade. | ✏️ Envie no chat o preço por unidade, em Coroas. |
| `market_ui.py:627` | ✏️ Digite no chat o nome do jogador (...). A negociação permanecerá (...) | aviso dos 5 minutos sobe; última linha: ✏️ Envie no chat o nome do jogador. |
| `pvp_ui.py:139` | Digite o código recebido para encontrar a sala (...) | ✏️ Envie no chat o código da sala. |
| `pvp_ui.py:274` | ⚔️ **Digite o nome do personagem que deseja desafiar.** | ✏️ Envie no chat o nome do personagem que deseja desafiar. |
| `pvp_ui.py:437` | 📝 Envie no chat o código da sala para entrar. | ✏️ Envie no chat o código da sala. |

Fora do escopo: `db_backup_cli.py:82` é mensagem de linha de comando para o administrador, não
tela do jogo.
