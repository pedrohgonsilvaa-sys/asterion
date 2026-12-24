# Auditoria de eventos e chefes em grupo (2026-12-22)

## 0. O que foi e o que não foi medido

**Nada foi rodado.** Este agente não tinha terminal. Não executei Python, testes nem Docker.

- Flagelos e Véu: li as últimas medições gravadas (`FLAGELOS_BALANCEAMENTO_V6_2026-12-11.md` e `VEU_MEDICAO_V3_2026-12-11.md`) e conferi contra o código atual.
- Masmorras, chefes e caçada em grupo: contas à mão sobre as fórmulas do código. São **estimativas**.

**Termos**
- **TTK**: tempo até matar o chefe.
- **Mortes (D)**: mortes por jogador na luta.
- **AoE**: golpe em todos os jogadores.
- **Preparada**: golpe forte avisado antes.
- **N**: número de jogadores.
- **Motor**: o código que resolve o combate.

**A v1.92 invalida as medições?** Pelo código, não.
- A v1.92 mudou a troca de rodada em `domain/combat.py` (`_advance_turn_cursor`).
- Flagelos e Véu resolvem a rodada por `veu_combat.resolve_batch` (todos agem ao mesmo tempo, uma ação cada). Os dois medidores também.
- O motor de `combat.py` entra só no cálculo do perfil do jogador (dano, cura), não na ordem dos turnos.
- Limite: não pude ver o histórico do Git. Conferi que HP, golpes em % e AoE das medições batem com as constantes atuais. Uma mudança posterior em Talento ou Arte não seria vista assim.

## 1. Medido contra a meta

Meta: `META_BOSS_SOULSLIKE_2026-12-11.md`.

### Flagelos (medição V6)

| Critério | Meta | Varkhenn | Nharvek | Azharel | Hemrath | Korvann | Vaelith |
|---|---|---:|---:|---:|---:|---:|---:|
| TTK N=10 (min) | 18 a 26 | 22,0 | 24,5 | 23,5 | 23,5 | 24,0 | 23,5 |
| TTK N=20 (min) | 9 a 13 | 10,0 | 11,0 | 11,0 | 10,0 | 11,0 | 11,0 |
| Mortes N=10 | 1,0 a 3,5 | 1,9 | 1,9 | 1,7 | 2,1 | 2,0 | 1,5 |
| Mortes N=20 | 0,3 a 1,5 | 0,65 | 0,50 | 0,55 | 0,75 | 0,45 | 0,30 |
| Preparada sem Defender (% HP) | 45 a 60 | 55,4 | 59,3 | 59,4 | 59,3 | 59,1 | 59,8 |
| Preparada com Defender (% HP) | 25 a 35 | 30,4 | 32,9 | 32,6 | 32,6 | 32,5 | 32,9 |
| Maior golpe comum (% HP) | até 45 | 40,2 | 39,3 | 41,1 | 32,9 | 34,6 | 41,5 |

**Resultado: todos dentro da meta.** A maior diferença de TTK entre Flagelos é 1,11 (limite 1,3).

Fora da meta escrita, para o autor saber:
- **N=30** (o lançamento prevê 20 a 30 jogadores): TTK 6,5 a 7,5 min e mortes de 0 a 0,07. O chefe não ameaça.
- **Abandono no máximo** (10 passos, N=10): TTK 46 a 49 min e 4,5 a 5,5 mortes por jogador.

### A Ruptura do Véu (medição V3, jogadores divididos entre Núcleos)

| Critério | Meta | Medido | Situação |
|---|---|---|---|
| Mortes N=10 | 1,0 a 3,5 | 1,0 a 2,6 | dentro |
| Mortes N=20 | 0,3 a 1,5 | 0,5 a 0,8 | dentro |
| TTK N=20 | 9 a 13 min | 12 a 14 min | Núcleos A (14,0), D e F (13,5) passam do teto |
| TTK N=10 | 18 a 26 min | 15 a 19,5 min | C, E, F, G, H, I curtos; desvio já aceito |
| Preparada do Chefe, sem e com Defender | 45-60 / 25-35 | 56,2 / 31,2 | dentro |
| Maior golpe comum | até 45% | 44,6% | dentro |

