# ASTERION — Contrato Global de Weapon Metadata

## v1.2.0 FINAL

**Data de consolidação:** 2026-10-17 (v1.0.0) · revisão v1.1.0 de 2026-11-13 · revisão v1.1.1 de 2026-11-13 · revisão v1.1.2 de 2026-12-06 · revisão v1.2.0 de 2026-12-07
**Escopo:** contrato global de Game Design para `weapon_family`, `weapon_form`, `handedness`, slot eligibility e compatibility tags de armas de personagem jogador.
**Autoridade estrutural de base:** `ASTERION_GDD_Estrutural_v1.7.1_Fonte_Mestra.md`.
**Fontes de conteúdo consultadas:** Fontes Regionais FINAL vigentes de Terras do Ocaso, Vales dos Enforcados, Planícies de Nareth, Várzeas Carmesins, Altos Cinéreos e Confins do Véu.
**Fontes visuais consultadas apenas para não-confusão de escopo:** Fonte Mestra Visual v2.6.4 e Catálogo PLAYER_CLASS RC4.1.

> Este documento é Game Design / System Design. Não define schema, tabela, migration, classe, enum de linguagem de programação nem arquitetura de software.

> Este documento NÃO restaura a taxonomia histórica de 14 famílias e NÃO autoriza inferência por nome, Classe, família histórica, aparência, animação, asset visual ou arma mostrada em uma skin.

> Quando este contrato for formalmente registrado no índice autoritativo do Projeto, ele complementa o GDD v1.7.1 especificamente no fechamento de metadata de arma. A semântica preexistente do GDD — requisitos declarados pela Arte, 2H bloqueando Secundária e compatibilidade explícita por item — permanece integralmente preservada.

> **Registro da v1.1.0 (2026-11-13):** Proficiência de equipagem passa a ser um eixo separado, declarado por item e definido no GDD v1.7.1 §24.2; Escudo é equipamento não-arma de Secundária; lista `compatibility_tags` vazia explícita é válida; Confins do Véu entra no mapeamento (§9.7, 27 armas nas Regiões 1–6). A tabela de requisitos das Artes e a semântica das tags não mudam. Os 12 Cajados/Bastões regionais candidatos (lista vazia aprovada) e os IDs candidatos da Fase 2E **não** entram no mapeamento até a conciliação com o snapshot de release.

> **Registro da v1.1.1 (2026-11-13):** sincronização com o GDD v1.7.1 e a Especificação de Proficiências de Armas v1.0.0 (`docs/specs/ASTERION_ESPECIFICACAO_FINAL_PROFICIENCIAS_EQUIPAMENTO_v1_0_0.md`). A Proficiência de equipagem de uma arma vem da sua **identidade concreta de catálogo**, registrada por ID exato (§9.10), e da família dessa identidade; a whitelist concreta da Classe limita a família. Entram sete formas descritivas (`chakram`, `double_blade`, `halberd`, `javelin`, `scepter`, `orb`, `shield`); sai `weapon.form.rod` (Bastão consolidado em Cajado; nenhuma arma publicada a usava). Entra o catálogo-base de 20 templates (§9.9). Focos Arcanos e Escudo usam lista vazia explícita de tags. Registra-se a migração dos três drops legados de Terras do Ocaso (§10.5). `weapon_family` continua fora do modelo de metadata: a família de Proficiência é um registro separado.

> **Registro da v1.1.2 (2026-12-06):** por decisão do autor, só existem duas formas de martelo: Martelo (1 mão) e Martelo de Guerra (2 mãos). `weapon.form.mace` (Maça) sai do vocabulário; as seis armas que a usavam passam a `weapon.form.hammer`, mantendo mãos e slot, e a identidade de Proficiência Maça passa a Martelo (1 mão). Os IDs de template não mudam. Esta versão substitui a v1.1.1.

> **Registro da v1.2.0 (2026-12-07):** por decisão do autor, (1) entram os **3 grupos de arma**: corpo a corpo (`weapon.compat.melee`), à distância (`weapon.compat.ranged`) e mágica (`weapon.compat.magic`), uma tag de grupo por arma (§5); Arco e Besta mantêm `weapon.compat.bow` e `weapon.compat.crossbow` como subtipo, além de `ranged`; (2) Chakram, Adaga de Arremesso e Azagaia passam a **à distância** (saem de `melee`); Cetro, Orbe e Cajado passam a **mágica**; (3) o Escudo fica **fora dos 3 grupos** (lista vazia) e é equipável por quem tem a Proficiência Escudo; (4) a **whitelist concreta por Classe** do GDD v1.7.1 §24.2 / Especificação de Proficiências v1.0.0 **continua valendo** e não é limitada pelos grupos (o grupo é só uma tag de metadata); as 9 famílias de Proficiência seguem para treino e preço; (5) Orbe e Cetro Nv.1 Comum = **ATQ 1**, nenhum outro atributo (§9.11); (6) o ID `weapon.type.base.maca` e os `equipment.<região>.weapon.maca` **são mantidos**; só o nome exibido é Martelo; (7) **restaura as quatro categorias de armadura** Vestes, Leve, Média e Pesada (§16) e remove o texto de revogação da Sincronização de 2026-11-13 neste ponto. Esta versão substitui a v1.1.2.

---

# 0. Resultado executivo

```text
WEAPON_METADATA_MODEL =
  DESCRIPTIVE_FORM
  + EXPLICIT_HANDEDNESS
  + EXPLICIT_SLOT_ELIGIBILITY
  + EXPLICIT_COMPATIBILITY_TAGS

WEAPON_FAMILY_STORED = NO
WEAPON_FAMILY_VALUES = N/A

WEAPON_FORM_STORED = YES
WEAPON_FORM_VALUES =
  weapon.form.sword
  weapon.form.dagger
  weapon.form.axe
  weapon.form.hammer
  weapon.form.spear
  weapon.form.bow
  weapon.form.crossbow
  weapon.form.staff
  weapon.form.chakram
  weapon.form.double_blade
  weapon.form.halberd
  weapon.form.javelin
  weapon.form.scepter
  weapon.form.orb
  weapon.form.shield

HANDEDNESS_VALUES =
  weapon.hands.one
  weapon.hands.two

SLOT_RULES =
  weapon.slot.main_only
  weapon.slot.secondary_only
  weapon.slot.main_two_handed

COMPATIBILITY_TAG_MODEL =
  EXPLICIT_PER_ITEM
  weapon.compat.melee
  weapon.compat.ranged
  weapon.compat.magic
  weapon.compat.bow
  weapon.compat.crossbow

WEAPON_GROUPS =
  EXACTLY_ONE_GROUP_TAG_PER_WEAPON (melee | ranged | magic)
  SHIELD_OUTSIDE_GROUPS
  BOW_CROSSBOW_ARE_RANGED_SUBTYPES

CLASS_WEAPON_RULES =
  CLASS_EQUIPS_ONLY_ITS_MAIN_GROUP_PLUS_SHIELD_WHEN_PROFICIENT (§6)
  EQUIPMENT_PROFICIENCY_IS_SEPARATE_AXIS (GDD v1.7.1 §24.2)
  PROFICIENCY_FROM_EXACT_IDENTITY_REGISTRY (§9.10)
  CLASS_WHITELIST_IS_CONCRETE (GDD v1.7.1 §24.2)
  ART_REQUIREMENTS_ONLY

ART_WEAPON_REQUIREMENT_MODEL =
  NONE
  TAG_ANY_OF(...)

NON_WEAPON_ITEM_POLICY =
  WEAPON_METADATA_NA_BY_DEFAULT

LEGACY_ITEM_POLICY =
  EXACT_CANONICAL_MAPPING_OR_UNMAPPED
  NEVER_INFER_BY_NAME_CLASS_OLD_FAMILY_OR_VISUAL

PLAYER_FACING_FIELDS =
  Nome
  Slot
  Forma
  Mãos
  Compatibilidade de Artes
```

