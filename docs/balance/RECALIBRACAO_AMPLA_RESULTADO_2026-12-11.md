# Recalibração ampla dos kits com 1 Poção: resultado (2026-12-11)

Faixas aprovadas: Recursos 15–35% e Básico 24–44%, com 1 Poção, nos níveis de unlock e máximo.

## Método

1. Triagem com o kit atual: 75 Comuns e Incomuns, 60 execuções por Classe. 65 criaturas estavam fora das faixas em pelo menos um nível.
2. Varredura grossa de fator de dano (0,5 a 1,5, passo 0,1), 60 execuções, nas 65 criaturas: 21 níveis tiveram algum fator dentro das faixas; 106 níveis não tiveram nenhum fator.
3. Confirmação dos 21 níveis com 200 execuções: 19 níveis dentro das faixas e 23 fora delas (somando os níveis que a grade não cobria, nenhum fator foi testado).

## Decisão

- **Nenhum kit foi alterado** em src/asterion/domain/road.py. A regra aprovada exige que o fator caiba nos dois níveis de cada criatura, e nenhuma das 65 teve os dois níveis cobertos.
- As 65 criaturas ficam como **exceção** (fora da faixa de Recursos ou de Básico em pelo menos um nível). A lista completa está abaixo.
- Mudança de alavanca (recarga, Defender, Poção, barreira ou coeficiente de outra ação) é decisão de design. Fica pendente para game-director e systems-designer.

## Resultado por nível (200 execuções)

| Criatura | Nível | Fator | Básico | Recursos | Situação |
|---|---|---|---|---|---|
| aranha_junco Nv33 fator 1.00 b 29.1 r 20.9 | OK |
| aranha_junco Nv36 fator 1.00 b 42.6 r 36.4 | FORA |
| caramujo_horto Nv31 fator 1.10 b 40.5 r 22.9 | OK |
| caramujo_horto Nv34 fator 1.10 b 61.0 r 49.1 | FORA |
| cervo_escoriado Nv4 fator 1.10 b 41.5 r 30.2 | OK |
| cervo_escoriado Nv7 fator 1.10 b 72.5 r 71.5 | FORA |
| cervo_no Nv13 fator 1.00 b 32.2 r 12.5 | FORA |
| cervo_no Nv17 fator 1.00 b 44.7 r 30.2 | FORA |
| creature.altos.lobo_escarpa Nv41 fator 1.00 b 37.3 r 15.5 | OK |
| creature.altos.lobo_escarpa Nv44 fator 1.00 b 46.2 r 24.7 | FORA |
| creature.confins.cao_nevoa Nv51 fator 1.00 b 36.2 r 47.2 | FORA |
| creature.confins.cao_nevoa Nv54 fator 1.00 b 35.8 r 27.7 | OK |
| creature.confins.gralha_duas_sombras Nv51 fator 1.00 b 35.0 r 38.0 | FORA |
| creature.confins.gralha_duas_sombras Nv54 fator 1.00 b 26.8 r 22.6 | OK |
| creature.confins.lebre_dobra Nv51 fator 1.00 b 39.2 r 34.8 | OK |
| creature.confins.lebre_dobra Nv54 fator 1.00 b 27.9 r 14.8 | FORA |
| creature.confins.vigia_desfasado Nv58 fator 0.80 b 16.5 r 6.8 | FORA |
| creature.confins.vigia_desfasado Nv60 fator 0.80 b 37.1 r 15.0 | OK |
| creature.cr01.carregador_repetido Nv1 fator 1.20 b 43.7 r 19.9 | OK |
| creature.cr01.carregador_repetido Nv60 fator 1.20 b 88.2 r 65.3 | FORA |
| creature.cr01.marcador Nv1 fator 1.50 b 42.1 r 33.8 | OK |
| creature.cr01.marcador Nv60 fator 1.50 b 89.2 r 89.7 | FORA |
| dungeon_creature.confins.arquivo.eco_sem_origem Nv54 fator 1.10 b 38.5 r 25.2 | OK |
| dungeon_creature.confins.arquivo.eco_sem_origem Nv57 fator 1.10 b 52.3 r 42.9 | FORA |
| enguia_tubo Nv31 fator 1.00 b 14.9 r 1.2 | FORA |
| enguia_tubo Nv35 fator 1.00 b 35.1 r 21.4 | OK |
| enxerto_horto Nv35 fator 0.90 b 40.1 r 16.9 | OK |
| enxerto_horto Nv39 fator 0.90 b 28.3 r 4.8 | FORA |
| galgo_meridiano Nv21 fator 1.10 b 63.1 r 53.2 | FORA |
| galgo_meridiano Nv24 fator 1.10 b 35.8 r 25.5 | OK |
| garca_ferruginosa Nv31 fator 1.00 b 27.8 r 10.1 | FORA |
| garca_ferruginosa Nv34 fator 1.00 b 31.9 r 24.4 | OK |
| gralha_vale Nv11 fator 1.00 b 39.2 r 30.3 | OK |
| gralha_vale Nv14 fator 1.00 b 28.2 r 9.8 | FORA |
| lobo_musgoso Nv11 fator 1.00 b 45.2 r 24.1 | FORA |
| lobo_musgoso Nv14 fator 1.00 b 34.2 r 2.2 | FORA |
| peregrino_calcinado Nv2 fator 0.90 b 0.4 r 0.0 | FORA |
| peregrino_calcinado Nv5 fator 0.90 b 42.8 r 21.2 | OK |
| peregrino_enredado Nv11 fator 1.00 b 37.3 r 25.2 | OK |
| peregrino_enredado Nv15 fator 1.00 b 92.3 r 74.9 | FORA |
| vigia_rachado Nv7 fator 1.00 b 17.2 r 2.4 | FORA |
| vigia_rachado Nv10 fator 1.00 b 36.4 r 19.9 | OK |
