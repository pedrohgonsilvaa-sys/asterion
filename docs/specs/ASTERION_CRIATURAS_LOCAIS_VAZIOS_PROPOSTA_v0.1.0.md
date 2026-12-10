# Criaturas para Locais vazios no Desbravar: proposta v0.1.0

**Status: nomes e design aprovados pelo autor em 2026-12-09 (perguntas 1 a 4 e 6 pelas recomendações; pergunta 5 ainda aberta: conferir os nomes no Bestiário v2.1.3). Decisões: (1) cobrir o caso pós-Legado em todas as Regiões; (2) Posto de Nareth sem criatura, com o Desbravar sem combate ali; (3) Ruínas só com fauna; (4) `unlock_level` igual à entrada da Região; (6) todas Comum.** Nada aqui é canon ainda, até os números e a conferência dos nomes. Sem números de balanceamento: HP, ATQ, DEF, AGI, barreira, duração, chance, peso e `max_level` ficam com a escala (`docs/balance/ASTERION_ESCALA_NOVA_v1.0.0_FINAL.md`) e com a revisão do systems-designer. Origem do pedido: `docs/PENDENCIAS.md` seção 8.

## 1. Fontes usadas e o que falta

- `SOURCE_AUTHORITY.md` (índice de 2026-12-05): Terras do Ocaso v1.0.19 FINAL, Vales v1.0.6 FINAL, Nareth v1.0.2 FINAL, Várzeas v1.0.3 FINAL, Altos v1.0.1 FINAL, Confins v1.0.0 FINAL. Todas existem na raiz do repositório e foram lidas só nas seções de Locais, pools e Desbravar.
- Escala Nova v1.0.0 FINAL: categorias Comum, Incomum, Elite e Chefe; regra de nível do inimigo (seção 2.3).
- **Não está no repositório:** o Bestiário Canônico Visual v2.1.3. Por isso não consegui conferir se os nomes propostos já existem lá. Os nomes foram conferidos só contra os pools das Fontes Regionais. **Antes de aprovar, o autor deve checar cada nome no Bestiário.**

## 2. Regra de nível que cria o vazio

- Terras do Ocaso, Solo: só entram criaturas com `unlock_level <= jogador + 2` (Escala 2.3). Por isso as Ruínas ficam vazias nos Nv.1 e 2.
- Demais regiões: `min(nível de referência, max_level)`, respeitando o `unlock_level`. O Local fica vazio enquanto o jogador está abaixo da criatura de menor `unlock_level` (a coluna "até o N" da lista).
- Por que o vazio pode acontecer: nas Terras do Ocaso todos os Locais nascem descobertos, sem gate de nível (SOURCE_AUTHORITY, 2026-11-26). Nas outras regiões, as missões de acesso exigem nível maior que o vazio (por exemplo, Bastilha: P28 no Nv.47; Fraturas: P33 no Nv.55; Nó Central: P34 no Nv.57). Mas a regra do Legado diz que, depois da Ascensão, o personagem volta ao Nv.1, preserva Locais descobertos e pode viajar a qualquer Local descoberto sem gate de nível (SOURCE_AUTHORITY, "Legado I–V"). Esse é o caminho que explica o vazio fora das Terras do Ocaso. Isto fica como pergunta 1 ao autor, porque PENDENCIAS diz "ainda não verificado".

## 3. Critério comum de nível de entrada

Para fechar a lacuna inteira, o `unlock_level` proposto de cada criatura é o **nível de entrada da Região** (Vales 11, Nareth 21, Várzeas 31, Altos 41, Confins 51; Terras do Ocaso 1). Isso respeita a lista: o valor fica sempre abaixo da criatura mínima atual do Local. Se o autor preferir cobrir só parte da lacuna, basta subir o `unlock_level`, sem passar do valor da coluna "mínima atual". O `max_level` de cada criatura deve se sobrepor à criatura mínima atual do Local, para a transição ser contínua (valor final: systems-designer).

Todas as propostas são **Comum**. A categoria Incomum (fator maior de HP e XP na Escala) fica como opção do systems-designer, não recomendada para a entrada da região.

## 4. Propostas por Local