---

# 1. `weapon_family`

## 1.1 Decisão

**WEAPON_FAMILY_STORED = NO**

`weapon_family` não existe como conceito canônico persistível de Game Design no modelo vigente.

A taxonomia histórica de 14 famílias não é restaurada, não é autoridade e não pode ser usada como fonte automática para compatibilidade, mãos, slot, Classe, Arte ou form.

## 1.2 Conceitos que substituem sua função

As responsabilidades são separadas em quatro eixos ortogonais:

1. **`weapon_form`** — descreve a forma física/player-facing.
2. **`handedness`** — declara quantas mãos o item ocupa.
3. **slot eligibility** — declara em qual slot o item pode ser equipado.
4. **compatibility tags** — declaram quais predicados de armamento o item satisfaz para Artes.

A palavra **“família”** usada no Crafting global — Principal, Secundária, 2H, Cabeça, Torso, Mãos, Pés — continua significando agrupamento de Receita/slot/economia. Ela NÃO passa a significar `weapon_family`.

## 1.3 Consequência

Nenhuma regra pode fazer:

```text
family -> form
family -> handedness
family -> slot
family -> compatibility
family -> Class
family -> Art
```

porque `weapon_family` não existe no contrato canônico.

---

# 2. `weapon_form`

## 2.1 Semântica

`weapon_form` é uma **classificação descritiva controlada da forma física da arma**.

É:

- descritiva;
- player-facing;
- útil para nome, lore, UI, pixel art e apresentação;
- metadata estável da definição canônica do item.

Não é:

- proficiência;
- categoria de dano;
- requisito de Classe;
- requisito de Caminho;
- requisito de Arte;
- handedness;
- slot;
- compatibilidade;
- modificador de atributos;
- regra automática de loot ou Crafting.

`weapon_form` permanece classificação física descritiva. A **Proficiência de equipagem** é um requisito separado, declarado pela definição do item quando aplicável. Não existe regra automática forma→Proficiência. A Proficiência apenas permite equipar e não altera atributos, dano, Artes ou compatibility tags.

## 2.2 Uso por sistemas

| Uso | Contrato |
|---|---|
| Mecânica de combate | Não diretamente |
| Artes | Não diretamente |
| UI de equipamento | Sim |
| Visual/pixel art | Sim |
| Lore/nome | Sim |
| Loot | Pode ser exibido/filtrado, mas não altera elegibilidade/potência por si |
| Crafting | Pode ser exibido no resultado, mas não altera Receita/custo por si |
| Classe/Caminho | Nunca inferidos de `weapon_form` |

Se no futuro uma Arte precisar especificamente de uma forma, a Fonte da Arte deverá publicar **compatibility tag explícita** correspondente. A Arte não consulta `weapon_form` como atalho mecânico.

## 2.3 Obrigatoriedade

O GDD v1.6.0 permitia o subtipo/forma como informação descritiva opcional. Este contrato fecha a lacuna de conteúdo:

> **Toda arma player-equippable canônica definida a partir deste contrato deve possuir `weapon_form` não nulo.**

Para itens não-arma, usa-se **N/A**.

## 2.4 Enumeração fechada vigente

| ID | Player-facing | Definição |
|---|---|---|
| `weapon.form.sword` | Espada | lâmina de espada, independentemente de tamanho; não implica mãos nem slot |
| `weapon.form.dagger` | Adaga | lâmina curta de punho; não implica Secundária |
| `weapon.form.axe` | Machado | cabeça cortante montada em cabo; não implica 1H/2H |
| `weapon.form.hammer` | Martelo | cabeça de impacto predominantemente martelo; não implica 2H |
| `weapon.form.spear` | Lança | arma de ponta em haste; não implica 1H/2H |
| `weapon.form.bow` | Arco | plataforma física de arco; não implica compatibilidade sem tag explícita |
| `weapon.form.crossbow` | Besta | plataforma física de besta; não implica compatibilidade sem tag explícita |
| `weapon.form.staff` | Cajado | haste longa usada como arma/objeto físico; não implica magia |
| `weapon.form.chakram` | Chakram | aro cortante; não implica arremesso, alcance nem projétil |
| `weapon.form.double_blade` | Lâmina Dupla | haste com lâmina nas duas pontas; não implica 2H nem ataque extra |
| `weapon.form.halberd` | Alabarda | haste com lâmina de machado e ponta; não implica 2H |
| `weapon.form.javelin` | Azagaia | haste leve de ponta; não implica arremesso nem alcance |
| `weapon.form.scepter` | Cetro | haste curta de foco; não implica magia nem requisito de Arte |
| `weapon.form.orb` | Orbe | foco esférico portado na mão; não implica magia nem requisito de Arte |
| `weapon.form.shield` | Escudo | proteção portada na Secundária; não implica bloqueio inerente |

`weapon.form.rod` (Bastão) foi removida na v1.1.1: o Bastão foi consolidado em Cajado e nenhuma arma publicada usava essa forma.

A lista é fechada para esta versão. Nova forma exige revisão versionada deste contrato ou de autoridade que explicitamente o substitua.

**Foco visual/mágico não é automaticamente `weapon_form`.** Os Focos Arcanos equipáveis (Cetro, Orbe, Cajado) existem pelo catálogo-base v1.1.1 (§9.9), com forma, mãos e slot explícitos e lista vazia de compatibility tags; um asset visual de foco não cria item.

---

# 3. `handedness`

## 3.1 Valores oficiais

| ID | Player-facing | Semântica |
|---|---|---|
| `weapon.hands.one` | 1 mão | ocupa uma mão lógica; slot exato continua sendo declarado separadamente |
| `weapon.hands.two` | 2 mãos | equipado na Arma Principal e bloqueia Arma Secundária |

Não existem, nesta versão, valores canônicos de handedness chamados:

- `off-hand`;
- `dual-compatible`;
- `versatile`;
- `free-hand`.

Esses conceitos não são “mãos”; quando necessários, pertencem ao contrato de slot/eligibilidade.

## 3.2 Regra de declaração

**Handedness é explícito por item.**

Não pode ser derivado de:

- nome;
- `weapon_form`;
- `weapon_family`;
- Classe;
- aparência;
- tamanho da arte;
- palavra “Pesada”;
- arma mostrada em asset visual.

Uma Espada pode ser 1H ou 2H em conteúdo futuro se a Fonte declarar.
Uma Lança pode ser 1H ou 2H se a Fonte declarar.
Uma Besta pode ser 1H ou 2H se a Fonte declarar.

A lista vigente abaixo resolve cada arma atual sem inferência.

---

# 4. Slots

## 4.1 Slots globais preservados

O contrato não cria novo slot. Os slots de arma continuam:

- **Arma Principal**;
- **Arma Secundária**.

A regra especial de **Arma 2H** permanece: ocupa Principal e bloqueia Secundária.

## 4.2 Slot eligibility de arma

| ID conceitual | Semântica |
|---|---|
| `weapon.slot.main_only` | só pode ser equipada em Arma Principal |
| `weapon.slot.secondary_only` | só pode ser equipada em Arma Secundária |
| `weapon.slot.main_two_handed` | equipa em Principal, ocupa 2H e bloqueia Secundária |

Esses IDs são contrato de conteúdo, não prescrição de schema.

## 4.3 Regras fechadas

- Slot é independente de `weapon_form`.
- Slot é independente de compatibility tag.
- **1H NÃO significa “pode ir em qualquer mão”.**
- Uma arma 1H Principal não pode ser colocada em Secundária só por ser 1H.
- Uma arma 1H Secundária não pode ser colocada em Principal só por ser 1H.
- Não existe, nesta versão, elegibilidade genérica `main_or_secondary`.
- Não existe regra global de dual wield.
- Arma 2H continua declarada em Principal, usa `weapon.hands.two` e bloqueia Secundária; Secundária deve ficar vazia com Principal 2H.
- **Escudo** é equipamento não-arma de Secundária e exige a Proficiência Escudo. Não recebe `weapon_form`, `handedness` nem compatibility tags, é incompatível com Principal 2H e não concede Bloqueio inerente nem satisfaz requisito de Arte pela própria existência.
- Estas regras não alteram a elegibilidade cruzada explícita das armas de uma mão nem criam dual wield.
- 2H sempre usa `weapon.hands.two + weapon.slot.main_two_handed`.
- Ao equipar 2H, Secundária deve ficar vazia pelas regras globais; o item antes equipado em Secundária não fica “oculto”.

---

# 5. Compatibility tags

## 5.1 Modelo

Compatibility tags são **capacidades mecânicas explícitas do item para satisfazer `weapon_requirement` de uma Arte**.

São independentes de:

- form;
- handedness;
- slot;
- nome;
- Classe;
- Caminho;
- aparência;
- animação.

## 5.2 Tags vigentes

| ID | Semântica |
|---|---|
| `weapon.compat.melee` | satisfaz requisito “Arma corpo a corpo compatível” |
| `weapon.compat.bow` | satisfaz ramo Arco do requisito “Arco, Besta ou arma à distância compatível” |
| `weapon.compat.crossbow` | satisfaz ramo Besta do requisito “Arco, Besta ou arma à distância compatível” |
| `weapon.compat.ranged` | grupo **à distância** (v1.2.0): Arco, Besta de Mão, Besta Pesada, Chakram, Adaga de Arremesso, Azagaia e os arcos/bestas regionais |
| `weapon.compat.magic` | grupo **mágica** (v1.2.0): Cetro, Orbe e Cajado |

`weapon.compat.melee` é, ao mesmo tempo, a tag do grupo **corpo a corpo**. Toda arma carrega **exatamente uma** tag de grupo (`melee`, `ranged` ou `magic`); `bow` e `crossbow` são subtipos de `ranged` e nunca aparecem sem ela. O **Escudo** fica fora dos 3 grupos (lista vazia). A tag `ranged` é aceita pelas Artes de disparo (ver §6 e §7.2); o requisito aparece ao jogador como “Arco, Besta ou arma à distância compatível”; `magic` ainda não é exigida por nenhuma Arte publicada.

Não há tag de Classe.

Não há tag de “Sentinela”, “Errante”, “Vigia”, “Tecelão”, “Oráculo” ou “Luminar”.

Não há tag derivada automaticamente do `weapon_form`.

## 5.3 Avaliação

A exigência de uma Arte é satisfeita quando **ao menos uma arma atualmente equipada em slot legal** possui uma tag aceita pela regra da Arte.

Exemplos:

```text
Arma corpo a corpo compatível
= TAG_ANY_OF{weapon.compat.melee}

Arco, Besta ou arma à distância compatível
= TAG_ANY_OF{weapon.compat.bow, weapon.compat.crossbow, weapon.compat.ranged}

Nenhum
= NONE
```

Se Principal e Secundária estiverem ambas equipadas, uma tag válida em qualquer uma das armas pode satisfazer o requisito.

Arma desconhecida ou sem tag explícita **não satisfaz** requisito específico.

## 5.4 Proibição de inferência

É inválido fazer:

```text
if form == bow -> add weapon.compat.bow
if form == dagger -> add weapon.compat.melee
if Class == Vigia -> weapon is compatible
if name contains "Arco" -> add tag
if old_family == X -> add tags
```

Mesmo quando a tabela canônica atual possua combinações intuitivas, a compatibilidade é verdadeira porque **esta Fonte a declarou**, não porque foi deduzida.

## 5.5 Lista vazia, campo ausente e null

Quando a definição de uma arma exigir declaração explícita de `compatibility_tags`, a lista vazia `[]` é uma declaração válida de conjunto sem tags. Ela significa que o item não satisfaz requisito de Arte baseado em tag e não funciona como curinga.

Campo ausente e valor `null` são metadata incompleta e não equivalem à lista vazia. São inválidos quando a declaração explícita for exigida pelo contrato. A política de item legado sem correspondência exata permanece a §10; não se converte metadata ausente em declaração vazia.

---

# 6. Relação com Classes

Não existe Proficiência de arma inferida pela forma ou pela Arte. A Proficiência de equipagem vem da identidade concreta do item (§9.10) e da família dessa identidade; o personagem precisa possuir a família e a Classe precisa permitir a identidade concreta (GDD v1.7.1 §24.2). Raça e Caminho não concedem Proficiências. As regras de tags de Artes abaixo permanecem inalteradas.

