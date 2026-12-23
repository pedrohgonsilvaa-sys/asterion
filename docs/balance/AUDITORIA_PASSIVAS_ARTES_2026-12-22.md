# Auditoria de Passivas, Recursos, Caminhos, Artes, Talentos e Marcas (2026-12-22)

Status: **PROPOSTA**. Nada foi alterado em `src/`. Todo valor de ganho (%) é **estimativa de leitura do código**, não medição.

Base do cálculo: luta solo de 5 a 9 ações (uso 7). `H` = um golpe normal do inimigo. Golpe Preparado ≈ 1,6 H (ex.: Salto Predatório 1,84 contra Mordida Alfa 1,15).

A revisão `ASTERION_REVISAO_ARTES_TALENTOS_SOULSLIKE_v0.1.0` **não foi aprovada** (nada em `DECISIONS.md`; Defesa Perfeita e Exposição não existem no motor). Só a L10 aparece citada, como não aprovada (Escala Nova §2.4: Comum permite 1 Poção por luta, não 3).

## 1. Achado principal: no Nv.1 quase toda passiva de Classe vale zero

| Classe | Recurso no Nv.1 a 3 (só a 1ª Arte) | Quando passa a valer |
|---|---|---|
| Sentinela | Retaliação não tem bônus próprio: 0% | Nv.22 (Golpe de Ruptura, Devastador) ou Nv.34 (Golpe de Rechaço) |
| Errante | Corte Veloz não aplica DoT nem Debuff: sem Brecha e sem Oportunismo, 0% | Nv.4 (Ferida Profunda) |
| Vigia | Mira só dá bônus no Caminho Atirador: 0% | Nv.10 (Atirador). Rastreador quase nunca |
| Tecelão | Trama exige Arte diferente: 0% | Nv.4 |
| Oráculo | Presságio expira antes da Recarga: **impossível de usar** | Nv.7 (2ª Arte de dano) |
| Luminar | Fulgor só é consumido por Cura ou Barreira: 0% | Nv.4 (Renovação) |

Presságio, passo a passo: Sinal Funesto no turno T cria a marca com 2 turnos. Ela some no fim de T+2. A Arte (Recarga 2) só volta em T+3.

## 2. Mudanças que o autor precisa aprovar (ordem de importância)

| # | Arquivo | Constante ou ID | Hoje | Proposto | Motivo |
|---|---|---|---|---|---|
| 1 | `domain/combat.py` (`_prepare_path_action`) | novo `CONTRA_ATAQUE_BONUS` | não existe | Defender um golpe Preparado: próximo Ataque Básico ou Arte de dano, em 1T, com **+60% de potência** | Ver §3 |
| 2 | `domain/combat.py:3456` (`_new_omen`) | duração do Presságio (`PRESSAGIO_DURATION`) | 2T (3T com Sinal Persistente) | **3T** (4T) | Conserta o Presságio nos níveis 1 a 6. Vale cerca de +4% de dano (+12% em quase toda Sinal Funesto depois da 1ª) |
| 3 | `domain/class_resources.py` + `combat.py:3972` | novo `MIRA_BONUS_BASE` | 0 | **+2% de dano por Mira**, sem Caminho e no Rastreador. Atirador fica como está | Hoje a passiva é vazia. Ganho: cerca de +4% de dano (Atirador: cerca de +5%) |
| 4 | `class_resources.py` + `combat.py` (`_consume_retaliation`) | novo `RETALIATION_BONUS_BASE` | 0 | **+30% de potência** ao consumir; soma com o item 1 (+90% contra Preparado) | A Sentinela é a Classe de defender e hoje não ganha nada até Nv.22 |
| 5 | `domain/class_trials.py:657` | `class_art.errante.corte_veloz` | 115% | **135%** | Errante é o pior do Nv.1 (67% de derrota). Cerca de +6% de dano |
| 6 | `class_trials.py:476` | `class_art.sentinela.golpe_de_guarda` | 110% | **125%** | 2º pior (57%). Cerca de +4% |
| 7 | `class_trials.py:851` | `class_art.vigia.disparo_preciso` | 115% | **125%** | 3º pior (55%). Cerca de +3% |
| 8 | `class_resources.py` | `BRECHA_BONUS_SABOTADOR` | +6% | **+10%** (igual ao sem Caminho) | Escolher o Caminho hoje **piora** a passiva |

Itens 5 a 7: aplique **só se** o ajuste das criaturas não bastar para o Nv.1. Os três mudam também os textos (`art_texts.py`) e o GDD §49.

### Segunda leva (só depois de medir)

