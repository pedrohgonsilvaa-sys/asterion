# Balanceamento geral (2026-12-22)

**Situação:** implementado no ramo `feat/balanceamento-geral`. Não publicado.
O autor respondeu às perguntas e deu liberdade para os números; a 2ª fase está na seção 7.
Todos os números foram medidos no motor real do jogo, com simuladores que não usam banco.

## 1. Onde ficam os números

`src/asterion/domain/balance.py` concentra os números de combate. Um evento novo pede
`encounter_stats(nível, categoria, players=N)` e recebe HP, ATQ, DEF e AGI prontos.

| Para mudar | Nome no arquivo |
|---|---|
| Força de Comum, Incomum, Elite e Chefe | `CATEGORY`, `ARCHETYPE` |
| Quantos níveis o inimigo pode passar do jogador | `ENEMY_LEVEL_GAP...` |
| Dano de uma criatura | `CREATURE_DAMAGE` |
| Contra-ataque | `CONTRA_ATAQUE_BONUS` |
| Reforço no fim de cada Região | `REGION_END_DAMAGE` |
| PvP por Classe, por Caminho e Cura no PvP | `PVP_CLASS_DAMAGE`, `PVP_PATH_DAMAGE`, `PVP_HEALING_RATE` |
| Grupo e Evento | `GROUP_*`, `EVENT_*` |
| Queda de Poção | `POTION_DROP_CHANCE` |

Bônus de passivas continuam em `domain/class_resources.py`, porque a tela lê os textos de lá.

## 2. O que muda

| Assunto | Antes | Depois |
|---|---|---|
| Nível do inimigo nas Terras do Ocaso | até +2 sempre | Nv.1: igual; Nv.2 a 4: até +1; Nv.5 em diante: até +2 |
| Dano de 12 criaturas | cheio (Roedor 0,88 a 0,90) | reduzido de 2% a 36% (lista em `CREATURE_DAMAGE`) |
| Defender um golpe preparado | só reduzia o dano | também abre **Contra-ataque**: próximo golpe +60% |
| Retaliação (Sentinela) | sem bônus próprio | +30% de potência ao ser gasta |
| Mira (Vigia) | nada sem Caminho | +2% de potência por Mira (no Atirador segue PER e Crítico) |
| Presságio (Oráculo) | 2 turnos (sumia antes da 2ª Arte) | 3 turnos (4 com Sinal Persistente) |
| Brecha do Sabotador | 6% | 10% |
| Cura no PvP | 90% | 75% |
| Dano no PvP por Classe | igual | um fator por Classe e por nível (seção 7) |
| ATQ do Chefe por jogador extra (Masmorras e Juramentos) | +7% | +40% |
| Queda de Poção de Cura (Caçada e Desbravar) | aprovada, mas não existia | Comum 5%, Incomum 8%, Elite 25% (Escala §2.10) |

## 3. Medição da 1ª fase: % de derrota no solo

"Só ataca" nunca usa Arte nem Poção. "Usa recursos" usa a Arte de dano e bebe Poção com pouca vida.
"Joga bem" escolhe a melhor ação do turno. Poções: 1 contra Comum e Incomum, 3 contra Elite.

| Nível | Só ataca | Usa recursos | Joga bem |
|---|---|---|---|
| 1 | 71 → 40 | 60 → 18 | 53 → 12 |
| 2 | 48 → 36 | 33 → 14 | 23 → 7 |
| 3 | 60 → 52 | 44 → 23 | 39 → 23 |
| 5 | 58 → 48 | 36 → 24 | 15 → 8 |
| 13 | 43 → 46 | 18 → 13 | 6 → 9 |
| 23 | 31 → 33 | 12 → 9 | 4 → 2 |
| 33 | 43 → 41 | 13 → 7 | 6 → 5 |
| 43 | 41 → 35 | 11 → 4 | 1 → 1 |
| 53 | 42 → 44 | 17 → 10 | 6 → 9 |
| 60 | 22 → 18 | 12 → 6 | 5 → 1 |

Meta aprovada: só ataca 24 a 44%; usa recursos 15 a 35%. Os valores finais estão na seção 7.

Casca Errante e Casco Invertido estavam quebrados: quem usa recursos perdia de 83% a 100% das lutas.

## 4. Medição: Chefe de Masmorra (Galerias, Fosso, Bastilha; dificuldade Estável)

| Jogadores | Derrota com +7% | Derrota com +40% | Mortos com +40% |
|---|---|---|---|
| 1 | 75 a 100% | igual | igual |
| 2 a 4 | 0% | 0 a 8% | 0 a 42% |

A medição começa com vida cheia. Na Masmorra real o Grupo chega gasto das salas anteriores.
Com +55% algumas Masmorras já passavam de 90% de derrota.

## 5. Medição: PvP

Vitória de cada Classe ou Caminho contra todos os outros (50% é o ideal).