| Classe | Proficiência de equipagem | Regra funcional vigente |
|---|---|---|
| Sentinela | Proficiência inicial + Treinador de Armas, limitados pela whitelist concreta (GDD v1.7.1 §24.2) | Artes físicas publicadas que exigem arma usam `weapon.compat.melee`; Artes defensivas sem requisito continuam `NONE` |
| Errante | Proficiência inicial + Treinador de Armas, limitados pela whitelist concreta (GDD v1.7.1 §24.2) | Artes físicas publicadas que exigem arma usam `weapon.compat.melee`; Artes sem golpe de arma continuam `NONE` |
| Vigia | Proficiência inicial + Treinador de Armas, limitados pela whitelist concreta (GDD v1.7.1 §24.2) | Artes de disparo publicadas exigem `weapon.compat.bow`, `weapon.compat.crossbow` ou `weapon.compat.ranged`; Artes sem disparo podem ser `NONE` |
| Tecelão | Proficiência inicial + Treinador de Armas, limitados pela whitelist concreta (GDD v1.7.1 §24.2) | Todas as Artes vigentes publicadas têm `weapon_requirement = NONE` |
| Oráculo | Proficiência inicial + Treinador de Armas, limitados pela whitelist concreta (GDD v1.7.1 §24.2) | Todas as Artes vigentes publicadas têm `weapon_requirement = NONE` |
| Luminar | Proficiência inicial + Treinador de Armas, limitados pela whitelist concreta (GDD v1.7.1 §24.2) | Todas as Artes vigentes publicadas têm `weapon_requirement = NONE` |

Consequências deliberadas:

- **Whitelist da Classe (inalterada na v1.2.0).** A Classe equipa apenas as identidades da sua whitelist concreta (Especificação de Proficiências v1.0.0, matriz por Classe; Maça = Martelo): Sentinela: Espada, Espada de Guerra, Adaga, Adaga de Arremesso, Chakram, Lâmina Dupla, Martelo, Martelo de Guerra, Machado, Machado de Guerra, Lança, Alabarda, Azagaia, Escudo; Errante: Espada, Adaga, Adaga de Arremesso, Chakram, Lâmina Dupla, Besta de Mão, Machado; Vigia: Espada, Adaga, Adaga de Arremesso, Chakram, Arco, Besta de Mão, Besta Pesada; Tecelão: Cajado, Orbe, Cetro, Espada, Adaga; Oráculo: Cajado, Orbe, Cetro, Martelo, Adaga, Escudo; Luminar: Cajado, Orbe, Cetro, Espada, Martelo, Machado, Escudo. Os três grupos de arma (`melee`, `ranged`, `magic`) são tags de metadata e **não** restringem a whitelist. A Proficiência da família continua exigida.
- Vigia com Chakram ou Adaga de Arremesso (ambas na whitelist da Vigia): essas armas têm `weapon.compat.ranged`, que as Artes de disparo aceitam (decisão do autor, 2026-12-07); as Artes de disparo ficam indisponíveis só enquanto nenhuma arma equipada tiver `bow`, `crossbow` ou `ranged`.
- Tecelão, Oráculo e Luminar não recebem restrição de arma implícita por Arte; suas Proficiências seguem a matriz do GDD v1.7.1 §24.2, e nenhuma Arte existente passa a exigir Foco Arcano.
- Uma skin de Classe mostrando espada, martelo, bastão, cajado, arco, besta ou foco **não cria loadout mecânico**.

---

# 7. Relação com Artes

## 7.1 Modelo oficial

```text
ART_WEAPON_REQUIREMENT_MODEL =
  NONE
  | TAG_ANY_OF(set explícito de compatibility tags)
```

Cada Arte declara sua própria regra.

O requisito não pode ser inferido da Classe ou do Caminho.

## 7.2 Requisitos vigentes

Há somente três estados funcionais necessários para as Artes atuais:

1. `NONE`;
2. `TAG_ANY_OF{weapon.compat.melee}`;
3. `TAG_ANY_OF{weapon.compat.bow, weapon.compat.crossbow, weapon.compat.ranged}` (v1.2.0).

Ter Proficiência de equipagem para uma arma não adiciona tags e não torna uma Arte utilizável se os equipamentos legais não satisfizerem o requisito daquela Arte. A tabela de requisitos das Artes atuais, os nomes das tags e a semântica de avaliação permanecem sem alteração.

## 7.3 Validação

A Configuração de Combate preserva o comportamento global:

- valida ao salvar/equipar Arte;
- revalida após mudança pertinente de Equipamento;
- valida antes de combate voluntário;
- valida no commit da ação;
- revalida após patch/recuperação pertinente.

Equipamento incompatível **não apaga a Arte**. A Configuração fica incompleta/inválida até o requisito voltar a ser satisfeito.

---

# 8. Itens não-arma

| Tipo | weapon_family | weapon_form | handedness | weapon.compat.* |
|---|---|---|---|---|
| Escudo | N/A | `weapon.form.shield` (descritiva) | `weapon.hands.one`, só Secundária | nenhuma (lista vazia explícita) |
| Acessório | N/A | N/A | N/A | nenhuma |
| Artefato | N/A | N/A | N/A | nenhuma |
| Cabeça | N/A | N/A | N/A | nenhuma |
| Torso | N/A | N/A | N/A | nenhuma |
| Mãos | N/A | N/A | N/A | nenhuma |
| Pés | N/A | N/A | N/A | nenhuma |
| Cosmético | N/A | N/A | N/A | nenhuma |

Observações:

- Um **escudo** é categoria defensiva separada, equipada só na Arma Secundária, e exige a Proficiência Escudo (GDD v1.7.1 §24.1). Seu template usa forma descritiva e lista vazia de tags: não é arma corpo a corpo, não satisfaz requisito de Arte e não concede Bloqueio inerente.
- Um **foco** visual não é automaticamente item equipável; os Focos Arcanos equipáveis são os templates do catálogo-base (§9.9).
- Se uma Arte futura exigir Escudo, Foco ou outra categoria não-arma, a Fonte da Arte deve criar requisito explícito apropriado. O presente contrato não inventa essa exigência.
- Equipamento defensivo e cosmético nunca herda weapon metadata por aparência.

---

# 9. Mapeamento canônico do conteúdo vigente

## 9.1 Escopo

Esta tabela cobre **todos os equipamentos de arma explicitamente publicados nas Fontes Regionais FINAL vigentes das Regiões 1–6**. Para Confins do Véu, ela incorpora somente os cinco registros explícitos de metadata publicados na §19.2 da Fonte Regional FINAL v1.0.0.

O Catálogo PLAYER_CLASS visual não adiciona armas mecânicas a esta lista.

Os `WEAPON_ID_OR_TYPE` abaixo são IDs estáveis de conteúdo deste contrato. Não prescrevem nome de tabela/campo de implementação.

## 9.2 Terras do Ocaso