| Arquivo | Constante | Hoje | Proposto | Motivo |
|---|---|---|---|---|
| `combat.py:50` | `PVP_HEALING_RATE` | 0,90 | **0,75** | PvP, ver §5 |
| `talents.py` | os `+1% ATQ` e `+1% HP` do Nv.5 (12 Talentos) | +1% | **+3%** | Com números pequenos e arredondamento para cima, +1% vira 0 ou 1 ponto. Iguala ao `+3% AGI` |
| `combat.py:1787` | chance do Eco do Véu (Velado) | 25% | **50%** | Raça mais fraca: só afeta efeitos de 2T ou mais, que quase não existem no começo |

## 3. Defender: fazer a leitura do aviso valer a pena

Conta de hoje: defender o Preparado poupa 0,45 × 1,6 H = 0,72 H, mas a ação perdida custa cerca de 1 H (um turno a mais do inimigo). Saldo: **−0,28 H**. Isso bate com a sua medição (Defender não reduz derrotas).

**Opção A (recomendada): Contra-ataque.**
- Regra: Defender quando há golpe Preparado contra você dá +60% de potência no próximo golpe, por 1T.
- Saldo: −0,28 H + 0,6 ação = **cerca de +0,3 H** (3% a 4% de vida por golpe avisado). Com +50%, +0,2 H.
- O motor já sabe detectar a resposta (`response_to_prepared_action_instance_id`, `combat.py:4814`). O bônus entra no mesmo lugar da Brecha (`damage_power`). Não cria tela nem sistema.
- Não afeta o PvP, porque jogadores não têm golpe Preparado.

**Opção B: defesa forte + Exposição do inimigo.**
- Contra o Preparado, Defender reduz 60% (e não 45%), e quem atacou fica com −30% DEF por 1T (mesmo efeito da Quebra-Postura).
- Saldo: cerca de +0,15 H. Mais fraca que a A.
- O teto de redução ativa é 65% (`combat_math.py:305`), então o Cinéreo quase perde a vantagem.

Nenhuma opção mexe na regra "não Defender duas vezes seguidas". Ao medir, o jogador simulado "bom" já defende o Preparado e serve como está.

## 4. Comparação dos efeitos (estimativa por luta)

### Raças
| Raça | Valor aproximado | Veredito |
|---|---|---|
| Remanescente | +1,5% dano e +2% vida efetiva | Manter |
| Hemário | 0 a 5% de vida, só em luta apertada (≤40% HP; ao menos 1 de HP por golpe) | Manter |
| Alvorano | 0 a 5% (só quando +5% AGI muda quem age primeiro; −12% em Debuff) | Manter |
| Cinéreo | cerca de 1% de vida por Defender avisado; 0 para quem não defende | Manter: o item 1 já o valoriza |
| Velado | 0 a 2% | Fraco (2ª leva) |

Todas são pequenas e próximas. Não são prioridade.

### Caminhos (Nv.10+)
| Caminho | Passiva na prática | Veredito |
|---|---|---|
| Devastador | +12% quase sempre ligado (golpe inimigo costuma passar de 8% do HP): cerca de +7% de dano | Forte, manter |
| Carrasco | cerca de +3% de dano, mais +7% ATQ | Manter |
| Atirador | cerca de +5% de dano | Manter |
| Bastião | barreira de 4,4% ao defender, +10% Barreiras, +7% DEF | Manter (melhora com o item 4) |
| Conjurador / Rúnico | +15% em cerca de 1 a cada 3 ações: cerca de +5% | Manter |
| Guardião / Inquisidor | +15% só alternando dano e suporte: 3% a 5% | Manter |
| Agoureiro | +16% contra +12%: cerca de +1% a mais | Fraco, mas compensado por Condenação (+20%) |
| Invocador | 0% até ter 2 manifestações (Nv.22) | Fraco entre 10 e 21; medir |
| Sabotador | +1T em Debuff curto: 2% a 3%; Brecha menor | Fraco (item 8) |
| Rastreador | Mira sem efeito: cerca de 0% | **Inútil hoje** (item 3) |

### Artes
- A 1ª Arte (Recarga 2) sai em 1 a cada 3 ações: cada +10 pontos percentuais nela ≈ +3% de dano por luta.
- Oráculo: o −8% ATQ de Sinal Funesto fica ligado cerca de 2/3 do tempo (cerca de 5% de vida). Já compensa o dano baixo (48%).
- Artes de Recarga 5 (Nv.52) saem no máximo 1 ou 2 vezes por luta. É o esperado.

