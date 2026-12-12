# Decisões de balanceamento (Game Director, 2026-12-11)

Origem: o autor delegou o balanceamento aos agentes; meta: "boss de soulslike" (`META_BOSS_SOULSLIKE_2026-12-11.md`). Nada aqui foi aplicado nem medido: são estimativas de papel (modelo `D ~ E - 1,3` da META). O systems-designer aplica e o QA remede (`tests/veu_balance.py`, `tests/flagelo_balance.py`).

Termos: AoE = golpe em todos os alvos. CD = recarga em rodadas. TTK = tempo até matar. D = mortes por jogador. Coeficiente = multiplicador do ATQ no golpe.

## 1. Núcleos F e G do Véu (N=20: F 0,40 e G 0,10 mortes; meta 0,3 a 1,5)

**Decisão:** dar AoE ao kit (uma ação nova em VEU-12 e uma em VEU-15). Não reduzir jogadores por Núcleo.

**Motivo:** reduzir jogadores por Núcleo mexe na regra de divisão da Fase (exige 2 de 3 Núcleos) e na entrada do jogador, enquanto uma AoE nova mantém as regras e atinge todos os jogadores do Núcleo, que é o que falta para haver mortes.

Coeficiente 0,65 e CD5: o mesmo patamar das AoE que já existem no Véu (0,70 a 0,75, CD3 a 4), um pouco abaixo porque VEU-12 e VEU-15 já têm ATQ alto (2,35 e 3,43). A AoE a 0,65 dá cerca de 29% do HP do jogador por alvo, abaixo do teto de 45% de golpe comum. Estimativa: +5,7% do HP por rodada presente, o que leva F a ~1,2 e G a ~1,1 mortes por jogador.

Números a mudar (nenhum valor de `VEU_TUNING` muda):

| Arquivo | Onde | Antigo | Novo |
|---|---|---|---|
| `src/asterion/domain/veu_bestiary.py` | kit de VEU-12 (Amontoado), tupla de ações (hoje 3 ações) | sem AoE | acrescentar `_aoe("onda_de_massa", "Onda de Massa", "0.65", 5)` |
| `src/asterion/domain/veu_bestiary.py` | kit de VEU-15 (O Portador de Dentro), tupla de ações (hoje 3 ações) | sem AoE (tem `movimento_interno`, 2 alvos) | acrescentar `_aoe("costelas_abertas", "Costelas Abertas", "0.65", 5)` |

Nomes das ações são sugestão (texto de jogo; o autor pode trocar). Efeitos de tela: a AoE já tem suporte no motor (VEU-07, 17, 18 usam).

**Riscos e pontos que precisam de atenção:**
- `SOURCE_AUTHORITY.md` (exceção autoral do Véu, 2026-12-11) diz "Mantidos: ... kits". Adicionar ação ao kit contraria essa frase. A mesma exceção diz que os detalhes foram delegados aos agentes, então a mudança cabe nela, mas a frase deve ser atualizada para "kits, exceto a AoE acrescentada a VEU-12 e VEU-15". Não editei a fonte: o programador ou o autor registra isso ao aplicar.
- A AoE alonga o TTK de F e G (jogadores morrem e param de causar dano). Remedir: TTK de F e G a N=20 deve continuar em 9 a 13 min (hoje 12,5 e 12,0, com pouca folga).
- Se F passar de 1,5 mortes em N=20, subir a recarga de 5 para 6 antes de mexer no coeficiente.
- Testes com vetores fixos do Véu (`tests/test_world_event_veu_*.py`, `tests/test_veu_*`) que contam ações do kit vão falhar e precisam ser atualizados.

## 2. TTK do Véu com 10 jogadores (13 a 19,5 min; meta 18 a 26)

**Decisão:** aceitar o desvio. Não mudar o expoente.

**Motivo:** o desvio já está registrado em `SOURCE_AUTHORITY.md` (expoente `N^0,88` mantido, TTK de N=10 não perseguido), o expoente vive em `world_events.HP_SCALE_EXPONENT`, que também rege o Evento Mundial genérico, e o Véu real roda com grupos de 20 ou mais, onde o TTK já está na meta (11 a 14 min).

Números a mudar: nenhum.

**Riscos:** com 10 jogadores a luta dura 13 a 19,5 min (Núcleo I do Chefe 13 min) e fica um pouco curta para o Véu inteiro, mas as mortes estão dentro da meta (1,0 a 2,6) na maioria dos Núcleos, então o grupo pequeno ainda sofre.