Atenção: se **todos vão ao mesmo Núcleo**, o TTK cai para 4,5 a 7 min e quase ninguém morre (Núcleos A a H).

### Masmorras, chefes e caçada em grupo (estimativa, 1 a 4 jogadores)

**Dano recebido por jogador na luta, comparado ao Solo.** Vale para chefe que bate em um alvo por vez, sem AoE, com o grupo dividindo os golpes. Sai direto das fórmulas.

| Conteúdo | HP e ATQ por jogador extra | N=1 | N=2 | N=3 | N=4 |
|---|---|---:|---:|---:|---:|
| Masmorra e Juramento (chefe) | +78% / +7% | 100% | 48% | 32% | 25% |
| Caçada em Grupo | +72% / +8% | 100% | 46% | 31% | 25% |
| Chefe de Campanha | +55% / +4% | 100% | 40% | 25% | 19% |

Ou seja: **em quatro, cada jogador sofre um quarto ou menos do que sofre sozinho.** O chefe age uma vez por rodada e o ATQ quase não cresce. Só a AoE compensa.

**Dois chefes de Masmorra conferidos**, no nível recomendado, com equipamento Comum completo:

| Chefe | Ações do jogador para matar, Solo | Golpes para matar, grupo de 4 (rodadas) | Golpe comum (% HP) | Preparada (% HP), N=1 / N=4 |
|---|---:|---:|---:|---:|
| O Sem-Nome, Nv.7 (Cripta) | cerca de 15 | cerca de 12 | cerca de 10% | 16% / cerca de 21% |
| Custódio do Primeiro Selo, Nv.10 (Galerias) | cerca de 24 | cerca de 18 | cerca de 8% | 13% / 16% |

- Perfil Nv.10: o medido na V6 (HP 92, DEF 14, ataque 10, Artes 13/11/9). Perfil Nv.7: estimado pela curva de nível.
- Os dois chefes têm AoE (0,89 e 0,75 de ATQ). No Custódio, o grupo de 4 sofre por jogador cerca de um terço do Solo.
- A Preparada fica muito abaixo dos 45% a 60% usados nos Flagelos. Essa meta foi definida para Flagelo; aplicá-la à Masmorra é decisão do autor.
- **Não conferi** os kits dos outros chefes, a pressão, os adds nem a corrida inteira de 5 lutas.

**Evento Mundial genérico** (cada jogador luta 1 contra 1, o HP do chefe é comum a todos):
- Nv.10, fase Bruto: cerca de 18 ações por fase com N=1 e cerca de 13 por jogador com N=20.
- Golpe de coeficiente 1,0: cerca de 7% do HP (N=1) e 9% (N=20). É fraco para um chefe.

## 2. Mudanças, em ordem de importância

### 2.1 Contradição da fonte (o código não acompanhou o GDD)

**C1. Base do chefe do Evento Mundial e do Juramento ficou na escala antiga.**
- O GDD v1.8.0 (§49.6, vigente) define o Chefe de Masmorra como categoria Chefe (HP 200%, ATQ 150%) com HP x 3,00/2,20. Resultado: **HP 272,7%, ATQ 150%**.
- O código diz usar "a base Solo do Chefe de Masmorra", mas usa **HP 300%, ATQ 110%**, que é o valor anterior.
- Efeito visível: na Provação, o **Elite bate mais forte (150%) que o Chefe (110%)**.

| Arquivo | Constante | Hoje | Pelo GDD |
|---|---|---|---|
| `domain/world_events.py` | `BOSS_BASE` (HP; ATQ) | 3,00; 1,10 | 3,00 x 2,00 / 2,20 (= 2,727); 1,50 |
| `domain/oaths.py` | `BOSS_BASE` (HP; ATQ) | 3,00; 1,10 | idem |

- Efeito estimado: ATQ do chefe +36%, HP -9%.
- Confirmar antes com o autor: a decisão dele foi "usar a base da Masmorra". Se ele preferir manter 300/110, não há mudança, só corrigir o comentário.
- Testes com vetores fixos (`test_oaths_expeditions_domain.py` e os de Evento) precisarão mudar.