| WEAPON_ID_OR_TYPE | Item | FAMILY | FORM | HANDEDNESS | SLOT | COMPATIBILITY_TAGS |
|---|---|---|---|---|---|---|
| `weapon.type.tdo.arma_caminhante` | Arma do Caminhante | N/A | `weapon.form.sword` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.melee` |
| `weapon.type.tdo.guarda_caminhante` | Guarda do Caminhante | N/A | `weapon.form.dagger` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |
| `weapon.type.tdo.arma_pesada_caminhante` | Arma Pesada do Caminhante | N/A | `weapon.form.bow` | `weapon.hands.two` | `weapon.slot.main_two_handed` | `weapon.compat.bow`, `weapon.compat.ranged` |
| `weapon.type.tdo.guarda_primeiro_selo` | Guarda do Primeiro Selo | N/A | `weapon.form.hammer` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |

A forma/tags desta tabela são **novas decisões explícitas deste contrato**, não inferências pelo nome.

## 9.3 Vales dos Enforcados

| WEAPON_ID_OR_TYPE | Item | FAMILY | FORM | HANDEDNESS | SLOT | COMPATIBILITY_TAGS |
|---|---|---|---|---|---|---|
| `weapon.type.vde.arma_vale` | Arma do Vale | N/A | `weapon.form.axe` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.melee` |
| `weapon.type.vde.guarda_enredada` | Guarda Enredada | N/A | `weapon.form.dagger` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |
| `weapon.type.vde.arma_pesada_lacos` | Arma Pesada dos Laços | N/A | `weapon.form.crossbow` | `weapon.hands.two` | `weapon.slot.main_two_handed` | `weapon.compat.crossbow`, `weapon.compat.ranged` |
| `weapon.type.vde.guarda_no_antigo` | Guarda do Nó Antigo | N/A | `weapon.form.sword` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |

**Guarda do Berço Silente não entra nesta tabela:** a Fonte Regional a define como **Torso**, não arma.

## 9.4 Planícies de Nareth

| WEAPON_ID_OR_TYPE | Item | FAMILY | FORM | HANDEDNESS | SLOT | COMPATIBILITY_TAGS |
|---|---|---|---|---|---|---|
| `weapon.type.nareth.arma_meridiano` | Arma do Meridiano | N/A | `weapon.form.spear` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.melee` |
| `weapon.type.nareth.guarda_marco` | Guarda de Marco | N/A | `weapon.form.dagger` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |
| `weapon.type.nareth.arma_pesada_horizonte` | Arma Pesada do Horizonte | N/A | `weapon.form.bow` | `weapon.hands.two` | `weapon.slot.main_two_handed` | `weapon.compat.bow`, `weapon.compat.ranged` |
| `weapon.type.nareth.guarda_camara_invertida` | Guarda da Câmara Invertida | N/A | `weapon.form.sword` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |
| `weapon.type.nareth.guarda_referencia` | Guarda da Referência | N/A | `weapon.form.hammer` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |

## 9.5 Várzeas Carmesins

| WEAPON_ID_OR_TYPE | Item | FAMILY | FORM | HANDEDNESS | SLOT | COMPATIBILITY_TAGS |
|---|---|---|---|---|---|---|
| `weapon.type.varzeas.arma_dique` | Arma do Dique | N/A | `weapon.form.hammer` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.melee` |
| `weapon.type.varzeas.guarda_salmoura` | Guarda de Salmoura | N/A | `weapon.form.dagger` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |
| `weapon.type.varzeas.arma_pesada_transferencia` | Arma Pesada de Transferência | N/A | `weapon.form.crossbow` | `weapon.hands.two` | `weapon.slot.main_two_handed` | `weapon.compat.crossbow`, `weapon.compat.ranged` |
| `weapon.type.varzeas.guarda_transferencia` | Guarda de Transferência | N/A | `weapon.form.sword` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |

## 9.6 Altos Cinéreos

O patch v1.0.1 de Altos corrige exclusivamente o contrato de unlock de Locais; o catálogo de Equipamentos permanece o publicado no fechamento regional.

| WEAPON_ID_OR_TYPE | Item / fonte | FAMILY | FORM | HANDEDNESS | SLOT | COMPATIBILITY_TAGS |
|---|---|---|---|---|---|---|
| `weapon.type.altos.arma_contrapeso` | Arma do Contrapeso · `craft.altos.ferreiro.principal.arma_contrapeso` | N/A | `weapon.form.hammer` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.melee` |
| `weapon.type.altos.guarda_escora` | Guarda de Escora · `craft.altos.ferreiro.secundaria.guarda_escora` | N/A | `weapon.form.axe` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |
| `weapon.type.altos.arma_pesada_pedreira` | Arma Pesada da Pedreira · `craft.altos.ferreiro.2h.arma_pedreira` | N/A | `weapon.form.crossbow` | `weapon.hands.two` | `weapon.slot.main_two_handed` | `weapon.compat.crossbow`, `weapon.compat.ranged` |
| `equipment.altos.campaign.p30.guarda_contraforte_final` | Guarda do Contraforte Final | N/A | `weapon.form.hammer` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |
| `equipment.altos.special.guarda_ordem_profunda` | Guarda da Ordem Profunda | N/A | `weapon.form.sword` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |

## 9.7 Confins do Véu

Transcrito de Confins do Véu v1.0.0 FINAL, §19.2.

| WEAPON_ID_OR_TYPE | Item / fonte | FAMILY | FORM | HANDEDNESS | SLOT | COMPATIBILITY_TAGS |
|---|---|---|---|---|---|---|
| `craft.confins.ferreiro.principal.lamina_baliza` | Lâmina de Baliza | N/A | `weapon.form.sword` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.melee` |
| `craft.confins.ferreiro.secundaria.guarda_marcha` | Guarda da Marcha | N/A | `weapon.form.dagger` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |
| `craft.confins.ferreiro.2h.arco_retorno` | Arco do Retorno | N/A | `weapon.form.bow` | `weapon.hands.two` | `weapon.slot.main_two_handed` | `weapon.compat.bow`, `weapon.compat.ranged` |
| `equipment.confins.campaign.p36.guarda_ultimo_protocolo` | Guarda do Último Protocolo | N/A | `weapon.form.hammer` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |
| `equipment.confins.special.guarda_duas_versoes` | Guarda das Duas Versões | N/A | `weapon.form.sword` | `weapon.hands.one` | `weapon.slot.secondary_only` | `weapon.compat.melee` |

Os IDs são os publicados pela Fonte Regional; nenhum alias é criado. Os nomes de exibição seguem a Fonte Regional de Confins do Véu v1.0.0.

## 9.9 Catálogo-base v1.1.1 (tags de grupo da v1.2.0)

Um template por identidade concreta do catálogo final (GDD v1.7.1 §24.2). Não entram no Saque normal; seis deles são a arma inicial de cada Classe (GDD v1.7.1 §24.7).