### 4.1 Terras do Ocaso: Ruínas do Vigia
- **Mínima atual / vazio:** Carniçal de Fuligem, unlock 5; vazio nos Nv.1 e 2.
- **Opções de nome:** A) **Roedor de Escombro**; B) **Guarda de Entulho**. Recomendo A.
- **Categoria e entrada:** Comum, `unlock_level` 1 (alcance +2 já cobre).
- **Ecologia (2 a 4 linhas):** Bicho de ruína que vive sob lajes caídas e se alimenta de fuligem e restos de ração dos antigos Vigias. Sai à noite pelos limites do Local e recua para dentro das paredes quando ferido. Não guarda nada; só ocupa o espaço que a guarda deixou. Tom da região: cinza, abandono, função de guarda sem guardas.
- **Lacuna que preenche:** o iniciante que abre as Ruínas (Local nasce descoberto) enfrenta um animal de ruína, e não um Carniçal ou Vigia pensados para Nv.5 a 10. A Função regional (barreiras, DEF, estrutura de guarda) fica com a opção B, caso o autor queira ensinar barreira cedo; isso é pergunta 3.
- **Marcado como: proposta, não aprovada.**

### 4.2 Vales dos Enforcados: Baixios Enredados
- **Mínima atual / vazio:** Aranha de Cipó e Cervo do Nó, unlock 13; vazio até o Nv.12.
- **Opções:** A) **Lesma de Turfa**; B) **Corvo de Cordame**. Recomendo A.
- **Categoria e entrada:** Comum, `unlock_level` 11.
- **Ecologia:** Molusco grande que desliza sobre a turfa e as raízes, atraído por água parada e carniça. Se arrasta em grupo pequeno pelos caminhos sufocados e deixa rastro viscoso (liga com "Rastros na Turfa" do Desbravar). Sem inteligência; reage só ao movimento.
- **Lacuna que preenche:** o jogador de Nv.11 e 12 que chega ao fundo úmido encontra um inimigo da fauna do pântano, mais fraco que as Aranhas e Cervos de Nv.13+, mas coerente com a "pressão sustentada" do Local.
- **Marcado como: proposta, não aprovada.**

### 4.3 Vales dos Enforcados: Claustro das Raízes
- **Mínima atual / vazio:** Casca Errante, unlock 15; vazio até o Nv.14.
- **Opções:** A) **Rato de Claustro**; B) **Broto Estrangulador**. Recomendo B (mais ligado às raízes).
- **Categoria e entrada:** Comum, `unlock_level` 11.
- **Ecologia:** Rebento de raiz que se enrola em corredores e muros do complexo e se mexe só quando algo pisa perto. Cresce onde a pedra rachou. Não é um dos Vigias Enraizados: é o que sobra da mesma raiz antes de virar guarda.
- **Lacuna que preenche:** dá ao jogador de Nv.11 a 14 algo a enfrentar no Claustro antes da Casca Errante, mantendo o tema (raízes atravessando corredores).
- **Marcado como: proposta, não aprovada.**

### 4.4 Planícies de Nareth: Posto de Nareth
- **Situação:** **pergunta ao autor.** A Fonte (seção 3.2 e 10.6) define o Posto como **hub seguro**, sem pool de Caçada nem Ronda, e a seção 11 não traz Desbravar para ele. Uma criatura ali contradiz a Fonte.
- Não proponho criatura. Ver pergunta 2.

### 4.5 Planícies de Nareth: Campos Invertidos
- **Mínima atual / vazio:** Escaravelho de Canal e Cervo do Horizonte, unlock 23; vazio até o Nv.22.
- **Opções:** A) **Lebre de Marco Torto**; B) **Besouro de Prumo**. Recomendo A.
- **Categoria e entrada:** Comum, `unlock_level` 21.
- **Ecologia:** Herbívoro das campinas que pasta onde declives e sombras não concordam. Foge em linha reta e erra a direção, como se o chão mentisse. A distorção é sutil, sem surrealismo (a Fonte proíbe céu invertido e coisas flutuantes).
- **Lacuna que preenche:** o jogador de Nv.21 e 22 enfrenta fauna de campo da própria Região em vez de depender de criaturas de Nv.23+.
- **Marcado como: proposta, não aprovada.**

### 4.6 Planícies de Nareth: Observatório do Eixo
- **Mínima atual / vazio:** Casco Invertido, unlock 25; vazio até o Nv.24.
- **Opções:** A) **Aferidor Solto**; B) **Cão de Alinhamento**. Recomendo A.
- **Categoria e entrada:** Comum, `unlock_level` 21.
- **Ecologia:** Pequeno autômato ou fauna presa a instrumentos de medição do complexo baixo, que repete uma rotina de aferição quebrada. Ataca quem cruza a linha de alinhamento, sem perseguir. O Observatório é de medição, não de astronomia (Fonte).
- **Lacuna que preenche:** entrada de Nv.21 a 24 com um inimigo ligado à função do Local (medição e alinhamento), antes do Casco e do Vigia do Meridiano.
- **Marcado como: proposta, não aprovada.**