**C2. Número antigo solto no Evento Mundial.**
- `domain/world_events.py`, `_BOSS_CATEGORY_HP`: hoje 2,20; a categoria Chefe do motor é 2,00 (`road.CATEGORY["boss"].hp`).
- O HP final não muda, porque `application/world_events.py` sobrescreve os atributos depois.
- Muda só o que o motor calcula antes disso (Barreira ou Cura do chefe): sai 272,7% em vez de 300%. `oaths.py` já usa o valor certo.

**C3. Documentação atrasada.** `SOURCE_AUTHORITY.md` diz que os valores do Véu são "não medidos". Já há a medição V3. Não editei.

### 2.2 Mudanças que o autor precisa aprovar

**A1. Perigo em grupo nas Masmorras.** É o maior furo encontrado.

| Opção | Mudança | Efeito estimado |
|---|---|---|
| a | Manter | 4 jogadores seguem sofrendo 25% a 33% do Solo |
| b (recomendo) | ATQ por jogador extra no chefe de Masmorra: 0,07 para 0,30 | N=4: fator 1,21 vira 1,90. Dano por jogador sobe cerca de 57% (de 25% para 39% do Solo sem AoE; de 33% para 52% no Custódio). Preparada do Custódio a 24% do HP, golpe comum a 14%. Solo não muda |
| c | Dar ou reforçar AoE em cada chefe | Mais preciso, mas exige rever kit por kit |

- O 0,30 é **proposta minha**, não vem da fonte. Muda o GDD §49.6.
- Lugares: `tdo_crypt.py`, `tdo_galleries.py`, `vde_fosso.py`, `vde_santuario.py`, `nareth_dungeons.py` (duas vezes), `varzeas_dungeons.py`, `altos_pedreira_dungeon.py`, `altos_bastilha_dungeon.py`, `confins_arquivo_dungeon.py`. Também conferir `confins_contradictions_dungeon.py`, que não apareceu na busca pela fórmula.
- Não recomendo subir o ATQ Solo: os 6 consumíveis são da corrida inteira, e +50% de ATQ deixaria o Solo no limite no Custódio.

**A2. Chefe bate mais fraco que monstro comum.** Na fonte, Comum tem ATQ 175% e Chefe 150% (Custódio, blindado: 132%). O código está certo. Pergunta ao autor: o chefe de Masmorra deve ter golpes pesados como o Flagelo (Preparada perto de 45% do HP)? Só a Preparada precisaria crescer muito, o que exige mudar o teto de 150% a 190% da fonte. Por isso não proponho número.

**A3. Flagelos com 30 jogadores.** Mortes perto de zero. Opções: (a) aceitar, já que a meta só cobre N=10 e N=20 (recomendo, até haver dados reais); (b) criar meta para N=30 e subir a AoE, o que aumenta também as mortes com 10.

**A4. TTK do Véu, Núcleos A, D e F com 20 jogadores.** Recomendo **não mexer** (no máximo 1 min acima). Se quiser ajustar, em `veu_bestiary.VEU_TUNING`, só o fator de HP:

| Criaturas | HP hoje | Novo | TTK N=20 estimado |
|---|---:|---:|---:|
| VEU-01, 02, 03 (A) | 0,79 | 0,73 | 14,0 para 13,0 |
| VEU-09, 13 (D) | 1,70 | 1,64 | 13,5 para 13,0 |
| VEU-12, 14 (F) | 0,83 | 0,80 | 13,5 para 13,0 |

Custo: o TTK com N=10 também cai, e o Núcleo A sairia da faixa de 18 a 26 min.

### 2.3 Para conferir com terminal
1. `tests/test_flagelos_balance.py` e `tests/test_veu_balance.py` (precisam de Postgres descartável).
2. Um medidor novo para Masmorra com 1 a 4 jogadores sobre o motor real. Hoje não existe.

## 3. Números espalhados hoje