| WEAPON_ID | Item | FORM | HANDEDNESS | SLOT | COMPATIBILITY_TAGS | Família de Proficiência |
|---|---|---|---|---|---|---|
| `weapon.type.base.espada` | Espada | `weapon.form.sword` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.melee` | Espadas |
| `weapon.type.base.espada_de_guerra` | Espada de Guerra | `weapon.form.sword` | `weapon.hands.two` | `weapon.slot.main_two_handed` | `weapon.compat.melee` | Espadas |
| `weapon.type.base.adaga` | Adaga | `weapon.form.dagger` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.melee` | Lâminas |
| `weapon.type.base.adaga_de_arremesso` | Adaga de Arremesso | `weapon.form.dagger` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.ranged` | Lâminas |
| `weapon.type.base.chakram` | Chakram | `weapon.form.chakram` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.ranged` | Lâminas |
| `weapon.type.base.lamina_dupla` | Lâmina Dupla | `weapon.form.double_blade` | `weapon.hands.two` | `weapon.slot.main_two_handed` | `weapon.compat.melee` | Lâminas |
| `weapon.type.base.maca` | Martelo | `weapon.form.hammer` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.melee` | Contundentes |
| `weapon.type.base.martelo_de_guerra` | Martelo de Guerra | `weapon.form.hammer` | `weapon.hands.two` | `weapon.slot.main_two_handed` | `weapon.compat.melee` | Contundentes |
| `weapon.type.base.machado` | Machado | `weapon.form.axe` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.melee` | Machados |
| `weapon.type.base.machado_de_guerra` | Machado de Guerra | `weapon.form.axe` | `weapon.hands.two` | `weapon.slot.main_two_handed` | `weapon.compat.melee` | Machados |
| `weapon.type.base.lanca` | Lança | `weapon.form.spear` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.melee` | Hastes |
| `weapon.type.base.alabarda` | Alabarda | `weapon.form.halberd` | `weapon.hands.two` | `weapon.slot.main_two_handed` | `weapon.compat.melee` | Hastes |
| `weapon.type.base.azagaia` | Azagaia | `weapon.form.javelin` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.ranged` | Hastes |
| `weapon.type.base.arco` | Arco | `weapon.form.bow` | `weapon.hands.two` | `weapon.slot.main_two_handed` | `weapon.compat.bow`, `weapon.compat.ranged` | Arcos |
| `weapon.type.base.besta_de_mao` | Besta de Mão | `weapon.form.crossbow` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.crossbow`, `weapon.compat.ranged` | Bestas |
| `weapon.type.base.besta_pesada` | Besta Pesada | `weapon.form.crossbow` | `weapon.hands.two` | `weapon.slot.main_two_handed` | `weapon.compat.crossbow`, `weapon.compat.ranged` | Bestas |
| `weapon.type.base.cetro` | Cetro | `weapon.form.scepter` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.magic` | Focos Arcanos |
| `weapon.type.base.orbe` | Orbe | `weapon.form.orb` | `weapon.hands.one` | `weapon.slot.main_only` | `weapon.compat.magic` | Focos Arcanos |
| `weapon.type.base.cajado` | Cajado | `weapon.form.staff` | `weapon.hands.two` | `weapon.slot.main_two_handed` | `weapon.compat.magic` | Focos Arcanos |
| `weapon.type.base.escudo` | Escudo | `weapon.form.shield` | `weapon.hands.one` | `weapon.slot.secondary_only` | lista vazia | Escudo |

## 9.11 Orbe e Cetro Nv.1 Comum (v1.2.0)

Orbe e Cetro Nv.1 Comum: **ATQ 1**, nenhum outro atributo (Principal, uma mão; decisão do autor, 2026-12-07). É o resultado da fórmula `ceil(16 × G(1))` da Baseline Numérica v2.0, congelado como regra.

## 9.10 Identidade de Proficiência das armas publicadas

Cada arma publicada recebe, por ID exato, uma identidade concreta do catálogo final. A identidade define a família de Proficiência; forma, nome e mãos nunca a inferem. Os IDs publicados não mudam.

| WEAPON_ID_OR_TYPE | Item | Identidade |
|---|---|---|
| `weapon.type.tdo.arma_caminhante` | Arma do Caminhante | Espada |
| `weapon.type.tdo.guarda_caminhante` | Guarda do Caminhante | Adaga |
| `weapon.type.tdo.arma_pesada_caminhante` | Arma Pesada do Caminhante | Arco |
| `weapon.type.tdo.guarda_primeiro_selo` | Guarda do Primeiro Selo | Martelo (1 mão) |
| `weapon.type.vde.arma_vale` | Arma do Vale | Machado |
| `weapon.type.vde.guarda_enredada` | Guarda Enredada | Adaga |
| `weapon.type.vde.arma_pesada_lacos` | Arma Pesada dos Laços | Besta Pesada |
| `weapon.type.vde.guarda_no_antigo` | Guarda do Nó Antigo | Espada |
| `weapon.type.nareth.arma_meridiano` | Arma do Meridiano | Lança |
| `weapon.type.nareth.guarda_marco` | Guarda de Marco | Adaga |
| `weapon.type.nareth.arma_pesada_horizonte` | Arma Pesada do Horizonte | Arco |
| `weapon.type.nareth.guarda_camara_invertida` | Guarda da Câmara Invertida | Espada |
| `weapon.type.nareth.guarda_referencia` | Guarda da Referência | Martelo (1 mão) |
| `weapon.type.varzeas.arma_dique` | Arma do Dique | Martelo (1 mão) |
| `weapon.type.varzeas.guarda_salmoura` | Guarda de Salmoura | Adaga |
| `weapon.type.varzeas.arma_pesada_transferencia` | Arma Pesada de Transferência | Besta Pesada |
| `weapon.type.varzeas.guarda_transferencia` | Guarda de Transferência | Espada |
| `weapon.type.altos.arma_contrapeso` | Arma do Contrapeso | Martelo (1 mão; decisão do autor) |
| `weapon.type.altos.guarda_escora` | Guarda de Escora | Machado |
| `weapon.type.altos.arma_pesada_pedreira` | Arma Pesada da Pedreira | Besta Pesada |
| `equipment.altos.campaign.p30.guarda_contraforte_final` | Guarda do Contraforte Final | Martelo (1 mão) |
| `equipment.altos.special.guarda_ordem_profunda` | Guarda da Ordem Profunda | Espada |
| `craft.confins.ferreiro.principal.lamina_baliza` | Lâmina de Baliza | Espada |
| `craft.confins.ferreiro.secundaria.guarda_marcha` | Guarda da Marcha | Adaga |
| `craft.confins.ferreiro.2h.arco_retorno` | Arco do Retorno | Arco |
| `equipment.confins.campaign.p36.guarda_ultimo_protocolo` | Guarda do Último Protocolo | Martelo (1 mão) |
| `equipment.confins.special.guarda_duas_versoes` | Guarda das Duas Versões | Espada |