### 4.7 Várzeas Carmesins: Hortos Hemaris
- **Mínima atual / vazio:** Aranha de Junco e Cervo Ferrugem, unlock 33; vazio até o Nv.32.
- **Opções:** A) **Caramujo de Horto**; B) **Zangão Rubro**. Recomendo A.
- **Categoria e entrada:** Comum, `unlock_level` 31.
- **Ecologia:** Molusco de casca ferruginosa que sobrevive nos antigos canteiros terapêuticos, alimentando-se de restos vegetais de cultivo. Carrega resíduo do solo tratado na casca. Sem ligação explícita com o Projeto Hemaris: a Fonte diz que o nome só se liga à função biológica pela Campanha.
- **Lacuna que preenche:** Nv.31 a 32 que abrem os Hortos (faixa 35 a 39) enfrentam fauna de cultivo, e não os Enxertos ou a Lampreia de Nv.35.
- **Marcado como: proposta, não aprovada.**

### 4.8 Várzeas Carmesins: Galerias de Transferência
- **Mínima atual / vazio:** Enxerto de Horto, unlock 35; vazio até o Nv.34.
- **Opções:** A) **Enguia de Tubo**; B) **Verme de Válvula**. Recomendo A.
- **Categoria e entrada:** Comum, `unlock_level` 31.
- **Ecologia:** Peixe longo que nada nos tubos e reservatórios das galerias e sai quando a pressão cai. Vive de resíduo biológico preso nas paredes. É fauna, não "magia de alma": a Fonte pede que "Transferência" seja lida como função técnica.
- **Lacuna que preenche:** Nv.31 a 34 nas galerias enfrentam um inimigo da infraestrutura de tubos, antes do Enxerto, da Mariposa de Soro e do Vigia Hemaris.
- **Marcado como: proposta, não aprovada.**

### 4.9 Altos Cinéreos: Bastilha de Carga
- **Mínima atual / vazio:** Quebra-Cabos (pool da Bastilha), criatura mínima de unlock 43; vazio até o Nv.42. (Corrigido em 2026-12-09: antes estava Morcego, que no código tem unlock 44.)
- **Opções:** A) **Pombo de Selo**; B) **Servo de Lastro**. Recomendo A.
- **Categoria e entrada:** Comum, `unlock_level` 41.
- **Ecologia:** Ave que faz ninho nas travas e correntes da Bastilha e se alimenta do que cai das cargas. Defende o ninho a bicadas, sem seguir ninguém. Combina com o tom administrativo do Local (ordens, selos, "Sala sem Turno").
- **Lacuna que preenche:** quem chega à Bastilha com Nv.41 e 42 (só pode ocorrer por viagem após Legado, ver seção 2) enfrenta fauna da própria estrutura, antes de Morcego, Carcaça, Quebra-Cabos e Vigia.
- **Marcado como: proposta, não aprovada.**

### 4.10 Confins do Véu: Fraturas do Limiar
- **Mínima atual / vazio:** criatura mínima de unlock 52 (pool das Fraturas); vazio até o Nv.51.
- **Opções:** A) **Lebre de Dobra**; B) **Sombra Atrasada**. Recomendo A.
- **Categoria e entrada:** Comum, `unlock_level` 51.
- **Ecologia:** Animal pequeno que cruza a fratura e reaparece um passo antes ou depois do ponto onde estava. Não é ilusão: o golpe acerta onde o corpo está. Foge ao ser ferido e volta pelo mesmo caminho. Tom: estados que não concordam, sem afirmar dois mundos (a Fonte evita essa afirmação).
- **Lacuna que preenche:** Nv.51 a 54 que alcançarem as Fraturas (só por Legado) enfrentam fauna do limiar, antes da Aranha de Limiar, da Sanguessuga Pálida e da Casca de Reflexo.
- **Marcado como: proposta, não aprovada.**

### 4.11 Confins do Véu: Nó Central
- **Mínima atual / vazio:** criatura mínima de unlock 55 (pool do Nó); vazio até o Nv.54.
- **Opções:** A) **Caranguejo de Referência**; B) **Rastreador de Marco**. Recomendo A.
- **Categoria e entrada:** Comum, `unlock_level` 51.
- **Ecologia:** Crustáceo que anda ao longo de cabos de condução e juntas de marco, alinhando-se à linha mais reta. Ataca o que corta sua rota. Fica fora do pool do Vigia Desfasado (que continua o inimigo-tema do Nó) e não se confunde com Custódio ou Preceptor.
- **Lacuna que preenche:** Nv.51 a 54 no Nó (só por Legado) enfrentam uma criatura de rota e condução, antes da Sanguessuga Pálida e do Vigia Desfasado.
- **Marcado como: proposta, não aprovada.**

