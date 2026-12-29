# Briefing para quem escreve os Encontros de uma Região

Entregue **um** arquivo: `src/asterion/domain/encounters/<regiao>.json` (tdo, vde, nareth, varzeas, altos ou confins).
Regras completas: `docs/specs/ASTERION_ENCONTROS_DESBRAVAR_v1.0.0.md`. Não mude outros arquivos.

## Formato

Uma lista JSON com 20 objetos, nesta ordem e com estes ids: `<regiao>.viajante.1` a `.6`, `.tesouro.1` a `.4`,
`.perigo.1` a `.3`, `.memoria.1` a `.3`, `.mercador.1` e `.2`, `.raro.1` e `.2`.

```json
{
  "id": "tdo.viajante.1", "kind": "viajante", "emoji": "🛞", "name": "Roda Inteira",
  "intro": [["narration", "... {pista} ..."], ["speech", "— ..."], ["narration", "..."]],
  "options": ["🤝 Empurrar a Carroça", "👀 Olhar as Rodas", "🚶 Seguir Caminho"],
  "truths": [
    {"clue": "frase que entra no lugar de {pista} nesta versão", "results": [
      {"type": "small", "text": [["narration", "..."]], "mark": "tdo_v1_ajudou"},
      {"type": "calm", "text": [["narration", "..."]]},
      {"type": "calm", "text": [["narration", "..."]]}]},
    {"clue": "...", "results": [{"type": "fight", "text": [["narration", "..."]]}, {"type": "medium", "text": [["narration", "..."]]}, {"type": "fight", "text": [["narration", "..."]]}]}
  ]
}
```

- `results` segue a ordem de `options`. São sempre 3 opções. Rótulo: emoji, espaço e no máximo 24 caracteres, Iniciais Maiúsculas.
- `viajante` 1 a 5, `tesouro`, `perigo` e `mercador`: exatamente 2 `truths`. `memoria`, `raro` e `viajante.6`: 1.
- `mark` é opcional e só grava que o jogador fez aquilo. `viajante.6` traz `"requires": ["marca"]`, com uma ou mais marcas
  gravadas em `viajante` 1 a 5 da mesma Região: a pessoa volta e lembra do que o jogador fez.
- `memoria`: exatamente uma opção com `"type": "codex"` e `"fragment": "<id>"`, escolhido em `docs/specs/encontros/codex_<regiao>.json`.
  Os três fragmentos são diferentes. A cena mostra o que o trecho conta. As outras duas opções são `calm` ou `small`.
- `mercador`: a 1ª opção é `buy_potion` ou `buy_materials`, a 2ª é `buy_mystery`, a 3ª é `calm`, sempre nesta ordem.
  `buy_mystery` leva também `"mystery"`: `small`, `medium`, `great`, `hurt` ou `calm`. O código mostra o preço; não escreva preço.
  `closed` (só no mercador) é o nome da mercadoria fechada, como aparece na loja: "Caixa Lacrada". Até 24 caracteres.
- `raro`: cena marcante; pelo menos uma opção `great`.
- `fight`: o inimigo é sorteado, então o texto nunca diz qual criatura é, nem quantas são. Termine com ela chegando.
- Em cada Encontro de duas verdades, nenhuma opção pode ser a melhor nas duas. No conjunto, use todos os tipos de resultado;
  `toll` e `hurt` juntos em 6 a 10 resultados, `fight` em 12 a 18, `great` só em `raro` e em no máximo 2 tesouros.
- Tamanho: abertura já com a pista, 520 a 820 caracteres (mercador: 400 a 600); `clue` de 60 a 200; cada resultado, 280 a 560.
  Nenhum parágrafo passa de 420.
- `hurt` termina com a frase exata "Você perdeu {hp} de HP." e `toll` com "Você perdeu {coroas} Coroas.", no fim do último
  parágrafo de narração. Vale também para `buy_mystery` com `"mystery": "hurt"`. O código troca o marcador pelo número.
- Não escreva número de XP, Coroas, HP nem nome de item ganho.