Os três registros de ferreiro de Confins do Véu (§9.7) estão registrados no código, mas suas receitas ainda não foram implementadas.

## 9.8 Auditoria do mapeamento

Total de armas player-equippable publicadas e mapeadas neste contrato: **27** (22 + 5).

Distribuição:

- Terras do Ocaso: 4;
- Vales dos Enforcados: 4;
- Planícies de Nareth: 5;
- Várzeas Carmesins: 4;
- Altos Cinéreos: 5;
- Confins do Véu: 5.

Todo item possui explicitamente:

- form;
- handedness;
- slot eligibility;
- compatibility tags.

Nenhum depende de inferência.

---

# 10. Conteúdo legado

## 10.1 Política escolhida

**LEGACY_ITEM_POLICY = D — EXACT_CANONICAL_MAPPING_OR_UNMAPPED**

Não será feito backfill semântico por texto/família histórica.

## 10.2 Regra

Um equipamento criado antes deste contrato pode receber o metadata vigente **somente quando sua identidade de conteúdo for comprovadamente a mesma de uma entrada canônica da tabela da seção 9**.

Mapeamento permitido:

```text
identidade canônica exata conhecida
-> entrada exata da seção 9
-> metadata exato da mesma linha
```

Proibido:

```text
nome parecido -> mapear
old_family -> mapear
Classe do dono -> mapear
slot histórico -> adivinhar form/tag
asset visual -> mapear
aparência -> mapear
"sempre foi assim no código" -> mapear
```

## 10.3 Legado sem correspondência

Se um ID técnico histórico não possui correspondência unívoca com uma entrada da seção 9:

**LEGACY_WEAPON_STATUS = UNMAPPED**

Sem correspondência canônica:

- não recebe form por aproximação;
- não recebe handedness por aproximação;
- não recebe compatibility tag;
- não pode ser considerado capaz de satisfazer `weapon_requirement`;
- não vira cânone por existir no banco/código;
- deve ser reportado ao Game Design como identidade de conteúdo a reconciliar caso precise continuar vigente.

Se estiver presente em estado recuperado, o item continua sendo propriedade do personagem; porém a Configuração que dependa dele como arma válida não pode ser considerada completa até existir correspondência canônica inequívoca. Este contrato não prescreve como bytes/linhas devem ser migrados ou armazenados.

## 10.5 Migração dos drops legados de Terras do Ocaso (v1.1.1)

Até 2026-10-17 a tabela de Saque genérico criava exatamente três armas, sem ID: `(Arma do Caminhante, Principal)`, `(Guarda do Caminhante, Secundária)` e `(Arma Pesada do Caminhante, 2H)`. A mesma revisão de código substituiu essas três entradas, uma a uma, por `weapon.type.tdo.arma_caminhante`, `weapon.type.tdo.guarda_caminhante` e `weapon.type.tdo.arma_pesada_caminhante`. Por decisão do autor (2026-11-13), a migração de banco grava esses IDs nos itens legados com o par exato (nome do template, slot) e sem `weapon_type_id`. Isso é correspondência de identidade de template comprovada, não aproximação por nome: nenhum outro par é mapeado. Qualquer arma que continue `UNMAPPED` não pode ser equipada; se já estiver equipada, permanece até ser trocada.

## 10.4 Taxonomia histórica

As 14 famílias históricas:

- não recebem tabela de conversão;
- não são alias canônico;
- não podem ser usadas para inferir os quatro eixos vigentes;
- só podem ser consultadas pela engenharia como evidência histórica para localizar possíveis IDs, nunca como autoridade do resultado.

---

# 11. Persistência — contrato sem schema

A classificação abaixo descreve o que precisa existir de modo autoritativo e recuperável; não obriga campo/coluna específica.

```text
WEAPON_FAMILY_PERSISTENCE = NOT_STORED

WEAPON_FORM_PERSISTENCE = REQUIRED
  Fonte canônica: definição vigente do weapon item/type.
  Não é estado mutável por item_instance.

HANDEDNESS_PERSISTENCE = DERIVED
  Fonte canônica da derivação: definição vigente exata do weapon item/type.
  Nunca derivar de form/nome/família histórica.

COMPATIBILITY_TAGS_PERSISTENCE = DERIVED
  Fonte canônica da derivação: definição vigente exata do weapon item/type.
  Nunca derivar de form/nome/Classe/aparência.

SLOT_ELIGIBILITY_PERSISTENCE = DERIVED
  Fonte canônica da derivação: definição vigente exata do weapon item/type.
```

### Interpretação de `WEAPON_FORM_PERSISTENCE = REQUIRED`

“Required” significa que toda definição canônica de arma precisa carregar uma forma inequívoca e recuperável. Não significa que Game Design exige duplicar o valor mutável dentro de cada instância se a implementação já possui referência estável à definição de conteúdo.

---

# 12. Player-facing

Na ficha/detalhe de uma arma, além dos campos de Equipamento globais já existentes, exibir:

1. **Nome**;
2. **Slot** — Principal / Secundária / Duas Mãos;
3. **Forma** — player-facing de `weapon_form`;
4. **Mãos** — `1 mão` ou `2 mãos`;
5. **Compatibilidade de Artes**:
   - Corpo a corpo;
   - Arco;
   - Besta;
   - ou combinação explícita futura.

Não exibir raw IDs ao jogador.

Não exibir “Família de Arma”, pois `weapon_family` não existe.

Não exibir “Classe permitida” quando não houver restrição explícita.

Quando uma Arte estiver bloqueada por armamento, o feedback deve informar o requisito funcional ausente, como já exige o GDD.

---

# 13. Validação de consistência

## 13.1 Family × Form

Aprovado.

`weapon_family` não existe, portanto não pode contradizer nem comandar `weapon_form`.

## 13.2 Form × Handedness

Aprovado.

Nenhum form possui handedness implícito. A tabela da seção 9 declara cada combinação individualmente.

## 13.3 Handedness × Slot

Aprovado.

- toda 1H atual declara `main_only` ou `secondary_only`;
- toda 2H atual declara `main_two_handed`;
- nenhuma 1H recebe acesso automático ao slot oposto.

## 13.4 Form × Compatibility

Aprovado.

A compatibilidade está repetida explicitamente por item. Mesmo uma relação intuitiva como `bow + weapon.compat.bow` é declaração, não regra derivada.

## 13.5 Classes

Aprovado.

Proficiências de equipagem seguem a matriz do GDD v1.7.1 §24.2 e a identidade da §9.10; nenhuma Classe recebe compatibility tag por isso.

## 13.6 Artes

Aprovado.

As regras vigentes cabem em `NONE` ou `TAG_ANY_OF`. Nenhuma Arte atual exige family/form diretamente.

## 13.7 Itens não-arma

Aprovado.

Escudos, focos, armaduras, acessórios, artefatos e cosméticos não recebem weapon metadata por aparência ou slot.