### Talentos
- **Dependem de algo vazio:** Mira Estável (sem Atirador), Retaliação Persistente (sem quem consuma a Retaliação; o item 4 resolve), Trama/Contraluz antes da 2ª Arte.
- **Demoram a render:** bônus em alvo ≤35%/40% (só o fim da luta, cerca de +1,5% de dano) e DEF com HP ≤35% (cerca de 1% de vida). Manter.
- **Condicionais de raridade:** −8% de DoT e Postura de Ferro (+2 p.p.): menos de 1%. Manter; não vale o retrabalho.
- **Tiers vazios** (10, 20, ...): não travam ninguém. São 12 pontos para 18 Talentos. Não criar agora.
- **Sinal Persistente** continua útil após o item 2.

### Marcas de Legado
Nenhum atributo de combate. **Não mudar.** (4 das 10 estão marcadas como indisponíveis no código: é conteúdo pendente, não balanceamento.)

## 5. PvE contra PvP

| Efeito | No PvP | Ação |
|---|---|---|
| Cura do Luminar (Renovação 85%, Cura Solar 100% do ATQ, ×0,9) | Uma cura vale 1,3 a 1,5 golpe básico recebido. Com Égide, pode arrastar a luta até a Exaustão (turno 20) | Medir; se arrastar, `PVP_HEALING_RATE` 0,75 |
| Devastador | +12% quase permanente | Medir |
| Sabotador e Oráculo (−12% ATQ, −8% ATQ quase permanentes) | Mais fortes que no PvE | Manter, medir |
| Atirador com Olho da Vigília | PER chega perto do teto 30; CRIT cerca de 34 (teto 40) | Os tetos já seguram |
| Alvorano | Iniciativa pesa mais | Manter |
| Barreiras, Esquiva, Crítico | Já limitados (35% HP, 25%, 40%) | **Não mudar** |
| Itens 2, 3, 4, 8 | Valem também no PvP | Medir junto |

## 6. Contradições (texto ou código contra a fonte)

Não mudam regra. Corrigir texto ou código.

1. `class_resources.py`, Retaliação: o texto diz "acumula a força recebida" e "libera de uma vez". GDD §56.2 e o motor: não há bônus próprio. Se o item 4 for aprovado, o texto passa a ser verdadeiro.
2. `class_resources.py`, Mira: o texto diz que **toda** Mira aumenta PER e Crítico. GDD §49 e §56.4 e o motor: só o Atirador.
3. `art_texts.py`, Passo Velado: "quase impossível de acertar". GDD §49 e o motor: +15 p.p. de Esquiva.
4. Durações mostradas na tela (`TRAMA_DURATION`, `PRESSAGIO_DURATION`, `LUMINAR_DURATION`) **não são usadas pelo motor**, que tem 2 e 3 escritos direto (`combat.py:3456`, `4644`, `4663`). Ligar o motor às constantes, para "o código já usar os números" no futuro.
5. Barreira da Fortaleza: GDD 4%, motor 4,4% (lacuna L5 já anotada).

## 7. Não precisa mudar

- Ataque Básico (100%), Recargas, regra de Defender duas vezes, Poção (22%, limites).
- Barreiras e Cura própria no PvE (L8 e L9 da revisão antiga): com 5 a 9 ações e Nv.1 perdendo muito, endurecer agora pioraria.
- Exposição em Artes de Recarga 5: não aplicar agora.
- Tecelão (melhor do Nv.1, 43%), Luminar e Oráculo (Artes).
- Brecha base e Carrasco, Oportunismo, Trama, Presságio e Fulgor (os percentuais).
- Caminhos: os bônus de atributo (HP/ATQ/DEF/AGI).
- Marcas de Legado.

## Lacunas para o autor

1. Contra-ataque: opção A (+60%, recomendada), A com +50%, ou B?
2. Aprovar os itens 2, 3, 4 e 8 (consertam passivas vazias ou que pioram)? Recomendo sim.
3. Itens 5 a 7: aplicar já ou esperar o ajuste das criaturas? Recomendo esperar a medição.
4. Retaliação soma com o Contra-ataque? Recomendo sim.

## Critérios de aceite

- CA1. Defender com golpe Preparado contra o personagem dá o bônus no próximo golpe de dano, uma vez, e ele some após 1T. Defender golpe comum não dá.
- CA2. Só Sinal Funesto no Nv.1: a 2ª utilização consome o Presságio.
- CA3. Vigia sem Caminho com 2 Miras causa +4% de potência; o Atirador não muda.
- CA4. Sentinela: o golpe que consome Retaliação tem +30%.
- CA5. Os números da tela Passivas vêm das mesmas constantes que o motor usa.
- CA6. Remedir com `scripts/sim_desbravar.py`: o jogador "bom" perde menos que o "normal" em todos os níveis medidos.
