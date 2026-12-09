# Spec: Retaliação na tela Passivas (v0.1.0, PARA APROVAÇÃO)

Status: proposta. Não é fonte vigente. Nenhum número novo foi decidido aqui; o autor aprova.

Problema: na tela "📜 Passivas", o campo Bônus da Retaliação (Sentinela) mostra só "Libera efeitos de Retaliação" (`src/asterion/domain/class_resources.py`, `_RETALIACAO.base_bonus`, e `path_bonus={}` vazio). Os outros recursos mostram número (Trama +10%, Presságio +12%, Brecha +10%, Mira "Até 3 Miras").

Autoridade consultada: `SOURCE_AUTHORITY.md` (Fonte Mestra vigente = GDD Estrutural v1.8.0; a sincronização 2026-12-09 de Recursos de Classe e Passivas usa a spec v0.2.0 de `docs/specs/`).

## (a) O que a fonte já define

Fonte: `ASTERION_GDD_Estrutural_v1.8.0_Fonte_Mestra.md`, §56.1 e §56.2 (linhas ~4568-4584), e spec `docs/specs/ASTERION_SPEC_RECURSOS_DE_CLASSE_E_MENU_PASSIVAS_v0.2.0_PARA_APROVACAO.md` (tabela de resumo).

Natureza e geração:
- Recurso pessoal do Sentinela, máximo 1 carga, não acumula (§56.2).
- Gera quando Defender reduz de fato Dano Direto; ação inimiga multi-hit gera no máximo uma ativação (§56.2).
- Talento Vigília (Nv45): 1 Retaliação na primeira vez com HP <=50% (§56.2; talentos do §49, linha ~3744).

Consumo:
- Primeira ação ofensiva válida: Ataque Básico ou Arte com Dano Direto. Defender, Cura, Barreira, Buff, DoT, reação passiva e dano ambiental não consomem. Consome no commit; erro posterior não devolve. AoE consome uma vez (§56.2, §56.1).

Duração:
- Base 1T; Retaliação Persistente (Nv25) muda para 2T. Nova ativação com recurso ativo mantém 1 carga e renova a duração (§56.2). Código: `RETALIATION_DURATION = 1` em `class_resources.py:34`; `combat.py::_retaliation_duration` soma +1 do talento.
- Não é Buff/Debuff comum; Purificação, Dispel etc. não removem; vale só dentro de um combate (§56.1).

Valor numérico próprio da Retaliação: **nenhum**. Ela é um habilitador (liga/desliga). Os números ficam nas Artes, Talentos e Caminho que reagem a ela (GDD §49, linhas ~3685-3744; espelhados em código):

| Quem reage | Efeito com Retaliação | Onde |
|---|---|---|
| Golpe de Ruptura (Devastador) | 125% vira 150% de potência (código: +20% multiplicativo) | GDD linha 3686; `path_arts.py:157-165` |
| Contra-Golpe (Bastião) | aplica -10% ATQ no alvo por 2T | GDD linha 3685; `path_arts.py:464-470`; `art_texts.py:49-50` |
| Golpe de Rechaço (Nv34, base) | +10 p.p. PER | GDD linha 3727; `art_texts.py:34-35` |
| Ritmo de Guarda (talento Nv5) | +5% AGI até o fim do próximo turno | GDD linha 3744; `combat.py:2610-2617` |
| Ponta Revidada (talento Nv15) | ação com Retaliação: +4 p.p. PER | GDD linha 3744 |
| Contrapeso (talento Nv35) | após Retaliação, +4% DEF por 1T | GDD linha 3744 |
| Retaliação Persistente (talento Nv25) | +1T de duração, sem carga extra | GDD linha 3744 |
| Vigília (talento Nv45) | gera 1 Retaliação na 1a vez com HP <=50% | GDD linha 3744 |

Por Caminho:
- **Bastião** (`paths.py:49`; GDD linha 3685): Defender que reduz Dano Direto e ativa Retaliação concede Barreira de 4% do HP Máximo até o próximo turno, sem auto-stack; Barreiras aplicadas +10%. Em código: `combat.py:2627`, `ceil(HP * 0,04 * 1,10)`, ou seja, a Barreira de Fortaleza também recebe o +10% (efetivo 4,4%). A fonte não diz explicitamente se o +10% se aplica a essa Barreira; é o que o código faz (ver lacuna L5).
- **Devastador**: a passiva (Ímpeto Doloroso, `paths.py:63-64`) não usa Retaliação. Só o Golpe de Ruptura dele usa (linha acima).
- Hoje `path_bonus` da Retaliação é `{}`: a tela não distingue Caminho.

## (b) O que a fonte não define