## 13.8 Legado

Aprovado.

Existe política fechada para IDs conhecidos e desconhecidos, sem inferência textual ou histórica.

## 13.9 Conteúdo atual

Aprovado.

As 27 armas publicadas nas Fontes Regionais FINAL vigentes das Regiões 1–6 estão mapeadas integralmente na seção 9, incluindo os cinco registros de Confins do Véu da §9.7, e cada uma tem identidade de Proficiência na §9.10. O catálogo-base da §9.9 soma 20 templates.

IDs de arma existentes apenas em código histórico e não publicados pelas Fontes **não são “arma vigente” por esse fato**. Permanecem legado não canônico até correspondência explícita.

---

# 14. Contrato final

```text
WEAPON_METADATA_MODEL =
  DESCRIPTIVE_FORM
  + EXPLICIT_HANDEDNESS
  + EXPLICIT_SLOT_ELIGIBILITY
  + EXPLICIT_COMPATIBILITY_TAGS

WEAPON_FAMILY_STORED = NO
WEAPON_FAMILY_VALUES = N/A

WEAPON_FORM_STORED = YES
WEAPON_FORM_NULL_FOR_CANONICAL_WEAPON = NO
WEAPON_FORM_VALUES =
  weapon.form.sword
  weapon.form.dagger
  weapon.form.axe
  weapon.form.hammer
  weapon.form.spear
  weapon.form.bow
  weapon.form.crossbow
  weapon.form.staff
  weapon.form.chakram
  weapon.form.double_blade
  weapon.form.halberd
  weapon.form.javelin
  weapon.form.scepter
  weapon.form.orb
  weapon.form.shield

HANDEDNESS_VALUES =
  weapon.hands.one
  weapon.hands.two

SLOT_RULES =
  weapon.slot.main_only
  weapon.slot.secondary_only
  weapon.slot.main_two_handed
  2H_BLOCKS_SECONDARY = YES
  ONE_HANDED_CROSS_SLOT_INFERENCE = NO

COMPATIBILITY_TAG_MODEL =
  EXPLICIT_PER_ITEM
  weapon.compat.melee
  weapon.compat.ranged
  weapon.compat.magic
  weapon.compat.bow
  weapon.compat.crossbow
  ONE_GROUP_TAG_PER_WEAPON = YES
  SHIELD_OUTSIDE_GROUPS = YES

ARMOR_CATEGORIES = Vestes | Leve | Média | Pesada (§16)

CLASS_WEAPON_RULES =
  CLASS_EQUIPS_ONLY_MAIN_GROUP_PLUS_SHIELD = YES
  GLOBAL_CLASS_PROFICIENCY_AS_ART_GATE = NONE
  SENTINELA = ART_REQUIREMENTS_ONLY
  ERRANTE = ART_REQUIREMENTS_ONLY
  VIGIA = ART_REQUIREMENTS_ONLY
  TECELAO = NO_CURRENT_WEAPON_REQUIREMENT
  ORACULO = NO_CURRENT_WEAPON_REQUIREMENT
  LUMINAR = NO_CURRENT_WEAPON_REQUIREMENT

ART_WEAPON_REQUIREMENT_MODEL =
  NONE
  TAG_ANY_OF(tags_explicitly_published)

NON_WEAPON_ITEM_POLICY =
  WEAPON_FAMILY = N/A
  WEAPON_FORM = N/A
  HANDEDNESS = N/A
  COMPATIBILITY_TAGS = NONE
  UNLESS_FUTURE_SOURCE_EXPLICITLY_DEFINES_OTHERWISE

LEGACY_ITEM_POLICY =
  EXACT_CANONICAL_MAPPING_OR_UNMAPPED
  NO_NAME_INFERENCE
  NO_CLASS_INFERENCE
  NO_OLD_FAMILY_INFERENCE
  NO_VISUAL_INFERENCE

WEAPON_FAMILY_PERSISTENCE = NOT_STORED
WEAPON_FORM_PERSISTENCE = REQUIRED
HANDEDNESS_PERSISTENCE = DERIVED_FROM_CANONICAL_ITEM_DEFINITION
COMPATIBILITY_TAGS_PERSISTENCE = DERIVED_FROM_CANONICAL_ITEM_DEFINITION

PLAYER_FACING_FIELDS =
  Nome
  Slot
  Forma
  Mãos
  Compatibilidade de Artes

EQUIPMENT_PROFICIENCY_REQUIRED = DECLARADA POR ITEM QUANDO APLICÁVEL
EQUIPMENT_PROFICIENCY_FROM_WEAPON_FORM = NO
ART_REQUIREMENT_FROM_EQUIP_PROFICIENCY = NO
COMPATIBILITY_TAGS_EMPTY_LIST = VALID_EXPLICIT_EMPTY_SET
COMPATIBILITY_TAGS_ABSENT_OR_NULL = INVALID_WHEN_EXPLICIT_DECLARATION_REQUIRED
SHIELD = NON_WEAPON_SECONDARY_REQUIRES_PROFICIENCY_ESCUDO
TWO_HANDED_MAIN_BLOCKS_SECONDARY = YES

CURRENT_WEAPON_MAPPING =
  SECTION_9
```

---

# 15. Estado de Game Design

Não permanece arma vigente publicada nas Fontes atuais das Regiões 1–6 dependendo de inferência de:

- family;
- form;
- handedness;
- slot;
- compatibility.

Confins do Véu possui Fonte Regional FINAL v1.0.0. Os cinco registros de arma publicados em sua §19.2 estão relacionados na §9.7 deste contrato. A cobertura desta tabela passa a ser Regiões 1–6; nenhum dos demais itens ou IDs candidatos da Fase 2E é validado por esta revisão.

A taxonomia histórica de 14 famílias não é reativada.

A implementação deve sincronizar este contrato antes de reativar ou recuperar Character Progression dependente desses metadados.

# 16. Armaduras: Vestes, Leve, Média e Pesada (v1.2.0)

Por decisão do autor (2026-12-07), as **quatro categorias de armadura** valem: **Vestes, Leve, Média e Pesada**. Esta seção **restaura** as categorias de proteção corporal e **remove, só neste ponto**, o texto de revogação da Sincronização de 2026-11-13 de `SOURCE_AUTHORITY.md`. A classe de armadura é do *template* de Cabeça, Torso, Mãos e Pés; os núcleos, as Proficiências de Armadura e a camada de Esquiva/Bloqueio seguem a **Especificação de Classes de Armadura v1.0.0** (`docs/specs/ASTERION_ESPECIFICACAO_CLASSES_DE_ARMADURA_v1_0_0.md`) e os valores em Coroas da Baseline Numérica v2.0. Armadura não recebe weapon metadata (§8); nenhum número novo é criado por esta seção.

**WEAPON_METADATA_DESIGN_STATUS = FINAL_IMPLEMENTABLE**