| Medição | Antes | Depois |
|---|---|---|
| Classes, sem Caminho nem Talento | 10 a 82% | 38 a 57% em todos os níveis medidos |
| 12 Caminhos, Nv.30 (24 lutas por par) | não medido | 42 a 59% |
| 12 Caminhos, Nv.60 (24 lutas por par) | 11 a 95% | 47 a 58% |
| 12 Caminhos, Nv.10, 15, 20 e 45 (10 a 12 lutas por par) | 5 a 100% | 41 a 60% |

Os fatores valem nos níveis de `PVP_LEVELS` e `PVP_PATH_LEVELS` e variam aos poucos entre eles. Níveis
fora dessas listas não foram medidos um a um. Só equilibram a média: um Caminho ainda pode ser forte
contra outro específico, como em qualquer jogo de classes.

## 6. O que não mudou

- XP, Coroas, custos, Mercado, contratos: a auditoria no papel não achou renda infinita.
- Chance de encontro, de raridade e de drop: 70% de combate, Elite de 1% a 12%; coerentes.
- Flagelos, medidos de novo: 21,5 a 24 min com 10 jogadores e 10 a 11 min com 20 (dentro da meta); mortes por
  jogador 1,6 a 2,0 e 0,2 a 0,75. Só a Vaelith com 20 jogadores fica abaixo da meta de 0,3.
- Véu, medido de novo: golpe comum máximo 42,8% do HP (meta até 45%); golpe preparado 54% sem Defender e 30% com
  Defender (na meta). Com 10 jogadores divididos, alguns Núcleos caem em 13,5 a 17,5 min, abaixo dos 18 da meta.

## 7. Segunda fase: o que mudou depois das respostas

| Assunto | Antes | Depois |
|---|---|---|
| Dano dos inimigos dentro da Região | sempre igual | cresce até +40% no último nível da Região e volta ao normal na seguinte; só em Caçada e Desbravar, sem Chefes |
| Aprimoramento | +1 a +10 iguais até o Nv.10 | cada grau soma pelo menos 0,1; só o total do personagem arredonda |
| Runas e Encantamentos de Crítico e Perfuração | 1x | 2x, aplicado na leitura: nada muda no banco |
| Armadura Média e Pesada, por peça | Bloqueio 0,50 e 1,00 | Bloqueio 1,50 e 3,00 (Leve: Bloqueio 0,75) |
| 34 Talentos fixos | ATQ 1%, HP 1%, AGI 3%, DEF 2%, Crítico e Perfuração 2, Esquiva 1 | ATQ 3%, HP 4%, AGI 5%, DEF 5%, Crítico e Perfuração 4, Esquiva 2 |
| Preparado de Proteção | Barreira de 12% do HP | 20% (dividia a recarga com a Poção de 22% e nunca compensava) |
| Provação de Classe | vitória de 8 a 96% usando recursos | 78 a 100% com equipamento Nv.10; 75 a 100% com Nv.6 |
| Chefe de Evento (HP, ATQ) | 3,00 e 1,10 | 2,50 e 1,25 |
| Chefe de Juramento (HP, ATQ) | 3,00 e 1,10 | 2,73 e 1,30 |

Chefe de Evento e de Juramento: o 1º golpe saía com ATQ 1,50 e os outros com 1,10. Era um erro; agora todos usam o mesmo.

Quem tinha uma etapa da Provação salva com os números antigos recebe os novos na próxima tentativa.

### Solo, valores finais (% de derrota, 360 lutas por nível e estilo)

| Nível | Só ataca | Usa recursos | Joga bem |
|---|---|---|---|
| 1 | 39 | 18 | 11 |
| 3 | 51 | 24 | 18 |
| 5 | 51 | 30 | 11 |
| 8 | 26 | 13 | 3 |
| 10 | 12 | 7 | 3 |
| 13 | 44 | 12 | 6 |
| 20 | 25 | 13 | 2 |
| 23 | 33 | 10 | 3 |
| 30 | 20 | 14 | 2 |
| 33 | 44 | 12 | 8 |
| 40 | 19 | 10 | 4 |
| 43 | 43 | 5 | 2 |
| 50 | 27 | 10 | 2 |
| 53 | 43 | 9 | 7 |
| 57 | 49 | 9 | 6 |
| 60 | 35 | 21 | 6 |

Usando recursos, a maioria dos níveis altos ainda fica um pouco abaixo de 15%. Subir mais faria quem só ataca
perder mais da metade das lutas, porque o mesmo golpe pesa nos dois.

### Fica para outra conversa

Drops novos no Desbravar (decisão do autor).

## 8. Como medir de novo

```
python scripts/sim_desbravar.py 60 --niveis 1,2,R3
python scripts/calibrar_criaturas.py 16
python scripts/sim_pvp.py 20 --niveis 1,10,30,60
python scripts/sim_grupo.py 12
python scripts/sim_caminhos.py 24 --nivel 30 --pvp
python scripts/sim_provacao.py 40
```