## Pista e ritmo (pedido do autor, 2026-12-28)

- A pista não tem marca nenhuma. `{pista}` fica **no meio** de um parágrafo de narração, com frases antes e depois, e lê como
  mais um detalhe da cena. As frases em volta servem às duas versões e não chamam atenção para ela.
- Cenas elaboradas: lugar, luz, som, cheiro, o que as mãos fazem, o que muda enquanto você olha. Cada frase traz algo novo;
  comprimento não é enfeite. O resultado conta o que acontece passo a passo e mostra a consequência.
- Nunca fala seguida de fala: entre duas falas há sempre narração. Toda cena e todo resultado abrem e fecham com narração,
  em 2 a 4 parágrafos. A fala curta soa como gente falando; a de quem responde pode vir contada na narração.
- `hurt` e `toll` narram a perda com detalhe (onde dói, quem tira, como) antes da frase final.

Exemplo, como medida de tom e tamanho:

> No meio da estrada, um homem de barba rala e uma velha de avental puxam a mesma cabra, cada um pela sua corda. O animal está
> entre os dois com as patas fincadas na cinza, mastigando um pedaço de mapa como se a briga não fosse com ele. {pista}
> A cada puxão, a poeira sobe até os joelhos dos três.
>
> — É minha desde que nasceu! — grita o homem, e dá mais uma volta da corda no punho.
>
> A velha ri sem humor e puxa de volta. A cabra anda meio passo para o lado dela, meio passo para o lado dele, e continua
> mastigando. A gritaria já trouxe dois curiosos até a beira da estrada. A velha aponta o queixo para você e diz que quem não é
> dono de nada aqui pode muito bem decidir.

Resultado `hurt` da mesma cena:

> Você aponta para a velha, e o homem larga a corda de puro espanto. A cabra não aceita a sentença. Abaixa a cabeça, recua três
> passos pela cinza e vem com tudo, antes que alguém pense em segurá-la.
>
> O chifre acerta você logo acima do joelho. A perna dobra, as mãos raspam no cascalho e, por um momento, só se ouve o animal
> voltando a mastigar. Quando você consegue ficar de pé, a perna já inchou contra o pano da calça. Você perdeu {hp} de HP.

## Texto

- Português do Brasil, segunda pessoa ("você"), presente. Dark fantasy contido: gestos e objetos concretos, frases curtas e variadas.
- A escolha é uma ação que se entende antes do toque. A pista é justa: concreta, na cena, sem dizer a conclusão.
- Sem explicar o sentimento, sem moral no fim, sem frase de efeito, sem "não é X, é Y", sem reticências dramáticas.
- Nomes só de fantasia, nunca comuns da vida real. Pessoas novas são gente de passagem; não crie autoridade, facção nem fato histórico.
- NPC conhecido pode ser citado, nunca aparecer. Nada de revelar segredo da história principal.
- Emojis coloridos de celular, um próprio por Encontro, sem 📕 nem 📗.
- Quero situações surpreendentes e diferentes entre si, com humor seco de vez em quando. Evite 20 variações de "alguém pede ajuda".
  Use o que só aquela Região tem: clima, ofícios, objetos, costumes, perigos.

## Fontes, na medida certa

1. A seção da sua Região em `ASTERION_BIBLIA_CANONICA_v4_0_8.md` (busque o título; inclui "Limite de revelação").
2. Um trecho de `docs/specs/ASTERION_SECUNDARIAS_R*_TELAS_PROPOSTA_2026-12-27.md` da sua Região, como exemplo de tom. Não repita as situações.
3. `docs/specs/encontros/codex_<regiao>.json`.

Ao terminar, rode, se tiver Bash, ou confira à mão: `python scripts/check_encounters.py <regiao>`.

## Cuidado com os fragmentos

O jogador pode achar a Memória no primeiro dia na Região. Escolha só trechos que façam sentido isolados e que não
revelem desfecho de missão, chefe derrotado nem segredo listado em "Limite de revelação".