| Sistema | Onde | O que há |
|---|---|---|
| Evento Mundial | `world_events.py` | expoente 0,88; ATQ +1,5% por jogador (teto +60%); base 3,00/1,10/1,10/1,00; limite 200; Coroas 0,40; 2 básicos; XP 8% |
| Véu | `veu_bestiary.py` | usa `phase_scale` do Evento; categorias próprias; `VEU_TUNING` |
| Flagelos | `flagelos.py` | tabela fixa por chefe; abandono +8% HP e +3% ATQ; Coroas 0,50 |
| Masmorras | 9 arquivos `*_dungeon*.py`, `vde_*`, `tdo_*` | +0,78 / +0,07 e 3/2,20 **copiados em cada um**; fatores de dificuldade em `dungeons.py`, repetidos em `tdo_crypt.py` e `tdo_galleries.py` |
| Juramentos | `oaths.py` | +0,78 / +0,07; base própria; pontos, níveis e recompensas |
| Caçada em Grupo | `application/group_hunts.py` | tabela 1,72/2,44/3,16 e 1,08/1,16/1,24 (está na camada de aplicação, não no domínio) |
| Campanha | `campaign_combat.py` | tabela 1,55/2,10/2,65 e 1,04/1,08/1,12 |
| Expedições | `expeditions.py` | não tem combate: pontos 100/50/25 (sem resposta: 20), cortes 100/180/240, recompensas |

## 4. Desenho do módulo único (não implementado)

**Arquivo:** `src/asterion/domain/encounter_params.py`. É um "módulo de parâmetros": um arquivo só com os números, que os outros consultam.

```python
@dataclass(frozen=True)
class EncounterProfile:
    base: tuple[StatMultipliers, ...]   # fatores antes do grupo
    hp_rule: str                        # "linear" ou "power"
    hp_value: Decimal                   # passo por jogador, ou expoente
    attack_step: Decimal                # ATQ por jogador extra
    attack_cap: Decimal | None
    min_players: int
    max_players: int
    clamp: bool                         # True corta N no limite; False dá erro
```

**Constantes (valores atuais, sem mudar nada)**

| Categoria | Base | HP | ATQ extra (teto) | N |
|---|---|---|---|---|
| `evento_mundial` | 3,00 / 1,10 / 1,10 / 1,00 | N^0,88 | 0,015 (0,60) | 1-200, corta |
| `masmorra_chefe` | `CATEGORY["boss"]`, depois HP 3/2,20 | +0,78 | 0,07 | 1-4 |
| `juramento_chefe` | 3,00 / 1,10 / 1,10 / 1,00 | +0,78 | 0,07 | 1-4, erro |
| `juramento_elite` | `CATEGORY["elite"]` | +0,78 | 0,07 | 1-4, erro |
| `cacada_grupo` | a categoria da criatura | +0,72 | 0,08 | 1-4 |
| `campanha_chefe` | os atributos da criatura | +0,55 | 0,04 | 1-4, erro |
| `veu_comum`, `veu_elite`, `veu_chefe` | `veu_bestiary.CATEGORY` | N^0,88 | 0,015 (0,60) | 1-200, corta |

Também no módulo: `WORLD_EVENT_ENGINE_BOSS_HP = 2,20` (guarda o comportamento atual de C2 até o autor decidir).

**Funções**

```python
def group_scale(category: str, players: int) -> StatMultipliers: ...

def encounter_stats(
    level: int,
    category: str,
    players: int,
    archetype: str = "balanced",
    extra: tuple[StatMultipliers, ...] = (),   # dificuldade, VEU_TUNING, adds
) -> CombatStats:
    profile = PROFILES[category]
    return enemy_stats(
        level, *profile.base, ARCHETYPE[archetype],
        group_scale(category, players), *extra,
    )   # devolve HP, ATQ, DEF, AGI com um único ceil no fim
```

**Regras para reproduzir exatamente**
- Um só `ceil` (arredondar para cima), no fim. É o que `enemy_stats` já faz.
- Manter a ordem das multiplicações de cada sistema, para não mudar 1 ponto por arredondamento.
- Antes de trocar qualquer chamada, um teste compara antigo e novo em níveis 1 a 60, todos os arquétipos e todos os N.
- Flagelos ficam fora: HP e ATQ são uma tabela por chefe, e o que cresce é o abandono, não o N.
- O módulo importa de `road` e `combat_math`. `world_events` passa a importar dele (nunca o contrário).

**Evento novo:** escolhe uma categoria e chama `encounter_stats(30, "evento_mundial", 20, "brute")`. Não define número próprio. Se precisar de ajuste, passa em `extra` e registra a aprovação.