1. Nenhum bônus numérico base da Retaliação em si (não existe "+X% dano" por carga). O texto "Libera efeitos" é fiel à fonte, mas não dá número ao jogador.
2. Nenhum texto/valor oficial para o campo Bônus da Retaliação na tela Passivas. A spec v0.2.0 só resume geração, consumo e duração ("1T"), sem coluna de bônus para este recurso.
3. Nenhum valor "por Caminho" para a Retaliação. Os Caminhos do Sentinela (Bastião, Devastador) só aparecem como consumidores indiretos (tabela acima).
4. Se a tela deve listar os efeitos das Artes (que mudam por Arte equipada e por nível) ou só os de Caminho/Talento.
5. Se o Bastião 4% já inclui ou não o +10% de Barreiras (código aplica os dois).

## (c) Opções para o autor (sem número final)

### Opção 1: só texto, nenhum número novo (recomendada pelo Game Designer)
O campo Bônus lista, a partir dos dados que já existem, o que a Retaliação libera, com os números já aprovados. Exemplo de formato (rascunho, os números vêm das fontes acima, não são novos):
- Base: "Libera efeitos de Artes e Talentos" mais a lista curta dos 3 mais relevantes por Caminho.
- Bastião: "Defender: Barreira de 4% do HP Máximo; Contra-Golpe: -10% ATQ do alvo".
- Devastador: "Golpe de Ruptura: 125% para 150%".
Impacto: zero mudança de regra e de balanceamento; precisa só de texto/constantes na tela, com os números lidos das constantes do código para a tela nunca divergir (mesmo padrão do módulo `class_resources.py`). Risco baixo; QA testa só texto e coerência com o combate. Custo: campo mais longo; precisa limite de linhas no Telegram. Pendência: decidir L5 (4% ou 4,4%) antes de imprimir o número.

### Opção 2: dar à Retaliação um bônus próprio (regra nova)
Retaliação passa a conceder, ao ser consumida, um bônus direto (ex.: percentual de Dano Final na ação que a consome), igual em espírito a Trama/Presságio/Brecha, que têm bônus próprio. Pode ter valor base e valor por Caminho (como Trama 10%/15%/6%).
Impacto: muda o balanceamento do Sentinela (todo Ataque Básico/Arte pós-Defender fica mais forte; soma-se aos efeitos já existentes), exige reabrir o GDD §56.2 e §49, atualizar o motor `combat.py`, testes e as simulações em `balanceamento/`. O autor teria de definir os números (base e por Caminho), duração/stack (já é 1 carga) e a interação com Golpe de Ruptura e Golpe de Rechaço. Risco médio/alto; só se o autor quiser que Sentinela seja numericamente comparável aos outros recursos.

### Opção intermediária (se quiser)
Opção 1 agora; Opção 2 fica como ideia para rodada de balanceamento. Não bloqueia a tela.

## Lacunas para o autor

- L1: aprovar a Opção 1, a Opção 2 ou a intermediária.
- L2 (se Opção 1): quais efeitos aparecem no campo Bônus (todos da tabela, ou só Caminho + 1 talento)? Sem Caminho escolhido, mostrar a lista base ou "Libera efeitos"?
- L3 (se Opção 2): valor base, valor por Caminho (Bastião/Devastador), em que ação aplica (Ataque Básico, Artes de Dano Direto) e se soma com os efeitos atuais. Todos os números são do autor.
- L4: o Devastador deve ganhar algum efeito próprio de Retaliação (hoje só o Golpe de Ruptura)? Sim/não.
- L5: a Barreira de Fortaleza do Bastião é 4% (GDD) ou 4,4% (código, 4% x 1,10)? Escolher qual a tela mostra; se for 4%, o código precisa de ajuste (tarefa do Engenheiro, não deste documento).

## Critérios de aceite

1. A tela Passivas mostra, para o Sentinela, um Bônus de Retaliação que não seja só "Libera efeitos de Retaliação" (conforme opção aprovada).
2. Todo número exibido vem de constante/valor lido do domínio (mesma fonte do combate); teste confere que tela e motor não divergem (ex.: duração 1T, +1T com Retaliação Persistente).
3. Nenhum número novo de jogo entra sem aprovação registrada em `docs/DECISIONS.md` e sincronização em `SOURCE_AUTHORITY.md`.
4. Geração, consumo e duração exibidos coincidem com GDD §56.2 (Defender que reduz Dano Direto; Ataque Básico/Arte de Dano Direto; 1T).
5. Se a Opção 1 for aprovada: nenhum teste de combate existente muda de resultado.
6. Se a Opção 2 for aprovada: novos testes de combate cobrem consumo no commit, uma carga, renovação, Persistente (+1T) e AoE (consome uma vez); simulação de balanceamento reexecutada.
7. Texto cabe numa mensagem do Telegram e mantém o padrão das outras linhas da tela.
