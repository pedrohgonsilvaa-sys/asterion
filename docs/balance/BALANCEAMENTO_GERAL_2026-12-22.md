# Balanceamento geral: proposta para aprovação (2026-12-22)

**Situação:** implementado no ramo `feat/balanceamento-geral`. **Ainda não aprovado pelo autor** e não publicado.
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
| PvP por Classe e Cura no PvP | `PVP_CLASS_DAMAGE`, `PVP_HEALING_RATE` |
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
| Dano no PvP por Classe | igual | Sentinela 1,13; Errante 0,97; Vigia 0,99; Tecelão 0,88; Oráculo 1,10; Luminar 0,96 |
| ATQ do Chefe por jogador extra (Masmorras e Juramentos) | +7% | +40% |
| Queda de Poção de Cura (Caçada e Desbravar) | aprovada, mas não existia | Comum 5%, Incomum 8%, Elite 25% (Escala §2.10) |

## 3. Medição: % de derrota no solo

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

Meta aprovada: só ataca 24 a 44%; usa recursos 15 a 35%. **Do Nv.13 em diante, quem usa recursos perde
menos que a meta**, e já era assim em parte antes. Não endureci essas regiões sem perguntar.

Casca Errante e Casco Invertido estavam quebrados: quem usa recursos perdia de 83% a 100% das lutas.

## 4. Medição: Chefe de Masmorra (Galerias, Fosso, Bastilha; dificuldade Estável)

| Jogadores | Derrota com +7% | Derrota com +40% | Mortos com +40% |
|---|---|---|---|
| 1 | 75 a 100% | igual | igual |
| 2 a 4 | 0% | 0 a 8% | 0 a 42% |

A medição começa com vida cheia. Na Masmorra real o Grupo chega gasto das salas anteriores.
Com +55% algumas Masmorras já passavam de 90% de derrota.

## 5. Medição: PvP

Vitória média de cada Classe somando os Nv.1, 10, 30 e 60: Sentinela 51, Errante 52, Vigia 46, Tecelão 54,
Oráculo 51, Luminar 48 (antes: 25, 59, 44, 78, 20, 74).

**Ainda não está equilibrado nível a nível.** A pior e a melhor Classe em cada nível:

| Nível | Antes | Depois |
|---|---|---|
| 1 | 31 a 72 | 17 (Errante) a 82 (Vigia) |
| 10 | 0 a 85 | 10 (Oráculo) a 82 (Tecelão) |
| 30 | 2 a 78 | 30 (Sentinela) a 77 (Errante) |
| 60 | 12 a 91 | 15 (Vigia) a 72 (Sentinela) |

No Nv.1 a diferença aumentou. Um fator só por Classe não resolve: o próximo passo seria um fator por faixa
de nível. O simulador usa só Artes gerais, sem Caminho nem Talento, então o Nv.60 real é diferente.

## 6. O que não mudou

- XP, Coroas, custos, Mercado, contratos: a auditoria no papel não achou renda infinita.
- Flagelos e Véu: os testes de balanceamento deles continuam passando.

## 7. Perguntas para o autor

1. **Regiões 2 a 6:** deixar como estão ou endurecer até a meta de 15 a 35%?
2. **Aprimoramento:** até o Nv.10, +1 vale o mesmo que +10 por causa do arredondamento por peça. Arredondar só no total?
3. **Desbravar** não solta equipamento, Runa nem Fragmento. Deve soltar?
4. **Runas de Crítico e Perfuração** são fracas. Dobrar? Exige mudar itens já salvos no banco.
5. **Chefe de Evento:** o código usa ATQ 1,10 e o GDD v1.8.0 diz 1,50. Qual vale?

## 8. Como medir de novo

```
python scripts/sim_desbravar.py 60 --niveis 1,2,R3
python scripts/calibrar_criaturas.py 16
python scripts/sim_pvp.py 20 --niveis 1,10,30,60
python scripts/sim_grupo.py 12
```
