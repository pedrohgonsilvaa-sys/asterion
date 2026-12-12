# Flagelos: auditoria de dano (AoE) e mortes — 2026-12-11

Autor da análise: Systems Designer. Base: `docs/balance/FLAGELOS_BALANCEAMENTO_V2_2026-12-11.md`
(gerado por `tests/test_flagelos_balance.py` + `tests/flagelo_balance.py`), espec. final
`docs/specs/ASTERION_O_DESPERTAR_DOS_FLAGELOS_ESPEC_FINAL.md` (§8 kits, §9 IA),
`docs/specs/ASTERION_DESPERTAR_DOS_FLAGELOS_DECISOES_TECNICAS.md` (#13 e lacuna C6) e
`docs/balance/ASTERION_ESCALA_NOVA_v1.0.0_FINAL.md` (§3.7).

Termos: AoE = ataque de área (acerta todos os presentes). TTK = tempo até matar o Flagelo.
CD = recarga (turnos até poder repetir a ação). Preparada = golpe de 180% ATQ com CD5.

## Resultado em uma linha

Nenhum código foi alterado. Os valores de `src/asterion/domain/flagelos.py` (HP/ATQ/DEF/AGI e
coeficientes dos kits) batem com a fonte, e não achei erro de cálculo. As duas causas são de
regra/medição, e as correções dependem de decisão do autor. A medição não foi rodada de novo
(ver "Limites desta auditoria").

## 1. Diagnóstico do dano: por que a AoE domina

Há duas causas, e nenhuma é erro de número.

### Causa 1: a AoE sem recarga ocupa o lugar do ataque básico

A IA (`choose_action`, espec. §9 e decisão #13) usa: Preparada pronta, depois a especial de
maior prioridade, depois o básico. Entre especiais, "maior recarga primeiro; sem recarga por
último". Só que a AoE de três Flagelos não tem recarga na espec. (Sopro de Fuligem, Tensão
Compartilhada, Fratura Local), então ela está sempre elegível. Resultado: ela vira o "tapa
buraco" das rodadas em que as outras especiais estão em espera, e o ataque básico nunca é
usado.

Prova no relatório V2 (N = 10, usos por ação):

| Flagelo | Golpe básico | AoE | Observação |
|---|---:|---:|---|
| Varkhenn | 0 usos | Sopro 14 | AoE sem CD |
| Nharvek | 0 usos | Tensão 18 | AoE sem CD |
| Vaelith | 0 usos | Fratura 13 | AoE sem CD |
| Azharel | 14 | Meridiano 14 (CD4) | AoE com CD: básico volta a aparecer |
| Korvann | 17 | Ruptura 17 (CD4) | idem |

Isto já estava anotado na lacuna C6 das decisões técnicas ("implementadas literalmente...
balanceamento a revisar, não alterado").

### Causa 2: a AoE acerta todos, os outros golpes acertam um

Coeficiente por alvo da AoE é 0,80–0,85, menor que o básico (1,00). Mas ela atinge os N
presentes, então o dano total dela é cerca de 0,8 x N. A conta aproximada (ignora DEF) com os
usos do relatório, Nharvek:

- N = 10: AoE = 0,8 x 10 x 18 = 144; o resto = 1,2 x 26 + 0,9 x 27 + 1,8 x 18 = 88. A AoE fica
  com 62% (o relatório mediu 60,6%).
- N = 3: AoE = 0,8 x 3 x 18 = 43; o resto = 88. A AoE fica com cerca de 33%.

Ou seja, a fatia "60 a 70%" é um efeito do N = 10 da ablação. O que importa para o jogador é
o dano por pessoa: golpes únicos se espalham (cada um leva 1/N deles), mas a AoE dá o mesmo
dano a cada um a cada uso, em qualquer N. Em Flagelo com 50 a 200 participantes, o dano
individual quase todo vem da AoE.

### Efeito medido da AoE (relatório V2, N = 10)

Sem a AoE as mortes caem: Varkhenn 42 para 12, Nharvek 47 para 18, Azharel 30 para 12, Korvann
33 para 9, Vaelith 25 para 9. O TTK cai só 10 a 17%, porque quem tira dano do Flagelo é o
ataque dos jogadores.

### Antes e depois

Nada mudou, então antes = depois. Os valores seguem os da fonte (tabela 3.7 da Escala Nova:
Varkhenn 3.841/27/9/8, Nharvek 7.066/49/13/11, Azharel 9.340/62/22/22, Hemrath
14.159/127/31/32, Korvann 27.682/155/66/43, Vaelith 38.241/254/88/88). O teste
`test_baseline_stats_are_untouched_by_the_balance_step` trava esses números.

## 2. Diagnóstico das mortes com 3 participantes (63 a 105 mortes; 139 a 188 min)

Causa principal: o participante medido é o pior caso. É um Sentinela sem equipamento, sem
Talentos, sem Artes, só Atacar, sem Defender, sem cura, e que nunca troca de papel. Nv.10 =
HP 67, ATQ 11, DEF 9 (Escala Nova §3.2), enquanto o Flagelo tem 3.841 HP e ATQ 27.

Conta de conferência (Varkhenn, N = 3):

- O Flagelo tira cerca de 15% do HP de cada jogador por rodada, então cada um morre em ~7
  rodadas e fica ~4 rodadas fora (reentrada de 2 min / 30 s).
- Ciclo ~11 rodadas; 3 jogadores x 303 rodadas / 11 ~ 80 mortes (medido: 85).
- Os jogadores ficam vivos só ~60% do tempo, e cada golpe deles causa ~7 de dano. Por isso 3.841
  HP levam 303 rodadas (151 min).

Ou seja, as mortes e o TTK vêm do mesmo fator: o perfil medido é o piso. Os números do Flagelo
vêm da Escala Nova (`ceil(valor x Comum_nova/Comum_antiga)`, pensados para um jogador com
equipamento Comum), mas a medição não usa equipamento. Tratar 63 a 105 mortes como valor real
seria um erro; elas são o teto dessa hipótese.

Dois fatores que reduzem o tempo real, e que a medição não captura:

1. A rodada de 30 s é só o teto: a rodada fecha antes quando todos agem
   (`application/flagelos.py:803`). Um tempo menor por rodada encurta TTK e mortes na mesma
   proporção.
2. Defender, Artes, Poções e Talentos (a medição não os usa). A tabela "Preparada com
   Defender" do relatório já mostra o efeito: o golpe de 41% cai para 22% (46% prevenido).

O que NÃO é causa: o escalonamento por abandono (não entra na linha N = 3 com 0 passos) e
os coeficientes (batem com a espec. §8).

## 3. Mudanças no código

Nenhuma. Motivos:

- Os valores batem com a fonte (nada a aplicar).
- A IA é decisão explícita do autor (2026-11-25, decisão #13). Mudar a regra "AoE sem recarga"
  exige escolher uma recarga, e a fonte não define esse número.
- Não achei bug de cálculo em `flagelos.py` (escalonamento, `ceil`, escolha de alvos, `due_steps`).
- O HP do Varkhenn (8% a cada 15 min, teto 80%) não foi tocado.

## Limites desta auditoria

- Eu não tenho terminal nesta sessão, então não rodei o pytest nem a medição. A análise usa o
  relatório V2 já gerado e conta aritmética sobre ele. Para remedir depois de qualquer decisão:
  subir o Postgres de teste (porta 55432, o programador cuida do container) e rodar
  `ASTERION_BALANCE_REPORT=docs/balance/<novo>.md pytest -o addopts='' tests/test_flagelos_balance.py`.
- Os arquivos `tests/flagelo_balance.py` têm comentários velhos ("12 rodadas de 10 s",
  "rodadas de relógio (10 s)", linhas 16, 44 e 189). O código já calcula pelo `TURN_SECONDS = 30`
  (reentrada = 4 rodadas), então os números do V2 estão corretos. Corrigir só os comentários
  fica para quem puder editar `tests/`.
- A espec. final §3 ainda diz "rodada global: 10 segundos". O autor decidiu 30 s em 2026-12-11
  (`domain/flagelos.py:40`). Convém registrar no SOURCE_AUTHORITY/decisões técnicas.
- A medição usa `ruleset_version="tdo-1.0.15"` no personagem de teste, enquanto o código vai
  para `baseline-2.0`. Remedir depois da migration.

## 4. Perguntas ao autor

1. A AoE sem recarga (Sopro de Fuligem, Tensão Compartilhada, Fratura Local) deve continuar a
   substituir o ataque básico? Opções:
   - A) Manter como está (é uma decisão sua; Flagelo "de área" por desenho).
   - B) Dar recarga a essas três AoE, e o básico volta a ser usado. Recomendo B com CD4, pois
     Azharel e Korvann já têm AoE com CD4 e a fonte usa esse valor. Você escolhe o número.
   - C) Mudar a IA para tratar ação sem recarga como equivalente ao básico (o básico passa a
     disputar com ela).
2. Qual tamanho de grupo é o alvo de design do Flagelo (3, 10, 50 ou 200)? A AoE pesa mais
   quanto maior o grupo, e hoje não dá para saber qual N é "o normal".
3. Qual perfil de jogador devo medir como referência: Sentinela sem equipamento (como hoje),
   ou um perfil com equipamento Comum da região, Poção e Defender? Sem isso, as 63 a 105 mortes
   com 3 pessoas não têm como ser aprovadas ou reprovadas. Eu não invento os atributos desse
   perfil.
4. Qual TTK e quantas mortes por pessoa você considera aceitável para um grupo de 3? A fonte
   não define meta.
5. Quer que o tempo de rodada de 30 s entre na espec. final (§3 ainda diz 10 s)?
