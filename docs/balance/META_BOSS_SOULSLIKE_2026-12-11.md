# Meta: "boss de soulslike" em números (DECISÃO DELEGADA, 2026-12-11)

Origem: o autor disse "so quero que o boss pareça um boss de soulslike" e vale para todo o balanceamento. Ele delegou os números ao Systems Designer. Não há número autoral; tudo abaixo é decisão minha, revisável pelo autor.

Termos: TTK = tempo até matar o Boss. D = mortes por jogador na luta. AoE = golpe em todos. Preparada = golpe forte avisado uma rodada antes (180% ATQ, CD5). Perfil = o de `tests/flagelo_balance.py` (Comum, 1 Talento, 3 Artes, Poção x3, Defender).

## O que é um boss de soulslike (e como medir)

Em soulslike o boss: (1) mata você algumas vezes; (2) mostra o golpe forte antes, e quem reage sobrevive; (3) não cai por força bruta nem num golpe só; (4) a luta é longa o bastante para ter fases de pressão e curta o bastante para repetir.

| # | Critério | Meta (perfil de referência) | Fonte do número |
|---|---|---|---|
| 1 | TTK, N = 20 | 9 a 13 min (18 a 26 rodadas de 30 s) | Decisão minha: ~20 rodadas permitem 4 a 5 ciclos de Preparada (CD5) e 5 AoE; abaixo disso não há padrão a aprender |
| 2 | TTK, N = 10 | 18 a 26 min | Idem; TTK escala ~ 1/N (medido: 26/12,5 em V3) |
| 3 | D com N = 20 | 0,3 a 1,5 | Decisão minha: ao menos 1 morte a cada 3 jogadores (senão não parece perigoso); acima de 1,5 vira punição |
| 4 | D com N = 10 | 1,0 a 3,5 | Decisão minha: grupo mínimo sofre mais, mas ainda ganha; 3,5 = ~1 morte por 6 min por jogador |
| 5 | Preparada, sem Defender | 45% a 60% do HP máx. do jogador | Decisão minha: dói muito sem reação, não mata de vida cheia (com crítico 1,5x fica < 90%) |
| 6 | Preparada, com Defender | ~25% a 35% (Defender previne ~45%, medido) | Medido na V3; reagir ao aviso tem de valer |
| 7 | Golpe comum (não Preparada) | até 45% do HP máx. | Decisão minha: só a Preparada é "o golpe forte" |
| 8 | Ações por Flagelo | Preparada + AoE + 2 golpes; nenhuma resolve a luta sozinha | Kit da espec. §8 |
| 9 | Diferença de TTK entre Flagelos | máx ÷ mín <= 1,3 no mesmo N | Margem de 1,5 do limiar de outlier da V3 |
| 10 | Nada se resolve com um ataque só | HP do Boss >= 20 ações médias de um grupo de 10 | Já vale (TTK >= 18 min) |

Modelo usado para estimar sem terminal (aproximação, a remedição manda): `D ~ E - 1,3`, com `E = dano por rodada presente x rodadas / 100` em fração do HP; 1,3 = vida cheia + 3 Poções (~22% cada) com algum desperdício. Calibrado com a V3 (Varkhenn N=10: E 2,3 -> D 1,0 medido; N=20: E 1,0 -> D 0).

## Valores (antes -> depois)

Valores vigentes em `src/asterion/domain/flagelos.py` (2026-12-11, depois da decisão do Game Director). A coluna "TTK / D" são as estimativas de papel anteriores, pendentes de remedição (a medição V6 precisa de Postgres e não rodou).

| Flagelo | HP atual | ATQ atual | Coef. da AoE (CD4) | Estimativa D (N=20 / N=10) | TTK N=20 / N=10 |
|---|---|---|---|---|---|
| Varkhenn | 2.640 | 62 | 0,80 (Sopro de Fuligem) | 0,5 / 3,0 | ~10 / ~21 |
| Nharvek | 4.450 | 98 | 0,92 (era 0,80) | 0,3 / 2,5 | ~12 / ~24 |
| Azharel | 7.190 | 146 | 0,88 (era 0,80) | 0,35 / 2,7 | ~12,5 / ~24 |
| Hemrath | 10.125 | 241 | 0,85 (Soro Corrosivo) | 0,3 / 2,5 (depende do kit abaixo) | ~12,7 / ~25 |
| Korvann | 17.050 | 380 | 1,05 (era 0,85) | 0,35 / 2,35 | ~12 / ~24 |
| Vaelith | 30.210 | 597 | 0,80 (Fratura Local) | 0,3 / 2,5 | ~12,5 / ~25 |

DEF, AGI, recargas e a Preparada não mudam. Os coeficientes de Nharvek, Azharel e Korvann subiram por `DECISOES_BALANCEAMENTO_2026-12-11.md` (item 3). Conferência do critério 5 (Preparada sem Defender, da V3 x fator ATQ): Varkhenn 55%, Nharvek 60%, Azharel 60%, Hemrath 59%, Korvann 59%, Vaelith 60%. Golpe comum maior: Varkhenn Peso do Entulho 17,4% x 2,3 = 40%; Vaelith Reflexo 41,6%. Dano escala ~linear com ATQ (`combat_math.direct_damage`: ATQ x coef x (1 - DEF/(DEF+K))).

Por que ATQ sobe tanto: dano por jogador por rodada não depende de N (AoE acerta todos), mas o TTK cai com N. Para o N=20 ter mortes, o dano por rodada precisa subir ~2x a 2,5x. O teto é o critério 5.

Mudança de kit (Hemrath): Soro Corrosivo era golpe único (CD3). Hemrath era o único sem AoE: com golpe único, o dano por jogador cai pela metade a cada dobro de N e nenhum ATQ dentro do critério 5 dava mortes a N=20 (estimei E=0,9 -> D=0). Agora é AoE (0,85, CD4, Veneno), como Azharel/Korvann. Alternativa descartada: golpes em 3 alvos (cobre só 15% do grupo de 20).

## Limites e riscos

- Tudo isto é estimativa de papel. Não rodei nada. A remedição pode pedir ajuste fino do ATQ (um fator por vez).
- Hemrath: a estimativa assume que o novo AoE se comporta como o de Azharel. Maior incerteza.
- Nharvek e Korvann: TTK alto vem da DEF do Flagelo; usei HP menor em vez de mexer na DEF.
- Escalonamento por abandono (+3% ATQ por passo) agora pesa sobre ATQ maior; remedir a tabela 6 da V3.
- O perfil não tem Esquiva forte nem ranking; jogadores melhores que o perfil terão D menor.
- A Ruptura do Véu fica para depois da nova batalha. Os mesmos critérios 1 a 10 se aplicam, com a Ruptura medida pelo seu próprio perfil.
- Testes com vetores fixos: nenhum teste de Flagelo fixa os coeficientes 0,85 / 0,80 das três AoE (os `0.80` em `test_flagelos_domain.py` e `test_flagelos_final.py` são outro parâmetro). Não rodei.
