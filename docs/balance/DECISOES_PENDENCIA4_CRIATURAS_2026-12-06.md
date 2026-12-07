# Decisões da Pendência 4 (criaturas) — 2026-12-06

Fonte: `ASTERION_ESCALA_NOVA_v1.0.0_FINAL.md` (seção 2.2) e `ASTERION_ESCALA_PENDENCIAS_APROVACAO_2026-12-05.md` (itens 4 e 30). Decisões do autor.

## Fórmula (sem mudança)

`Criatura(n) = ceil(K(n) × Categoria × Arquétipo × Variante × escalas)`

- Um ceil só, no fim. Escalas de grupo, dificuldade, Masmorra, Juramento, Evento e Crônica entram antes do ceil.
- HP, ATQ, DEF, XP e Coroas das criaturas já saem dessa fórmula. Nenhum número foi alterado.

## Decisões

1. **Taxa de morte por criatura: ADIADA.** Nenhum ajuste por criatura agora. Remedir depois da revisão de Artes (itens 4 e 30 do documento de aprovação de 2026-12-05).
2. **Criaturas acima de 1.000 HP: APROVADAS como estão**, sem mudar arquétipo:
   - `elite.confins.custodio_desfasado`: 1.008 (Nv.59) → 1.056 (Nv.60, teto; só existe a partir do Nv.59)
   - `dungeon_elite.confins.contradicoes.custodio_no_central`: 1.056
   - `boss.cr01.mestre_de_turno`: 1.472 (brute, Nv.60)
3. **Faixa de nível MANTIDA:** `fragmento_guarda` 9–60 e `cr01` 1–60.

## Resultado

Pendência 4 de `docs/PENDENCIAS.md` fechada, sem mudança em `src/`.
