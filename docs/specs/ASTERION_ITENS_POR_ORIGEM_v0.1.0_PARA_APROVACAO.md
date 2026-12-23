# Itens por origem v0.1.0 (PARA APROVAÇÃO)

- **Data:** 2026-12-22. **Base lida:** `origin/main` em `0b8dc144` e o ramo `feat/balanceamento-geral`.
- **Pedido do autor:** cada região com os seus itens, itens especiais por conteúdo, e o jogador entender de onde cada item vem.
- **Status:** proposta. Nenhum código foi alterado. Nenhum número novo: onde falta número, está escrito "balanceamento".

## 1. Regra central

**Todo item tem uma origem, e a origem aparece na tela do item.** São três camadas:

| Camada | Papel | De onde vem |
|---|---|---|
| Regional | O conjunto padrão de cada região | Caçada, Desbravar, masmorra, Ofício; loja (só Comum) |
| De conteúdo | A recompensa de uma atividade | Flagelo, Véu, Arena, Guilda, missão principal |
| Especial | Peça única com efeito próprio | Masmorra (Lendário) |

## 2. O que existe hoje

Contado rodando os catálogos do código.

| Item | Ocaso | Vales | Nareth | Várzeas | Altos | Confins |
|---|---|---|---|---|---|---|
| Equipamento regional (cai como drop) | 42 | 42 | 42 | 42 | 42 | 42 |
| Desses, quantos têm receita | 6 | 6 | 2 | 6 | 0 | 0 |
| Materiais básicos | 4 | 4 | 4 | 4 | 4 | 4 |
| Receitas de Runa | 16 | 16 | 16 | 16 | 0 | 0 |
| Receitas de Encantamento | 17 | 17 | 17 | 17 | 1 | 1 |
| Consumíveis | 4 | 5 | 6 | 7 | 1 | 1 |
| Equipamentos do Flagelo (com receita) | 9 | 9 | 9 | 9 | 9 | 9 |
| Receita especial de masmorra | 2 | 2 | 2 | 2 | 2 | 2 |

Há ainda 2 consumíveis antigos sem região: `consumable.dispeller.iii` e `consumable.warding.iv`.

### 2.1 Problemas encontrados

| # | Problema | Onde |
|---|---|---|
| P1 | Só 20 dos 252 equipamentos regionais têm receita. As 756 receitas estão aprovadas desde 2026-11-25 e não foram feitas. No lugar há nomes genéricos ("Arma do Caminhante"). | `domain/professions.py` |
| P2 | A Caçada só dá Runa das Terras do Ocaso, Grau 1, em qualquer região. A masmorra acerta o Grau, mas usa as famílias do Ocaso. | `application/road.py`, `_materialize_optional_loot`; `application/dungeons.py`, `_roll_rune` |
| P3 | Runas, Encantamentos e 12 consumíveis de Altos e Confins têm nome, efeito e material na fonte, e faltam no código. | Altos v1.0.1 §18 e §19; Confins v1.0.0 §20 e §21 |
| P4 | Os 6 Núcleos de Chefe da missão principal têm receita que os usa, mas não encontrei código que os entregue. As receitas deles também não. | `application/` |
| P5 | Os 12 equipamentos exclusivos da missão principal de Altos e Confins não são entregues. Oito deles caem como drop comum, e a fonte proíbe isso. | Altos §17; Confins §19.1; `domain/regional_equipment.py` |
| P6 | A Ruptura do Véu não tem item próprio e paga material das Terras do Ocaso. | `application/world_event_veu.py`, `grant_bundle` sem região |
| P7 | O Equipamento Especial se chama "Especial provisório", e não encontrei no código nada que aplique o efeito. | `domain/equipment_special.py` |
| P8 | O drop de Chefe (70%, com 10% de Especial) nunca é usado: a Caçada só aceita Comum, Incomum e Elite. | `application/road.py`, `_settle_hunt` |
| P9 | Desbravar não dá equipamento nem Runa. | Auditoria de economia, B2 |
| P10 | Nomes repetidos para itens diferentes (§6). | catálogos |
| P11 | Nenhuma tela de item diz onde consegui-lo. | `bot/` |

Falta conferir P4 e P5 também nas fontes de Ocaso, Vales, Nareth e Várzeas antes de programar.

## 3. Camada regional

Cada região tem o conjunto completo: 20 armas (com escudo), 16 armaduras (Veste, Leve, Média e Pesada), 3 Selos e 3 Relicários. Os 42 nomes atuais ficam.