**Alternativa não aplicada (precisa de autorização do autor):** usar um expoente próprio do Véu em vez de 0,88. Isso EXIGE ALTERAR `SOURCE_AUTHORITY.md` (a regra "expoente de HP 0,88 mantido") e a especificação final v1.3.0 que a origina, e portanto é uma **decisão que só o autor pode autorizar**. Eu não alterei a fonte e não recomendo agora. Se o autor quiser, o passo seguinte é o systems-designer estimar um expoente alternativo e remedir; não estou propondo valor.

**Ponto extra a olhar (fora do pedido):** o Chefe (Núcleo I) com N=10 mede 0,30 mortes por jogador, fora da meta 1,0 a 3,5. Para o "boss de soulslike" é o número que mais importa. Não defini mudança porque não há medição do que o motivou; peço ao QA que confirme com a remedição e devolva ao Game Director.

## Chefe Núcleo I (decisão do orquestrador)

Decisão: na AoE `linha_impossivel` do VEU-18, coeficiente 0,75 para 0,85 e recarga 3 para 2. Motivo: a Preparada já está em ~57% (teto 60%), então ATQ, HP e expoente N^0,88 ficam intactos e o dano extra vem só da AoE, que atinge todos os jogadores (~0,85/1,75 da Preparada, bem abaixo do teto de 45% de golpe comum); valor de primeira passada, não medido: remedir mortes com 10 jogadores (meta 1,0 a 3,5) e, se passar de 3,5, voltar a recarga para 3.

## 3. Flagelos com 20 jogadores (Korvann 0,10; Azharel 0,25; Nharvek 0,20; meta 0,3 ou mais)

**Decisão:** ajustar, subindo só o coeficiente da AoE de cada um dos três. Não mexer em ATQ, HP, Preparada nem DEF.

**Motivo:** a Preparada dos três já está em 59,1% a 59,4% (teto 60%), então o ATQ não pode subir; o HP maior alongaria o TTK (11 min, teto 13) e a AoE é a ação que atinge todos os 20, e é por onde as mortes aparecem a N=20.

Cálculo (modelo): D alvo ~0,35 (margem acima de 0,3). Korvann precisa de cerca de +18% de dano total, Nharvek +10%, Azharel +7%. A AoE responde por 65 a 75% do dano recebido (tabela de peso das famílias da V5), então o coeficiente sobe cerca de 1,4 vez a porcentagem de dano total.

| Arquivo | Constante | Antigo | Novo |
|---|---|---|---|
| `src/asterion/domain/flagelos.py` | Korvann, `ruptura_de_cabo` (coeficiente da AoE; CD 4 não muda) | `"0.85"` | `"1.05"` |
| `src/asterion/domain/flagelos.py` | Nharvek, `tensao_compartilhada` (coeficiente; CD 4 não muda) | `"0.80"` | `"0.92"` |
| `src/asterion/domain/flagelos.py` | Azharel, `meridiano_divergente` (coeficiente; CD 4, AGI -10% não mudam) | `"0.80"` | `"0.88"` |

Dano por alvo da AoE depois da mudança (estimado do V5: 28,0%, 26,4%, 26,3%): Korvann ~34,6%, Nharvek ~30,4%, Azharel ~28,9%. Todos abaixo de 45% (critério 7 da META).

**Riscos:**
- A V5 foi medida com valores de HP e ATQ antigos; o código já tem os valores novos (por exemplo Korvann HP 17.050). A remedição pode mostrar o ponto de partida diferente dos números do pedido. Se a remedição também der D abaixo de 0,3 depois da mudança, repetir subindo 0,05 por vez no coeficiente, nunca na Preparada.
- Em N=10 a mortalidade sobe de ~13 a 17 para ~15 a 20 mortes por luta (D 1,5 a 2,0 por jogador); continua dentro da meta (1,0 a 3,5). Se algum passar de 3,5, voltar o coeficiente.
- Escalonamento por abandono (+3% ATQ por passo) soma sobre o dano maior; remedir a tabela 6 da V5.
- Testes com vetores fixos (`tests/test_flagelos_balance.py`, `tests/test_flagelos_domain.py`, `tests/test_flagelos_service.py`) vão precisar de novos valores esperados.
- `SOURCE_AUTHORITY.md` não fixa esses coeficientes (a exceção autoral dos Flagelos cobre os números da batalha), então não exige alteração da fonte.

## Ordem sugerida e responsáveis

1. systems-designer aplica as 5 mudanças acima (2 ações novas no Véu, 3 coeficientes nos Flagelos).
2. programador atualiza os testes de vetores fixos e registra a frase de kits em `SOURCE_AUTHORITY.md` com a confirmação do autor (item 1).
3. QA remede Véu e Flagelos e devolve ao Game Director: se algum critério da META continuar fora, nova rodada, um fator por vez.
4. Antes de qualquer `git push` ou merge, perguntar ao autor (regra do projeto).