## 5. Resumo

| Local | Região | Proposta (recomendada) | Cat. | unlock_level | Estado |
|---|---|---|---|---|---|
| Ruínas do Vigia | Terras do Ocaso | Roedor de Escombro | Comum | 1 | proposta, não aprovada |
| Baixios Enredados | Vales | Lesma de Turfa | Comum | 11 | proposta, não aprovada |
| Claustro das Raízes | Vales | Broto Estrangulador | Comum | 11 | proposta, não aprovada |
| Posto de Nareth | Nareth | nenhuma | n/a | n/a | pergunta ao autor |
| Campos Invertidos | Nareth | Lebre de Marco Torto | Comum | 21 | proposta, não aprovada |
| Observatório do Eixo | Nareth | Aferidor Solto | Comum | 21 | proposta, não aprovada |
| Hortos Hemaris | Várzeas | Caramujo de Horto | Comum | 31 | proposta, não aprovada |
| Galerias de Transferência | Várzeas | Enguia de Tubo | Comum | 31 | proposta, não aprovada |
| Bastilha de Carga | Altos | Pombo de Selo | Comum | 41 | proposta, não aprovada |
| Fraturas do Limiar | Confins | Lebre de Dobra | Comum | 51 | proposta, não aprovada |
| Nó Central | Confins | Caranguejo de Referência | Comum | 51 | proposta, não aprovada |

10 Locais propostos, 1 em pergunta (Posto de Nareth).

## 6. Lacunas para o autor

1. **Acesso por nível.** Em Vales, Nareth, Várzeas, Altos e Confins, as missões de acesso exigem nível acima do vazio. O vazio só ocorre por viagem pós-Legado (Nv.1 com Locais descobertos e sem gate de nível). Confirma que esse caso deve ser coberto? Opções: (A) sim, criar as criaturas; (B) não, cobrir só as Terras do Ocaso. Recomendo A, pois a regra do Legado já é decisão sua.
2. **Posto de Nareth.** A Fonte o define como hub seguro, sem Caçada, Ronda nem Desbravar de combate. Opções: (A) manter sem criatura e garantir que o Desbravar não abra combate ali; (B) permitir uma criatura de entrada só para o fallback. Recomendo A.
3. **Função regional nas Ruínas.** Quer que a criatura de entrada ensine barreira e DEF (opção B, Guarda de Entulho) ou seja só fauna (opção A)? Recomendo A para o Nv.1.
4. **Nível de entrada.** Confirma `unlock_level` igual ao nível de entrada da Região (seção 3)? A alternativa é uma entrada mais alta, cobrindo só parte da lacuna.
5. **Nomes.** O Bestiário Canônico Visual v2.1.3 não está no repositório. Confira se algum nome já existe ou conflita.
6. **Categoria.** Todas Comum. Alguma deve ser Incomum (por exemplo, o Aferidor Solto no Observatório)?
7. **Valores numéricos.** `max_level`, peso no pool, kit de ações e estatísticas: systems-designer, depois de aprovadas as criaturas.

## 7. Critérios de aceite (para o QA)

1. Cada Local da seção 5 com criatura tem exatamente 1 criatura nova no pool de Caçada, Ronda e Desbravar do Local, categoria Comum (ou a aprovada), com o `unlock_level` aprovado.
2. Para todo nível de jogador entre o nível de entrada da Região e a criatura mínima anterior do Local, o pool do Local tem pelo menos 1 criatura elegível e o fallback "menor `unlock_level`" não é usado.
3. Nas Terras do Ocaso, um jogador Nv.1 e outro Nv.2 abrem as Ruínas do Vigia e enfrentam a nova criatura (`unlock_level <= jogador + 2`).
4. Nenhum nome novo repete nome de criatura existente em qualquer pool regional nem no Bestiário v2.1.3.
5. Nenhum valor de HP, ATQ, DEF, AGI, barreira, duração ou chance sai desta proposta; todos vêm da Escala Nova e da revisão do systems-designer.
6. O Posto de Nareth não ganha criatura sem decisão do autor sobre a pergunta 2.
7. Os pools existentes (criaturas, pesos e demais Locais) não mudam, exceto pela inclusão das novas criaturas e pela renormalização dos pesos.