| Região | Nome do conjunto (proposta) | Materiais (já existem) |
|---|---|---|
| Terras do Ocaso | Conjunto do Último Posto | Ferro de Fuligem, Couro Escoriado, Erva Cinzenta, Resíduo do Ocaso |
| Vales dos Enforcados | Conjunto dos Laços | Ferro Enredado, Couro Musgoso, Erva de Turfa, Resina Enredada |
| Planícies de Nareth | Conjunto do Meridiano | Bronze de Marco, Couro de Horizonte, Erva de Vento, Pó de Eixo |
| Várzeas Carmesins | Conjunto do Dique | Ferro de Salmoura, Couro de Várzea, Junco Ferruginoso, Soro Antigo |
| Altos Cinéreos | Conjunto da Pedreira | Ferro de Contrapeso, Couro de Escarpa, Líquen de Pedreira, Cinza de Basalto |
| Confins do Véu | Conjunto da Baliza | Ferro de Baliza, Couro de Marcha, Musgo de Limiar, Pó de Referência |

"Conjunto" é só o nome da coleção. Não há bônus por usar tudo junto: a fonte proíbe (Altos §17, "nenhuma família possui set bonus").

Para completar as 6 regiões:

- **Receitas:** as 756 aprovadas (Comum, Raro e Épico de cada peça).
- **Runas:** 8 por região. Faltam as receitas de Altos e Confins.
- **Encantamentos de Altos:** Impacto da Pedreira, Peso Distribuído, Passo de Escarpa, Leitura de Ordem, Tensão Precisa, Sustentação Antiga, Vento Lateral, Guarda de Contraforte.
- **Encantamentos de Confins:** Fio Presente, Pedra Lida, Trilha Segura, Ordem Conferida, Duas Sombras, Abrigo Último, Passo sem Eco, Âncora Válida.
- **Consumíveis de Altos:** Purificação do Contraforte, Antídoto da Pedreira, Vigor do Abrigo, Proteção da Ponte, Dissipador de Carga, Resguardo da Bastilha.
- **Consumíveis de Confins:** Referência Limpa, Antídoto do Limiar, Vigor do Refúgio, Proteção da Baliza, Dissipador de Ordem, Resguardo do Véu.

As taxas em Coroas dessas fontes são da escala antiga. Usar a Escala v1.0.0 §2.9.

## 4. Camada de conteúdo

### 4.1 Flagelos (já existe)

54 peças, 54 receitas e 6 materiais próprios. O drop já funciona. Só mudam dois nomes (§6).

### 4.2 A Ruptura do Véu: Conjunto da Ruptura (novo)

Mesmo modelo do Flagelo: material próprio, receita que cai no evento e peça que pode cair pronta.

- **Material:** Estilhaço do Véu.
- **Peças:** Lâmina da Margem Rasgada (Principal), Guarda do Limiar Aberto (Secundária), Cajado da Fenda Viva (duas mãos), Elmo do Olhar Dividido, Couraça da Travessia Partida, Luvas do Toque Ausente, Botas do Passo sem Chão, Selo da Fenda Aberta, Relicário do Outro Lado.

### 4.3 Arena: Conjunto da Vigília (novo, depende da decisão 1)

Sem sorteio: a partida ranqueada dá a **Marca da Vigília**, trocada pelas peças.

- **Peças:** Lâmina do Primeiro Desafio, Guarda do Duelo Aceito, Espada de Guerra do Último de Pé, Elmo da Vigília Acesa, Couraça do Círculo de Areia, Manoplas do Desafiante, Grevas do Terreno Firme, Selo do Renome, Relicário das Vitórias Contadas.

### 4.4 Batalha de Guilda: Conjunto do Estandarte (novo, depende da decisão 1)

Também sem sorteio: a batalha dá a **Insígnia do Estandarte**. Quem perde também recebe, em menor quantidade (balanceamento).

- **Peças:** Lâmina da Linha de Frente, Guarda da Muralha Viva, Alabarda do Porta-Estandarte, Elmo do Comando, Couraça do Juramento Comum, Manoplas da Frente Firme, Grevas da Marcha Unida, Selo do Brasão, Relicário da Guilda Lembrada.

### 4.5 Missões, contratos e Crônica

| Fonte | O que dá |
|---|---|
| Missão principal | Núcleo do Chefe, a receita dele e 1 peça exclusiva à escolha, como a fonte manda |
| Missão secundária | Consumíveis e materiais da região (quantidade: balanceamento) |
| Contrato | XP e Coroas como hoje, mais material da região (quantidade: balanceamento) |
| Crônica | Materiais, Coroas e cosméticos, como hoje. Sem equipamento: ela tem trilha premium, e vender poder prejudica o jogo |

## 5. Camada especial: um Lendário por masmorra

| Masmorra | Nome proposto | Slot |
|---|---|---|
| Cripta do Ocaso | Sudário do Último Nome | Torso |
| Galerias do Vigia | Lanterna que Não Dorme | Artefato |
| Fosso das Raízes | Garra da Raiz Funda | Principal |
| Santuário do Nó Antigo | Anel do Primeiro Nó | Acessório |
| Galerias do Meridiano | Passos da Volta Eterna | Pés |
| Observatório Afundado | Olho Submerso | Cabeça |
| Enfermaria Afundada | Mãos da Cura Tardia | Mãos |
| Cisterna de Transferência | Coração de Salmoura | Artefato |
| Pedreira do Contrapeso | Queda da Montanha | Duas mãos |
| Bastilha Profunda | Portão Sem Chave | Secundária |
| Arquivo do Retorno | Página que Lembra | Acessório |
| Câmara das Contradições | Lâmina das Duas Verdades | Principal |

O efeito de cada um será proposto depois que os nomes forem aprovados. O valor fica para o balanceamento.

## 6. Nomes repetidos

| Hoje | Conflito | Proposta |
|---|---|---|
| Selo da Carga Compartilhada | missão de Altos e Flagelo Korvann | Flagelo vira **Selo do Lastro Rompido** |
| Relicário do Peso Suspenso | masmorra de Altos e Flagelo Korvann | Flagelo vira **Relicário do Peso Fraturado** |
| Lança do Meridiano | arma e Runa de Nareth | Runa vira **Ponta do Meridiano** |

Só o nome na tela muda. O código interno do item continua o mesmo.

## 7. Tabela final de drops

| Conteúdo | Equipamento | Runa | Material | Receita | Consumível |
|---|---|---|---|---|---|
| Caçada | Regional | Da região | Da região | não | Poção de Cura |
| Desbravar (decisão 3) | Regional | Da região | Da região | não | Poção de Cura |
| Masmorra | 1 regional garantido; Lendário vira Especial | Da região | Da região + Núcleo | Especial da masmorra | não |
| Flagelo | Conjunto do Flagelo | não | Material do Flagelo | Conjunto do Flagelo | não |
| Ruptura do Véu | Conjunto da Ruptura | não | Estilhaço do Véu | Conjunto da Ruptura | não |
| Arena | Troca por Marca | não | não | não | não |
| Batalha de Guilda | Troca por Insígnia | não | não | não | não |
| Missão principal | Exclusivo à escolha | não | Núcleo do Chefe | Receita do Chefe | não |

A queda de Poção depende do ramo `feat/balanceamento-geral`.

## 8. "De onde vem" na tela

Todo item ganha uma linha de origem. Exemplos:

- `Espada da Fuligem`: "Origem: Terras do Ocaso. Caçada, masmorra, Ferreiro e loja da Sila (Comum)."
- `Olho Partido`: "Origem: missão principal das Terras do Ocaso."

O texto sai de uma tabela única de origens. Um teste automático falha se algum item não tiver origem, ou se tiver uma origem que não o entrega.

## 9. Aprimoramento

- O problema do +1 valer quase o mesmo que o +10 está na conversa do balanceamento (pergunta 2 de lá). Não mexer aqui.
- Conjuntos de conteúdo usam o Pó de Têmpera do Grau da peça, como os regionais.

## 10. Ordem de implementação

| Etapa | Conteúdo | Depende de |
|---|---|---|
| 1 | Receitas das 6 regiões; Runas, Encantamentos e consumíveis de Altos e Confins; Runa certa em cada região | nada: já aprovado na fonte |
| 2 | Núcleos, receitas e peças exclusivas da missão principal | decisão 2 |
| 3 | Linha de origem na tela e teste automático; nomes repetidos | decisão 4 |
| 4 | Drop no Desbravar | decisão 3 e balanceamento |
| 5 | Conjuntos do Véu, da Arena e da Guilda | decisão 1 e balanceamento |
| 6 | Os 12 Especiais com efeito | decisão 4 e balanceamento |

## 11. Decisões do autor

1. **Arena e Guilda dão equipamento?** Hoje a Batalha de Guilda só dá cosmético, por regra ("sem bola de neve de poder"). Recomendação: sim, com a mesma força do Épico regional. É outro caminho, não um item mais forte.
2. **Peças da missão principal saem do drop comum?** Recomendação: sim, como manda a fonte. Os 8 lugares vagos recebem nomes novos.
3. **Desbravar dá equipamento e Runa?** Recomendação: sim, com a mesma tabela da Caçada.
4. **Nomes aprovados?** Conjuntos (§3 e §4), Especiais (§5) e trocas (§6).
