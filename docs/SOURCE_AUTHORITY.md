# Autoridade das Fontes

**Índice atualizado:** 2027-01-01.

> **Sincronização 2027-01-01 (v1.172, meta aprovada pelo Pedro):** `docs/DECISIONS.md`, seção "v1.172". Reduz o HP e o ATQ dos inimigos do Desbravar solo do Nv. 1 ao 7. Os números vigentes são os do código.

> **Sincronização 2027-01-01 (v1.171, meta aprovada pelo Pedro):** `docs/DECISIONS.md`, seção "v1.171". Substitui na v1.169 o HP e o dano dos monstros, Chefes e Flagelos, e muda o XP para subir do Nv. 1 ao 9. Os números vigentes são os do código.

> **Sincronização 2027-01-01 (começo mais justo e números ×10, aprovada pelo Pedro):** o registro completo é `docs/DECISIONS.md`, seção "v1.169"; os números vigentes são os do código. Substitui, onde houver conflito: (1) a escala de HP, ATQ, DEF, AGI e dano da Escala FINAL v1.0.0 (§2.1, §2.2, §2.4 e §2.5), que passa a valer 10 vezes, com as mesmas proporções; (2) a potência de todas as Artes de dano; (3) Defender, Contra-ataque e o teto de redução; (4) os bônus de raridade, Runa e Encantamento; (5) na perda de XP, a derrota só tira XP do Nv. 5 em diante; (6) as quedas de equipamento do Desbravar até o Nv. 10. "Sem durabilidade" (GDD v1.8.0) continua valendo.

> **Sincronização 2027-01-01 (queda e Local não descoberto, decisão do Pedro):** a derrota no PvE só leva a um Local já descoberto. O Braseiro de Charneca, Bosque ou Ruínas cujo Local não foi descoberto é pulado; sem outro, o personagem volta ao Refúgio. Ajusta a decisão de 2026-12-28 (queda ao Braseiro descoberto mais próximo). Nenhum número mudou.

> **Sincronização 2026-12-28 (Encontros do Desbravar e XP perdido, direção aprovada pelo Pedro, números delegados):** a fonte vigente é `docs/specs/ASTERION_ENCONTROS_DESBRAVAR_v1.0.0.md`. Entram 120 Encontros (20 por Região) no Desbravar solo, com 15% de chance. Substitui: (1) na penalidade de morte PvE v0.2.0, a quantidade perdida, que passa a 10% do XP do nível, e o caso B8; a regra vale em Desbravar, Caçada em Grupo, Masmorra, Flagelo, Ruptura do Véu e Evento Mundial; (2) "o Vigor atual não sobe sozinho" ao subir de nível: agora HP e Vigor ficam cheios.

> **Sincronização 2026-12-28 (Itens, cinto de frascos e Ofícios v0.2.0, aprovada inteira pelo Pedro):** vale `docs/specs/ASTERION_ITENS_CINTO_E_OFICIOS_v0.2.0_PARA_APROVACAO.md` (o nome do arquivo ficou, o conteúdo está aprovado). Programadas as **etapas 1, 2, 3, 4 e 5**: cinto, reposição automática, valores e níveis por Região, frascos em PvP, Nível do item nas telas, misturas, óleos, arremessáveis, Frasco Reforçado, Odre de Vigor, Ofícios até o 30, componentes, venda livre, Runas e Encantamentos do Comum ao Mítico, Runa Dupla e Grande Mistura (custos aprovados em `docs/DECISIONS.md`), passivas dos equipamentos, elevar raridade, Receita Lendária da Região e as Mestrias do Ferreiro, do Curteiro e do Joalheiro. A etapa 5 (bônus dos sets e drops novos) está aprovada, mas **ainda não existe no jogo**: até ser programada, valem as regras atuais. Já substituídos: o limite de 3 consumíveis por luta em Flagelo, Ruptura, Juramento, Expedição, Provações de Classe e encontros comuns; o de 6 por run em Masmorra; a proibição de consumíveis em PvP; a Poção de Cura fixa em 22% (GDD v1.8.0); e a decisão de 2026-12-15 de esconder o Nível do item na recompensa da Masmorra. 1 Poção de Vigor por dia (GDD v1.8.0 §17) agora é só o começo do Odre. Também substituídos, pela etapa 3: níveis de Ofício 10/16/26 (GDD §49), que viram 12/22/28; "item feito com material vinculado sai vinculado" e o vínculo do equipamento de Flagelo fabricado; e o arredondamento de 0,25 com a dobra de Crítico e Penetração em Runas e Encantamentos.

> **Sincronização 2026-12-28 (itens exclusivos das Missões Principais, prêmios das Secundárias e cosméticos, decisões do Pedro):** (1) o fim de cada ato oferece 3 peças do conjunto do chefe (Vigia, Matriarca, Arconte, Matriz, Colosso e Regente, do Ato 1 ao 6): arma, armadura ou joia, Épicas, vinculadas, de nível 10 a 60. Arma e armadura são sempre de um tipo que o personagem sabe usar, sem escudo, e nenhuma cai em outro lugar. Substitui a peça regional do roteiro §11; (2) as 3 peças do ato têm o mesmo efeito, com os números aprovados em `domain/mission_effects.py`, e os efeitos de peças diferentes somam, sem limite; (3) vale daqui em diante: quem já terminou um ato fica com a peça que recebeu; (4) além de XP e Coroas, a 3ª Secundária de cada Região dá 1 equipamento Raro vinculado da Região (nível 10 a 60) e as outras duas dão 1 Poção de Cura da Região; (5) os Títulos, Molduras e Aparências das missões antigas saem agora pelas missões novas (`application/mission_feats.py`).

> **Sincronização 2026-12-27 (Missões Secundárias e novos Contratos, aprovados pelo Pedro):** voltam 18 Missões Secundárias (S1.1 a S6.3, 3 por Região), com conteúdo novo, e entram 36 Contratos de quatro tipos novos (Caça mista, Busca, Caça de Elite e Narrativo). A fonte vigente é `docs/specs/ASTERION_SECUNDARIAS_E_CONTRATOS_BRIEFING_2026-12-27.md`; dentro dele, a seção 5 prevalece, depois a 4. Regras, números, textos e telas estão nos documentos vizinhos com a mesma data (o nome "PROPOSTA" ficou só no arquivo). Substitui: (1) as antigas S1 a S36, que passam a históricas; (2) o sorteio do Quadro de Contratos, que muda todo dia e não repete o Quadro anterior enquanto houver opções; (3) o "8% dos Contratos" só para os tipos novos, que pagam de 8% a 10% conforme a tabela; a Caça por criatura não muda. A luta do contrato Narrativo é a normal da Região, sem inimigo fixo. Chaves: `ASTERION_SIDE_MISSIONS_ENABLED` e `ASTERION_CONTRACT_TYPES_ENABLED`, desligadas por padrão.

> **Sincronização 2026-12-27 (Balanceamento, 9ª fase, delegação do Pedro):** correção das pendências da 8ª fase. O registro completo é `docs/balance/BALANCEAMENTO_GERAL_2026-12-27_FASE9.md`; os números vigentes são os do código. Substitui, onde houver conflito, a 8ª fase e as especificações nestes pontos: (1) Pressão (dano que cresce na luta longa) nos covis dos Atos 5 e 6 e nos Chefes das Masmorras 5 e 12, só nos tamanhos de grupo de `BOSS_PRESSURE`; (2) ATQ do Chefe do covil do Ato 5 com 3 e 4 jogadores e da Masmorra 12 com 4; (3) Arena sem Caminho nos Nv. 6, 7, 8, 11, 13 e 14; (4) o desconto do Arquivo do Véu para no ponto em que fabricar e vender daria lucro. Ritmo de XP, ganho de Coroas, 8% dos Contratos, Poções e preços da 1ª Região não mudam.
>
> **Sincronização 2026-12-27 (Balanceamento, 8ª fase, delegação do Pedro):** correção das pendências da 7ª fase. O registro completo é `docs/balance/BALANCEAMENTO_GERAL_2026-12-27_FASE8.md`; os números vigentes são os do código. Substitui, onde houver conflito, a 7ª fase e as especificações nestes pontos: (1) covis dos Atos 3, 5 e 6; (2) Chefes das Masmorras 2, 5, 9, 10 e 12; (3) Voleio do Atirador contra um só monstro; (4) Arena sem Caminho nos Nv. 9 e 12; (5) preço de equipamento na loja da 1ª Região e taxa das Receitas de Grau I, Comum e Raro. Ritmo de XP, ganho de Coroas, 8% dos Contratos e Poções não mudam.
>
> **Sincronização 2026-12-26 (Balanceamento, 7ª fase, delegação do Pedro):** revisão final dos números de combate. O registro completo é `docs/balance/BALANCEAMENTO_GERAL_2026-12-26_FASE7.md`; os números vigentes são os do código. Substitui, onde houver conflito, a 6ª fase e as especificações nestes pontos: (1) Recuo Instintivo, Cura Prudente e Fluxo Restaurador; (2) Marca da Morte, Fixar Alvo e Voleio; (3) Chefes das Masmorras com 4 jogadores e das Masmorras 3, 6 e 7; (4) números de nascimento do Escudo de Flagelo; (5) todas as tabelas de PvP (Arena, Guildas e PvPvE). Ritmo de XP, 8% dos Contratos e Poções não mudam.
>
> **Sincronização 2026-12-25 (Balanceamento, 6ª fase, delegação do Pedro):** o autor deu liberdade para mudar números e mecânicas de combate. O registro completo, com o antes e o depois, é `docs/balance/BALANCEAMENTO_GERAL_2026-12-25_FASE6.md`; os números vigentes são os do código (`domain/balance.py`, `talents.py`, `class_trials.py`, `path_arts.py`, `combat_math.py`). Substitui, onde houver conflito, o GDD e as especificações nestes pontos: (1) as dificuldades **Fraturada e Ruptura das Masmorras não existem mais** (o evento Ruptura do Véu continua); (2) AGI também altera um pouco o golpe de monstro em jogador; (3) passivas das cinco Raças; (4) 19 Talentos e 7 Artes; (5) Antídoto e Purificação também curam 10% do HP Máximo; (6) na Ruptura do Véu, quem está abaixo do Nv. 30 luta amparado; (7) fator próprio de HP e ATQ em cada Encontro da Crônica I. Ritmo de XP e Contratos não mudam.

> **Sincronização 2026-12-25 (queda de Poção de Cura, decisão do autor):** a chance por criatura derrotada dobra: Comum **10%**, Incomum **16%**, Elite **50%**, Chefe **100%** (`domain/balance.py::POTION_DROP_CHANCE`). Substitui os valores de `ASTERION_ESCALA_NOVA_v1.0.0_FINAL.md` §2.10 e do CA22. O limite de 5 Poções por dia, o preço e a regra de Vigor não mudam.

> **Sincronização 2026-12-25 (Trilha da Crônica):** por decisão do autor: (1) o Passe da Crônica passa a se chamar **Trilha Premium**, a R$ 14,90, e pode ser vendido mesmo antes de a Crônica ter data (o direito espera o Dia 1; a venda após o encerramento continua bloqueada, GDD §5.2); (2) os **materiais de cada Marco são fixos**, da Região 1 à 6 conforme o Marco avança, e não dependem de onde o personagem está (`domain/chronicle.py::FREE_TRACK`); as quantidades não mudam. As Coroas da Trilha seguem a Escala FINAL v1.0.0 §2.12 (`ceil(÷10)`, total 500).

> **Sincronização 2026-12-24 (História principal em 6 atos, decisão do Pedro):** as Missões Principais voltam com conteúdo novo, uma campanha de 6 atos (um por Região, 3 missões cada). Fontes vigentes, todas aprovadas: roteiro `docs/specs/ASTERION_HISTORIA_6_ATOS_ROTEIRO_PROPOSTA_2026-12-23.md`, moldes de tela `docs/MOLDES_HISTORIA_6_ATOS.md` e telas do Ato 1 com a tabela de XP e Coroas dos 6 atos `docs/specs/ASTERION_HISTORIA_ATO_1_TELAS_PROPOSTA_2026-12-24.md` (o nome "PROPOSTA" ficou só no arquivo). Esta campanha **substitui P1 a P36** das Fontes Regionais, que seguem suspensas e passam a históricas quanto a missões, roteiro e recompensas; S1 a S36 continuam suspensas. Overrides: (1) **recompensa** de XP e Coroas pela tabela das telas do Ato 1; a missão do chefe paga 90% de `XP(n)`, e não os 8% de Missão Coop da Escala v1.0.0 §2.7; não há materiais básicos de missão; (2) **item** de cada ato: 1 escolha entre 3 (arma, armadura e acessório ou artefato), sempre Épico e vinculado, inclusive no Ato 6; (3) **covil**: lugar da história, achado no Desbravar (50%) e com botão fixo depois, solo ou em grupo de até 4; não reabre Locais antigos nem cria viagem; (4) **cena da missão principal** no Desbravar: 25% por exploração, garantida na 8ª; (5) **escolha de cena** pode levar ou não a uma luta normal da Região, o que revê só neste ponto o Sistema de Ação × Consequência v1.0.0; escolha continua sem mudar XP, Coroas, item ou força de inimigo, é gravada uma vez e é pessoal em grupo; (6) a viagem segue livre e a história é linear: a missão espera na Região do ato; (7) **nenhuma missão da história tem nível mínimo** (decisão do Pedro, 2026-12-24): quem chegar fraco ao chefe pode perder ou chamar aliados. **Lore acrescentada à Bíblia v4.0.8 e à Lore Bible v1.2**, sem revogar nada: as seis placas, a Última Ordem, a tentativa de repetir a Convergência, os lugares Marco Fundo e Três Poços, e os personagens Ansel Tarn, Tessa Marn, Orsk Dhal, Brisa Kol, Edda Roan, Hald Brun e Mirela Tav (com os menores Joel, Brann, Ilse, Ruta e Miro). Emojis: 📕 principal, 📗 secundária, 📜 contrato. **Ato 2 (Vales dos Enforcados):** telas aprovadas pelo Pedro em 2026-12-25, em `docs/specs/ASTERION_HISTORIA_ATO_2_TELAS_PROPOSTA_2026-12-25.md`, que também guarda as decisões do ato. Override da Fonte Vales v1.0.6 §14, só no covil da história: a Matriarca das Raízes tem 2 fases (virada com 50% da vida), cada Conexão Radicular reduz 8% do dano e tem 10 de vida; peças exclusivas do chefe ficam para auditoria futura. Código: os Atos 1 e 2 estão programados (ligados por `ASTERION_STORY_ENABLED`; o Ato 1 está ativo no beta desde 2026-12-25). Os Atos 3 a 6 só têm roteiro.

> **Sincronização 2026-12-25 (Consumíveis e Masmorra, decisões do Pedro):** valem as decisões de 2026-12-25 em `docs/DECISIONS.md`: Dissipador em Grau II (Vales) e Preparado de Resguardo em Grau III (Nareth), no lugar dos Graus mínimos III e IV dos documentos regionais; Masmorra sem Lendário próprio.
>
> **Sincronização 2026-12-23 (Itens por origem v0.2.0, decisões do Pedro):** valem as partes 1 a 6 de `docs/specs/ASTERION_ITENS_POR_ORIGEM_v0.2.0.md`: nome curto de equipamento, também nos itens já gravados; origem dentro da descrição; Desbravar com todos os itens da região; peça exclusiva de missão principal só por escolha, nunca por drop; lojas da Guilda (Insígnias) e da Arena (Marcas); conjunto do Véu; um Lendário por masmorra. Os números das lojas e do Véu e os efeitos dos Lendários esperam o balanceamento: sem eles, as lojas ficam fechadas. A parte 7 é pendência e não autoriza implementação.

> **Sincronização 2026-12-16 (Desbravar v1.20, decisão do Pedro):** (1) no Refúgio, o botão `Desbravar` **não abre menu de Locais**: um clique sorteia o Local (Estrada, Charneca, Bosque ou Ruínas, 25% cada, sem nível mínimo) e já gera o evento (decisões de 2026-12-02 e 2026-12-03; substitui a descrição do menu Desbravar com os cinco Locais da sincronização de 2026-11-26). (2) Foram removidos da tabela os eventos sem recompensa Sinais da Margem (Estrada) e Marcas de Patrulha (Ruínas). (3) A Masmorra achada pelo sorteio do Desbravar passa a dar o mesmo XP do evento do Local (Cripta do Ocaso: Nv.4 de referência; Galerias do Vigia: Nv.9; 8% do XP do nível, uma vez). (4) Telas: `📖 Códice Atualizado` em monoespaçado (sem negrito), Derrota sem linha de dano, HP sem o rótulo "HP", descoberta mostrada como `🗝️ Nome` (sem a palavra Descoberta), sem local e nível na tela da Masmorra. Nenhum outro número de jogo foi criado.

> **Sincronização 2026-12-24 (Contratos Regionais: telas e nível):** por decisão do autor (2026-12-24), o Quadro **não tem mais nível mínimo**: abre para qualquer personagem que esteja na Região. A recompensa de quem está abaixo da faixa usa o nível mínimo da Região, regra que já existia no cálculo. O botão Abandonar abandona direto, sem tela de confirmação. As telas seguem o molde do autor (`docs/auditoria_visual/MOLDES_CONTRATOS.md`). Números de alvo, limite diário, Rastro e recompensa não mudam.

> **Sincronização 2026-12-23 (Contratos Regionais: caça por criatura):** por decisão do autor (2026-12-23), cada contrato passa a pedir **uma criatura específica** da região (3 comuns ou 2 incomuns), conforme `docs/specs/ASTERION_CONTRATOS_CRIATURAS_PROPOSTA_2026-12-23.md` (aprovada). Com contrato ativo, 50% das lutas do Desbravar trazem a criatura dele (Rastro). Recompensa: 8% do XP do nível (mínimo 23) e 0,75 × C(n) Coroas, com o nível limitado ao máximo da região. Nas Terras do Ocaso quem entrega os contratos é o NPC Oren; nas outras regiões, o quadro da vila. **Substitui** o alvo "3 criaturas da região" e os valores de recompensa das sincronizações de 2026-12-09 e 2026-12-10; o restante (3 aceites por dia, corte das 06h, sem Material) continua valendo.

> **Sincronização 2026-12-09 (Contratos Regionais — caça diária, direção do autor):** por decisão do autor (2026-12-09), os Contratos Regionais deixam de ser os 36 contratos fixos de Caça/Coleta/Entrega/Investigação do fechamento v1.0.0 e passam a ser **contratos diários de caça por região**, estilo "contrato de The Witcher": cada contrato pede 3 criaturas da região do pool; cada criatura derrotada numa Caçada Manual Solo conta; cada região tem seu pool de contratos, e o personagem aceita no máximo 3 por dia no total; quadro só da região; expiração no corte das 06h no fuso America/Sao_Paulo (mesma regra de consumíveis); recompensa paga na conclusão, só XP e Coroas (sem Material); contratos antigos cancelados sem penalidade. A spec vigente desta direção é `docs/specs/ASTERION_CONTRATOS_CACA_DIARIA_PROPOSTA_2026-12-09.md`, com status "direção aprovada"; **números fechados em 2026-12-09** a pedido do autor: 3 criaturas por contrato; XP e Coroas por região iguais aos da Caça da v1.0.0 (`domain/contracts_config.py`); 3 aceites por dia no total; sem Material. Ainda a revisar pelo systems-designer: compatibilidade econômica dos valores com contratos repetíveis. Substitui o fechamento `ASTERION_CONTRATOS_REGIONAIS_DECISOES_FECHADAS_v1_0_0.md` nos pontos acima. Coleta, Entrega e Investigação saem do fluxo diário; contratos temáticos futuros (incluindo Investigação adaptada ao Telegram) ficam para spec própria. Nenhum outro número de jogo foi criado.

> **Índice geral único:** `SOURCE_AUTHORITY.md` é o registro de governança que seleciona as versões autoritativas por escopo. Patches de sincronização são artefatos operacionais e não constituem uma segunda autoridade. Em conflito com índices/patches anteriores, este arquivo prevalece quanto à seleção de versões, sem alterar o conteúdo interno das Fontes.

> **Sincronização 2026-12-09 (Contratos Regionais — caça diária, direção do autor):** por decisão do autor (2026-12-09), os Contratos Regionais deixam de ser os 36 contratos fixos de Caça/Coleta/Entrega/Investigação do fechamento v1.0.0 e passam a ser **contratos diários de caça por região**, estilo "contrato de The Witcher": cada contrato pede 3 criaturas da região do pool; cada criatura derrotada numa Caçada Manual Solo conta; cada região tem seu pool de contratos, e o personagem aceita no máximo 3 por dia no total; quadro só da região; expiração no corte das 06h no fuso America/Sao_Paulo (mesma regra de consumíveis); recompensa paga na conclusão, só XP e Coroas (sem Material); contratos antigos cancelados sem penalidade. A spec vigente desta direção é `docs/specs/ASTERION_CONTRATOS_CACA_DIARIA_PROPOSTA_2026-12-09.md`, com status "direção aprovada"; **números fechados em 2026-12-09** a pedido do autor: 3 criaturas por contrato; XP e Coroas por região iguais aos da Caça da v1.0.0 (`domain/contracts_config.py`); 3 aceites por dia no total; sem Material. Ainda a revisar pelo systems-designer: compatibilidade econômica dos valores com contratos repetíveis. Substitui o fechamento `ASTERION_CONTRATOS_REGIONAIS_DECISOES_FECHADAS_v1_0_0.md` nos pontos acima. Coleta, Entrega e Investigação saem do fluxo diário; contratos temáticos futuros (incluindo Investigação adaptada ao Telegram) ficam para spec própria. Nenhum outro número de jogo foi criado.

> **Sincronização 2026-12-10 (Contratos Regionais: Q8 de XP da Caça):** por delegação do autor aos agentes, a base de referência é `level_xp` e `crowns_per_level` no nível mínimo da faixa (`docs/CONTRATOS_REGIONAIS_CONFLITOS.md`), com faixa 20–30%. O XP da Caça de R1, R2 e R3 sobe de 19, 49 e 82 para **24, 54 e 84** (20% cada). Coroas e R4 a R6 não mudam. Esta sincronização **substitui** a regra "XP e Coroas iguais aos da Caça da v1.0.0" nos pontos de XP de R1 a R3; o restante continua valendo.
>
> **Sincronização 2026-12-10 (Contratos Regionais: perfil de recompensa e escopo do Diário):** os valores do parágrafo anterior ficam **superados**. O perfil de recompensa do contrato passa a ser 30% (XP) e 25% (Coroas) da base A (`level_xp` e `crowns_per_level` no nível mínimo da faixa), arredondando para cima: XP R1 a R6 = 7, 7, 8, 8, 8, 8; Coroas R1 a R6 = 2, 2, 3, 4, 4, 5 (`domain/contracts_config.py`, `REWARD_PROFILES`). Além disso, o Diário (`docs/specs/ASTERION_CONTRATOS_CACA_DIARIA_PROPOSTA_2026-12-09.md`) **substitui** o fechamento v1.0.0 (`docs/specs/ASTERION_CONTRATOS_REGIONAIS_DECISOES_FECHADAS_v1_0_0.md`) no §7 (recompensa de Material de Coleta e Caça: não há Material) e no §9 (3 aceites por dia no total, sem limite de contratos ativos simultâneos). Os pontos que o Diário não trata continuam valendo.
>
> **Sincronização 2026-12-09 (Contratos Regionais: caça diária):** por decisão do autor, os Contratos Regionais passam a ser de **Caça diária**, conforme `docs/specs/ASTERION_CONTRATOS_CACA_DIARIA_PROPOSTA_2026-12-09.md` (direção aprovada e implementada em 2026-12-09). Ela substitui o fechamento v1.0.0 (`docs/specs/ASTERION_CONTRATOS_REGIONAIS_DECISOES_FECHADAS_v1_0_0.md`) nos pontos que trata, entre eles o **teto de 3 contratos por dia no total, independente de região** (decisão do autor, 2026-12-09) e 3 criaturas por contrato. O teto diário **não** é contrário à fonte: a v1.0.0 proibia limite diário extra, e essa proibição foi substituída. Pendências registradas na própria proposta: revisão econômica pelo `systems-designer` e textos pelo roteirista. Os pontos que a proposta não trata continuam valendo.

> **Sincronização 2026-12-09 (Recursos de Classe e Passivas, Brecha do Errante):** por decisão do autor, a **Brecha** (Opção A do Errante, Urdidura, menu 📜 Passivas, ordem dos botões do Personagem, Brecha no combate e a regra de ordem das linhas) **substitui o GDD v1.6.0 §56.3 e §56.8**, conforme `docs/specs/ASTERION_SPEC_RECURSOS_DE_CLASSE_E_MENU_PASSIVAS_v0.2.0_PARA_APROVACAO.md`. Aprovados pelo autor em 2026-12-09 (`docs/DECISIONS.md`, D-PEND-01 a D-PEND-03): as 6 descrições por Legado atual (4.5), as telas das Marcas de Legado (4.6) e o Caminho liberado no **Nível 10**. Nenhum outro número de jogo foi criado.

> **Sincronização 2026-12-05 (Baseline Numérica v2.0 — escala Nv.1→60 e penalidade de morte em PvE):** por decisão do autor (2026-12-04 e 2026-12-05), a **Baseline Numérica v2.0** passa a ser formada por dois documentos: (1) `docs/balance/ASTERION_ESCALA_NOVA_v1.0.0_FINAL.md` (curva `G(n)=16^((n−60)/59)`, atributos, criaturas, equipamento, DEF, XP, Coroas, custos, Poção, nível das criaturas, arredondamento por ceil, plano de migration) e (2) `docs/specs/ASTERION_SPEC_PENALIDADE_MORTE_PVE_v0.2.0_FINAL.md` (XP Caído, recuperação no mesmo lugar, Flagelo incluído, ação Fugir). Eles **substituem a Baseline Numérica v1.0** (GDD v1.7.1 §49) e as regras de arredondamento `round_half_up`/`round_10`/`floor` (§49.0, §9.2 e a formalização da v1.4.9) onde houver conflito; percentuais, fatores e regras que esses documentos não citam continuam valendo. Também substituem, só nos **valores em Coroas**, as Sincronizações de 2026-12-01 (Armaduras 500/1.000/4.000/10.000 → 50/100/400/1.000), 2026-11-13 (Proficiências de Arma 1.000–20.000 → 100/250/500/750/1.000), 2026-11-14 (Classes de Armadura) e o bloco Legado I–V (10.000/20.000/40.000/80.000 → 125/250/500/1.000; respec de Marcas 5.000 → 500); o custo de fundar Guilda deixa de estar pendente e fica 500. O **override TDO item 7** (nível do inimigo = `max_enemy_level`) fica **revogado** (ver o próprio item). Ficam **superados** e permanecem só como histórico: `docs/balance/ASTERION_AUDITORIA_ESCALA_NV1_60_v0.1.0_PARA_APROVACAO.md`, `docs/balance/ASTERION_ESCALA_NOVA_v0.2.0_PARA_APROVACAO.md`, `docs/balance/ASTERION_ESCALA_PENDENCIAS_APROVACAO_2026-12-05.md` e `docs/specs/ASTERION_SPEC_PENALIDADE_MORTE_PVE_v0.1.0_PARA_APROVACAO.md`. A consolidação textual foi feita no **GDD Estrutural v1.8.0** (`ASTERION_GDD_Estrutural_v1.8.0_Fonte_Mestra.md`: cabeçalho, §1, §9.2, §18.3, §19.1 e §49), aprovada pelo autor em 2026-12-05. O código continua na Baseline v1.0 até a implementação, que deve gravar o ruleset novo `baseline-2.0`.

> **Sincronização 2026-12-26 (Arma inicial):** por decisão do autor, a arma do kit inicial é a peça das Terras do Ocaso da forma da Classe (ex.: Espada do Ocaso), e não mais o modelo base. Vale para personagens novos.

> **Sincronização 2026-12-01 (Kit inicial de Classe e gate de nível das Proficiências de Armadura):** por decisão do autor, o **kit inicial de equipamentos** passa a ser o seguinte, e **revoga** a concessão "só a arma (sem armaduras)" de 2026-11-13 e o item "kits de Origem" revogado pela v1.7.1 §24.7 — este registro é o override autoral. Cada personagem recebe, na criação, **equipados** e **Vinculados ao Adquirir** (não vendáveis): (1) a arma da Classe, como já vale (Sentinela Espada, Errante Adaga, Vigia Arco, Tecelão Cajado, Oráculo Orbe, Luminar Cetro); (2) **armadura completa de 4 peças** (Cabeça, Torso, Mãos e Pés) da classe de armadura: Sentinela **Pesada**; Errante e Vigia **Leve**; Tecelão e Oráculo **Vestes**; Luminar **Média**; as peças são as da Região 1 (Terras do Ocaso) da classe correspondente, Comum, `+0`, Grau I; (3) **sem Secundária**; (4) **Acessório e Artefato vazios**; (5) **3 Poções de Cura** (`consumable.heal`) no Inventário, iguais para todas as Classes. A concessão ocorre uma única vez, na criação, e Legado não a repete. Também fica **removido o gate de nível** das Proficiências de Armadura (Leve, Média e Pesada deixam de exigir Nv. 10, 20 e 30); **o custo em Coroas permanece** (1.000, 4.000 e 10.000). Cada Classe recebe **de graça a Proficiência de Armadura da classe de armadura do seu kit** (Sentinela Pesada; Errante, Vigia Leve; Luminar Média; Tecelão e Oráculo Veste). **Veste é inicial só para Tecelão e Oráculo.** Sentinela, Errante e Luminar **aprendem Veste no Treinador por 500 Coroas** (custo escolhido pelo assistente a pedido do autor, sujeito à revisão do autor; sem gate de nível). Para personagens já criados como Sentinela, Errante ou Luminar, a Veste implícita deixa de valer; peças de Veste já equipadas continuam equipadas. Nenhum outro número de jogo foi criado. Registro em código: `src/asterion/application/creation.py::seed_starting_loadout`, `src/asterion/domain/armor_proficiency.py` e `src/asterion/domain/consumables.py`.

> **Sincronização 2026-10-17:** este índice registra Fonte Mestra v1.6.0, Terras do Ocaso v1.0.17 FINAL (adotada em 2026-11-12), Vales dos Enforcados v1.0.6 FINAL, Planícies de Nareth v1.0.2 FINAL, Várzeas Carmesins v1.0.3 FINAL, Altos Cinéreos v1.0.1 FINAL, Lore v1.2, Visual/UI de 2026-10-13 e anatomia racial v2.0. Notas históricas mais abaixo podem citar versões anteriores apenas como registro; não reativam autoridade superada.

> **Sincronização 2026-10-18:** Confins do Véu v1.0.0 FINAL (`FINAL_APPROVED`, conteúdo regional C aprovado) está registrado na Região 6. O Contrato Global de Weapon Metadata v1.0.0 FINAL permanece íntegro e vigente, SHA-256 `c283b398949dc0a864d98b9e0e9031080a50b937db6932ffcde7d46e600aa740`. O GDD v1.7.1 é a Fonte Mestra para sistemas globais; a Bíblia Canônica Consolidada v4.0.7 (`ASTERION_BIBLIA_CANONICA_v4_0_7.md`) rege Lore, identidades e limites; a Fonte Regional rege o conteúdo fechado da Região 6. **HANDOFF À ENGENHARIA AUTORIZADO** após esta sincronização; isto não declara P31 implementada.

> **Sincronização 2026-11-11:** a Bíblia Canônica Consolidada de Mundo, Raças, NPCs e Regiões **v4.0.7** (`ASTERION_BIBLIA_CANONICA_v4_0_7.md`, SHA-256 `011ad3fb0ab2f2e940baca5cbe11ee89460353ee9709693005dcc26c398a431d`) passa a reger Lore, identidades, NPCs e limites, por decisão do autor. Substitui a v3.0 FINAL e, por sucessão, a v3.2 e a v3.3. O arquivo v3.0 permanece no repositório só como registro histórico. Nenhuma regra mecânica muda; o GDD v1.7.1 segue superior para sistemas.
> **Sincronização 2026-12-02 (Thorin, Mestre dos Ofícios):** por decisão do autor, a **Bíblia Canônica Consolidada v4.0.8** (`ASTERION_BIBLIA_CANONICA_v4_0_8.md`) passa a reger NPCs e substitui a v4.0.7 exclusivamente para o dossiê **Torren Vhal → Thorin Vhal**, Mestre dos Ofícios do Refúgio, com o mesmo visual (asset `torren_vhal`). O Edran e o Corvin não têm dossiê canônico e saem das telas do Refúgio. O fluxo de Ofícios segue `docs/specs/ASTERION_FLUXO_COMPLETO_OFICIOS_THORIN.md`. Nenhuma regra mecânica muda.

> **Sincronização 2026-11-12:** a especificação **Ação × Consequência Narrativa v1.0.0** (`docs/specs/ASTERION_SISTEMA_ACAO_CONSEQUENCIA_NARRATIVA_v1_0_0.md`) passa a reger a camada de escolha/memória das 72 Missões, por decisão do autor. Ela **sobrescreve explicitamente o GDD v1.6.0 §51.3/§55.1** quanto ao Coop: Principais e Secundárias são Solo em progresso, objetivos, escolhas e estado narrativo; só encontros de Chefe aceitam Grupo 1–4. Esta divergência deve entrar na próxima revisão do GDD. Nenhum número de jogo muda.

> **Sincronização 2026-11-13:** a Fonte Mestra passa a ser o **GDD Estrutural v1.7.0** (`ASTERION_GDD_Estrutural_v1.7.0_Fonte_Mestra.md`) e o Contrato Global de Weapon Metadata passa a ser a **v1.1.0 FINAL** (`ASTERION_CONTRATO_GLOBAL_WEAPON_METADATA_v1.1.0_FINAL.md`), por decisão do autor. Entram: Proficiências de Equipamento e Treinamento, categorias de proteção corporal (Vestes, Leve, Média, Pesada), Escudo não-arma, kits de Equipamentos de Origem, núcleos corporais por categoria e núcleo de Escudo (revogando o total fixo HP305/ATQ56/DEF33/AGI16), pesos de Saque v0.4 e a cobertura de Confins do Véu no mapeamento de armas (27 armas). **Não entram** IDs de template, receitas, vínculos nem elegibilidade individual de Saque da Fase 2E: continuam candidatos e não canônicos até a conciliação com o snapshot de release. Importação, migration, flag, merge e deploy da Fase 2E continuam NO-GO. A divergência de Coop de Missão de 2026-11-12 continua registrada neste índice e ainda não foi incorporada ao texto do GDD. As versões v1.6.0 e v1.0.0 permanecem no repositório como registro histórico.

> **Sincronização 2026-11-13 (Proficiências de Armas):** por decisão do autor, a **Especificação Final de Proficiências de Armas, Catálogo de Armas e Regras de Equipamento v1.0.0** (`docs/specs/ASTERION_ESPECIFICACAO_FINAL_PROFICIENCIAS_EQUIPAMENTO_v1_0_0.md`) substitui o sistema de Proficiências da v1.7.0. A Fonte Mestra passa a ser o **GDD Estrutural v1.7.1** (`ASTERION_GDD_Estrutural_v1.7.1_Fonte_Mestra.md`) e o Contrato Global de Weapon Metadata passa a ser a **v1.1.1 FINAL** (`ASTERION_CONTRATO_GLOBAL_WEAPON_METADATA_v1.1.1_FINAL.md`; superada pela v1.1.2 FINAL e esta pela v1.2.0 FINAL em 2026-12-07). Ficam **revogados**: categorias de proteção corporal (Vestes, Leve, Média, Pesada) e seus núcleos **[SUPERADO neste ponto em 2026-12-07 pelo contrato v1.2.0 §16 e pela Especificação de Classes de Armadura v1.0.0: as quatro categorias valem]**, Proficiências naturais múltiplas, Treinamento em etapas I–IV e kits de Origem de 34 templates; volta o núcleo corporal por slot (Conjunto HP305/ATQ56/DEF33/AGI16). Entram: 8 famílias + Escudo, catálogo final de 19 armas + Escudo, matriz por Classe, 1 Proficiência inicial, Treinador de Armas no Refúgio do Ocaso (1.000 a 20.000 Coroas, Nível 10 a 50, sem teto) e arma inicial Comum +0 Grau I. O núcleo de Escudo e os pesos de Saque v0.4 não mudam. As versões v1.7.0 e v1.1.0 permanecem no repositório como registro histórico.
> **Sincronização 2026-11-14:** o autor adotou **Terras do Ocaso v1.0.18 FINAL** como Fonte Regional vigente da Região 1 (a v1.0.17 FINAL passa a histórica) e registrou o **Override regional** da Fonte Mestra descrito na seção "Override regional — Terras do Ocaso v1.0.18", logo após a Região 1. A Fonte Visual/UI recebeu a seção 66 (mapa, Explorar e Câmara do Poente). A `ASTERION_CONTEUDO_TERRAS_DO_OCASO_v1.0.18_PROPOSTA.md` está superada pela FINAL e não tem autoridade. O GDD v1.7.1 continua superior fora dos 9 itens do override; ele deve incorporá-los na próxima revisão.

> **Sincronização 2026-11-16:** por decisão do autor, a **Consolidação de Visual & UI v1.6.2** (`ASTERION_UI_DECISOES_2026-11-16_FINAL_SYNC_v1.6.2_TDO_v1.0.18_VALES_v1.0.6.md`) passa a ser a Fonte Visual/UI vigente, substituindo a v1.6.1. A seção 66.1 define o Refúgio do Ocaso como tela principal nas Terras do Ocaso, incorpora os atalhos globais aprovados, preserva a abertura no Local atual e direciona os retornos regionais ao Refúgio. Campanha/Aventura permanecem nas demais regiões. Esta revisão não altera regras mecânicas nem conteúdo regional.

> **Sincronização 2026-11-19 (autoridade vigente):** a Fonte Mestra vigente é o **GDD Estrutural v1.7.1**; a Fonte Visual/UI vigente é a **Consolidação de Visual & UI v1.6.2**; a Fonte Regional vigente da Região 1 é **Terras do Ocaso v1.0.18 FINAL**. A **Especificação de Classes de Armadura v1.0.0** (`docs/specs/ASTERION_ESPECIFICACAO_CLASSES_DE_ARMADURA_v1_0_0.md`) é **exceção canônica, por decisão autoral**, ao GDD v1.7.1: mantém as categorias de proteção corporal Vestes, Leve, Média e Pesada, com Proficiências de Armadura e camada de Esquiva/Bloqueio. Essa exceção revoga, só nesse ponto, a revogação de 2026-11-13 descrita acima; o restante do GDD v1.7.1 permanece como está.

> **Sincronização 2026-11-25 (Receitas regionais nos Ofícios):** por decisão do autor, a **Especificação de Receitas Regionais nos Ofícios v1.0.0** (`docs/specs/ASTERION_ESPECIFICACAO_RECEITAS_REGIONAIS_OFICIOS_v1_0_0.md`) define quais Ofícios fabricam os 42 itens por região do catálogo de `domain/regional_equipment.py` (756 receitas: Comum, Raro e Épico). Os custos seguem o GDD v1.7.1 §49.11, sem número novo. Override regional: a regra de Confins do Véu v1.0.0 §19 Regra A ("sem armadura leve/média/pesada mecânica") fica superada pela exceção de Classes de Armadura, e Confins fabrica as 4 classes. A Fase 2E (pacote v1.9.x) foi encerrada como superada em 2026-11-25 e não tem autoridade (`docs/audits/ASTERION_AUDITORIA_FASE2E_v1.9.1_VS_MAIN_2026-11-25.md`).

> **Sincronização 2026-11-26 (Desbravar, Locais descobertos e telas do Refúgio):** por decisão do autor de 2026-11-26, a Fonte Visual/UI vigente passa a ser a **Consolidação de Visual & UI v1.6.3** (`ASTERION_UI_DECISOES_2026-11-26_FINAL_SYNC_v1.6.3_TDO_v1.0.19_VALES_v1.0.6.md`) e a Fonte Regional vigente da Região 1 passa a ser **Terras do Ocaso v1.0.19 FINAL** (`ASTERION_CONTEUDO_TERRAS_DO_OCASO_v1.0.19_FINAL.md`). A v1.6.2 e a v1.0.18 FINAL passam a históricas; o conteúdo delas não foi alterado. Decisões: (1) no Menu Principal, `⛰️ Desbravar` substitui `🧭 Explorar`; Refúgio, Caçadas, Masmorras e Forja saem do Menu Principal; a Forja fica dentro do Mercado; (2) o menu Desbravar reúne Masmorras, Refúgio do Ocaso e os cinco Locais; tocar num Local leva o personagem até ele pelo hub (custo 0) e gera o evento do Local pelo Desbravar canônico; a Câmara do Poente é clicável e ainda não tem evento; (3) todos os Locais das Terras do Ocaso nascem descobertos (fim do Prólogo; personagens existentes pela migration 0062), sem XP, e o XP de descoberta de Local por Explorar deixa de existir; (4) Vínculos (amizades, pedidos, bloqueios, Recentes, busca) sai da interface; Grupo continua independente; (5) HUD do Refúgio com ordem fechada, Título persistido `Caminhante das Cinzas` (migration 0061) e estado de Patrono; valores `a/b` sem espaços; telas do Prólogo fechadas. (6) meta de Exploração das Terras do Ocaso sem o XP de descoberta: `5.560 + 1.489 = 7.049 XP` = `7,21%` de `97.800 XP`, dentro da meta de 7–9%, sem compensação (item 5 do override; TDO v1.0.19 §33.10); (7) Prólogo: a Vitória concede 320 XP e 3 Coroas, e a bolsa dos destroços concede 18 Coroas e 1 Resíduo do Ocaso, uma vez por personagem (TDO v1.0.19 §1.1; antes, 0 Coroas e nenhum Material); (8) ícone da Câmara do Poente `🕯️` em todas as telas; título do menu Desbravar `⛰️ Desbravar`. **Pendente:** evento próprio da Câmara do Poente no menu Desbravar (TDO v1.0.19 §33.15, L16). Os números de (6) e (7) foram definidos pelo autor; nenhum outro número de jogo foi criado.

> **Sincronização 2026-11-27 (Correções oficiais de Tutorial e HUD):** por decisão do autor de 2026-11-27, (1) o combate do Prólogo deixa de liberar Atacar, Defender e a Primeira Arte um por um: as três ações ficam disponíveis desde o turno 1 (revoga a trava pedagógica e o gatilho "Arte só depois de Atacar e Defender"; a sequência de respostas do Cão Cinéreo não foi alterada; registro em código: `domain/combat.py::allowed_actions`); (2) sem Patrono ativo, a HUD não mostra linha de Patrono (nem convite nem "Ainda não é"); (3) identidade com nível e Legado em monos separados; (4) combate do Prólogo sem título; (5) textos impessoais de Nome, Gênero e Raça na criação. Nenhum número de jogo foi criado.

> **Sincronização 2026-11-30 (Masmorras v1.0):** por decisão do autor, o documento **Masmorras — Visual e Decisões v1.0** (`ASTERION_MASMORRAS_VISUAL_E_DECISOES_v1.0.md`) substitui as seções §38.1, §38.2, §38.3 e §38.5 da Consolidação de Visual & UI (seção 38, presente na v1.6.1 e mantida na v1.6.3 vigente). A §38.4 (elegibilidade preventiva, `Grupo · x/4`, HP/Vigor no lobby) e a §38.6 continuam valendo. Decisões complementares do autor (2026-11-30): (1) entrada com Vigor insuficiente ou zero segue a regra geral de Vigor (XP ×0,5, Coroas ×0,5, chance de materiais e drops ×0,5), por decisão do autor ao juntar com a regra nova de Vigor (2026-11-30); custo de entrada 1 Vigor, consumido na entrada e nunca reembolsado (abandono, derrota ou expiração); (2) o botão `🧭 Explorar` mostrado na §6 do documento foi **removido** por decisão do autor: Entrada e Progressão têm só `⚔️ Avançar`; (3) a migration só adiciona `dungeon_run_members.vigor_short`; `vigor_reserved`/`vigor_refunded` ficam no banco sem uso. Plano técnico: `docs/PLANO_MASMORRAS_v1.0.md`.

> **Sincronização 2026-11-26 (UI/UX fechada da etapa e duas mudanças de regra):** por decisão do autor de 2026-11-26, o documento de decisões consolidadas de UX, visual e implementação desta data rege a apresentação das telas de Menu Principal, Aventura, HUD, Personagem, Arena, Mercado, Guilda, Eventos, Benefícios, Apoiar Asterion, Configurações, Ajuda e Conta. Duas decisões mudam regra mecânica e passam a valer sobre o GDD v1.7.1: (1) **Batalha de Guildas sem requisito de nível** — revoga "A Batalha de Guildas/GvG exige Nv.30 atual" (GDD §15); nenhum novo nível mínimo foi criado (registro em código: `domain/guild_battle.py`, `application/guild_battle.py`); (2) **Dissolução imediata da Guilda** — revoga o período de segurança/cancelamento de 72h (GDD §30.3 e §49.18 "Dissolução: 72h"): só o Líder dissolve, e só quando é o único membro; a dissolução é imediata e definitiva, encerra Tesouraria e Obras (perda registrada) e não tem estado "marcada", contagem nem cancelamento. Batalha de Guildas, Juramento ou Expedição em andamento continuam impedindo o encerramento (GDD §30.3, ponto não tratado pela decisão). Pedidos de dissolução de 72h já gravados antes desta data seguem finalizando pela manutenção existente (registro em código: `application/guilds.py::dissolve`). Também entra o **Símbolo da Guilda** (lista controlada de 20 emojis escolhida na fundação; migration 0063), que é só apresentação. Ficam **pendentes** e não implementados: tela de Guilda fundada, custo de fundação de Guilda e Nome de Guilda com espaços (o GDD §30 exige 3–16 letras sem espaços; a decisão de UX aceita espaços — conflito aguardando o autor). Nenhum outro número de jogo foi criado.

> **Sincronização 2026-11-27 (Especificações consolidadas de Personagem):** por decisão do autor, as **Especificações Consolidadas de Inventário, Equipamentos, Materiais, Artes, Doutrinas, História, Cosméticos e Feitos** (`docs/specs/ASTERION_ESPECIFICACOES_CONSOLIDADAS_COMPLETAS_2026-11-26.md`) regem a apresentação, os textos e a navegação dessas telas. Uma decisão muda regra: (1) **Armazém sem Braseiro** — o acesso ao Armazém não exige Braseiro permanente descoberto nem estar num Braseiro; o gate fica revogado e não deve voltar (registro em código: `application/warehouse.py::_warehouse_access`). Decisões do autor de 2026-11-27 para conflitos da especificação: (2) **Feitos** mostram as 5 categorias da especificação (Exploração, Combate, Guilda, Arena = PvP, Eventos) e também as demais do GDD §33.3 (PvE, Ofícios, Crônicas, Bestiário, Segredos), no mesmo padrão visual; (3) **Raridade e descrição** de Aparência, Título, Moldura e Feito só aparecem quando a Fonte as define (hoje: `Viajante de Asterion`, `Caminhante das Cinzas` e `Cinzas na Estrada`); a Origem vem do dado real; (4) **✅ Usar Doutrina** aplica direto e só pede confirmação quando a troca cobra Coroas pelas regras já existentes do GDD; (5) **Talentos da Doutrina** ganham botões 2×2 (✨ adquire um ponto da Doutrina, ✅ devolve), sem custo, por ser rascunho da build. Não existe mais tela Perfil: a entrada abre a História. Nenhum número de jogo foi criado.

> **Decisões do autor registradas em 2026-11-19 (somente documentação; nenhuma mudança em `src/`, `tests/` ou `alembic/` nesta etapa):**
>
> 1. **Criação de Personagem.** O fluxo canônico é **Nome → Gênero → Raça → Classe → Confirmação Final → Prólogo** (UI §45; ver a seção "Decisão aprovada pelo autor — Gênero na criação de personagem" no fim deste índice). **Gênero é obrigatório e revisável na Confirmação Final.** Nenhuma implementação deve removê-lo.
> 2. **Cosméticos.** As categorias canônicas são **Aparência, Título e Moldura** (GDD §33.4 e §37.2). **Emblema é mapeado para Título e Banner é mapeado para Moldura.** Qualquer migração de dados, de constraint do banco ou de código (hoje há `emblem` e `banner` em `COSMETIC_TYPES` e no CHECK de `cosmetic_type`) será feita em etapa própria.
> 3. **Terras do Ocaso — retornos.** Dentro das Terras do Ocaso, `← Menu`, `← Campanha` e `← Aventura` abrem/retornam à **tela do Refúgio do Ocaso** com o rótulo `[Voltar ao Refúgio]` (UI §66.1 item 6). Isso é **navegação de interface, não teletransporte**: o `location` persistido do personagem **não muda** por esse botão. O personagem continua podendo abrir o jogo no Local em que estava (UI §66.1 item 8). Esclarece a ambiguidade da §66.1 item 6; ajustar o código (hoje `open_region_home` chama `road.travel_route(..., REFUGE)`) fica para etapa própria.
> 4. **Menu regional.** A UI §66.1 é **override regional do Menu Principal**: dentro das Terras do Ocaso, o **Refúgio do Ocaso substitui o Menu Principal**; fora das Terras do Ocaso permanece o **Menu Principal geral** (entradas Campanha e Aventura). Os mockups de Menu Principal das UI §45.9 e §46.15 valem fora desse override.
> 5. **Coroas.** **Não há teto numérico de carteira de Coroas** atualmente. A decisão do autor de 2026-11-08 (venda sempre credita o valor integral ao vendedor) **permanece válida** sob o GDD v1.7.1. O **Crédito Financeiro Pendente por atingir teto** (GDD §28.14) fica **adiado** até o autor definir o teto. Nenhum valor foi inventado.
>
> Estas decisões não alteram decisões históricas anteriores registradas neste índice.

> **Nota 2026-11-14:** A Crônica I anterior foi pausada em 2026-11-14 para reprojeto futuro. A proposta v0.2 e suas decisões não constituem canon nem compromisso da futura implementação.

## Legado I–V — decisões do autor (2026-11-20)

Registro de autoridade do bloco de Legado. Estas decisões prevalecem sobre a redação histórica do GDD Estrutural v1.6.0 §16 onde houver conflito. Constituem **override autoral** das regras históricas conflitantes do GDD §16; nenhuma outra regra do GDD v1.7.1 ou das Fontes vigentes é alterada.

- **Legado I:** exige somente **Nv.60**. P36, campanha principal e missões principais ou secundárias **não** são requisito.
- **Legados II–V:** exigem o Legado imediatamente anterior concluído + **Nv.60**. Nenhum requisito de P36, campanha, missão principal ou missão secundária.
- **Custos (Coroas):** I = 0; II = 10.000; III = 20.000; IV = 40.000; V = 80.000.
- **Multiplicadores de XP:** I = 1,75×; II = 2,00×; III = 2,25×; IV = 2,50×; V = 2,75×.
- **Ascensão:** retorna o personagem para **Nv.1**.
- **Preservado após o Legado:** mapa, Locais descobertos e Braseiros permanentes.
- **Destino pós-ascensão:** Refúgio do Ocaso (Braseiro permanente já existente em Terras do Ocaso). Não é local novo.
- **Viagem para Local já descoberto:** não há gate de nível. O personagem pode viajar para qualquer Local já descoberto, independentemente do próprio nível ou do nível regional do Local. Vale também após o Legado e o retorno a Nv.1.
- **Gates de entrada de Região:** permanecem inalterados.
- **`_permanent_brazier_rest_gate`:** permanece inalterado.
- **Regra específica das Ruínas do Braseiro:** permanece inalterada.
- **Gates de nível de conteúdo:** continuam válidos quando definidos pelo próprio conteúdo (Missões, Masmorras, atividades, encontros). Não se transformam em gate geográfico do Local.
- **Override do GDD v1.6.0 §16 (decisão do autor, 2026-11-20):** "Primeiro Legado exige Nv.60 + campanha principal concluída" fica substituído por "Legado I exige somente Nv.60". Regras históricas que exigem nível para viajar a Regiões ou Locais já conhecidos após o Legado ficam substituídas por esta seção.

## Fonte Mestra vigente

A implementação do Asterion deve usar como autoridade principal:

**ASTERION — GDD Estrutural v1.8.0 — Fonte Mestra Consolidada**

Arquivo vigente: `ASTERION_GDD_Estrutural_v1.8.0_Fonte_Mestra.md`.
SHA-256 verificado: `262c8c9076f2fb0738e511a1e89ef22e8c20459d031a3e3f71b6f089c3d3bb39` (hash do conteúdo com quebras de linha LF, como no git; um checkout Windows em CRLF é normalizado antes do hash). A v1.7.1 (`2d4ffe0f3310d0f64d54b06fc3038a616dae746f6f8bb61b59666c91645a7db9`) permanece no repositório como registro histórico.

Estado oficial:

- a v1.8.0 (2026-12-05) substitui integralmente a v1.7.1: troca a Baseline Numérica v1.0 pela **Baseline Numérica v2.0** (§49 reescrita; §9.2 com DEF proporcional à curva e `ceil`; §18.3 e §19.1 com a regra de XP Caído e Fugir), conforme `docs/balance/ASTERION_ESCALA_NOVA_v1.0.0_FINAL.md` e `docs/specs/ASTERION_SPEC_PENALIDADE_MORTE_PVE_v0.2.0_FINAL.md`; as demais seções não mudam. Referências a "GDD v1.7.1" neste índice valem para a v1.8.0 nas seções não alteradas;
- a v1.7.1 substituiu integralmente a v1.7.0 e versões anteriores; a v1.7.1 troca o sistema de Proficiências pela Especificação de Proficiências de Armas v1.0.0 (§24.2, §24.5, §24.7, §49.8, §55.3); a v1.7.0 substituiu a v1.6.0 e a v1.7.0 acrescenta Proficiências de Equipamento, categorias de proteção corporal, núcleos corporais, Escudo, kits de Origem e pesos de Saque v0.4 (registro no próprio GDD, sem alterar a Baseline Numérica v1.0 fora desses pontos);
- a Baseline Numérica v1.0 foi substituída em 2026-12-05 pela **Baseline Numérica v2.0** (GDD v1.8.0 §49; ver Sincronização 2026-12-05 no topo), que está fechada para implementação e testes;
- a v1.4.9 formaliza o fechamento único de `HP Máximo`, `ATQ`, `DEF` e `AGI` estáticos finais em pontos inteiros com `round_half_up`, além de HP atual inteiro; não altera percentuais, curvas, custos, recompensas ou parâmetros de balanceamento;
- a reabertura anterior da conversão absoluta da unidade de XP de inimigo foi encerrada na v1.4.3;
- não existe reabertura numérica vigente na baseline;
- a v1.4.9 formaliza que HP Máximo, ATQ, DEF e AGI estáticos finais fecham uma única vez com `round_half_up` após toda a composição estática; HP atual autoritativo é inteiro e HP legado fracionário é fechado para baixo em fronteira segura;
- Cosméticos possui três categorias oficiais: Aparência, Título e Moldura.

## Contrato Global Complementar — Weapon Metadata

**ASTERION — Contrato Global de Weapon Metadata v1.2.0 FINAL**

Arquivo vigente: `ASTERION_CONTRATO_GLOBAL_WEAPON_METADATA_v1.2.0_FINAL.md`. A v1.1.2 (`ASTERION_CONTRATO_GLOBAL_WEAPON_METADATA_v1.1.2_FINAL.md`) e a v1.1.1 (`ASTERION_CONTRATO_GLOBAL_WEAPON_METADATA_v1.1.1_FINAL.md`) estão **superadas** e permanecem no repositório como registro histórico.
SHA-256 verificado: `cc2f39988797438cdd57aa9a1535c2f7e58d0543da9969b471da2bc82071ad1a` (hash do conteúdo com quebras de linha LF, como no git).

A v1.2.0 (2026-12-07, decisão do autor) entra com os **3 grupos de arma** (tags `weapon.compat.melee`, `weapon.compat.ranged`, `weapon.compat.magic`; Chakram, Adaga de Arremesso e Azagaia à distância; Cetro, Orbe e Cajado mágica; Escudo fora dos grupos), a whitelist concreta por Classe mantida (os grupos são só tags de metadata), Orbe e Cetro Nv.1 Comum = ATQ 1, o ID `maca` mantido (só o nome exibido é Martelo) e a **restauração das quatro categorias de armadura** (Vestes, Leve, Média, Pesada; §16 do contrato). A v1.1.2 (2026-12-06, decisão do autor) remove `weapon.form.mace`: só existem Martelo (1 mão) e Martelo de Guerra (2 mãos), e as seis armas que usavam a forma passam a `weapon.form.hammer`, mantendo mãos e slot. A v1.1.1 acrescentou sete formas descritivas (Chakram, Lâmina Dupla, Alabarda, Azagaia, Cetro, Orbe, Escudo), remove `weapon.form.rod`, publica o catálogo-base de 20 templates (§9.9), a identidade de Proficiência de cada arma publicada (§9.10) e a migração dos três drops legados de Terras do Ocaso (§10.5). A família de Proficiência é um registro separado; `weapon_family` continua fora do modelo de metadata.

Este contrato global complementa o GDD Estrutural v1.7.1 e fecha, exclusivamente para armas player-equippable, `weapon_form` descritiva, `handedness`, elegibilidade de slot, tags explícitas de compatibilidade, mapeamento canônico das armas publicadas na tabela §9 e política de legado `EXACT_CANONICAL_MAPPING_OR_UNMAPPED`. `weapon_family` não é conceito canônico e não deve ser armazenado nem inferido.

O contrato não redefine economia regional nem conteúdo regional fora desse escopo, e não substitui nem rebaixa versões regionais vigentes. O GDD Estrutural v1.7.1 permanece a autoridade estrutural superior. Este contrato não é autoridade visual: assets e apresentação visual não determinam metadata mecânica.

A presença de entradas de Altos Cinéreos na tabela de metadata limita-se aos itens nela mapeados. Ela não registra nem substitui a Fonte Regional de Altos Cinéreos nem define seus gates; essa autoridade está registrada como Altos Cinéreos v1.0.1 FINAL na Região 5 abaixo.

A §19.2 de Confins do Véu v1.0.0 FINAL declara metadata explícita para as cinco armas regionais Grau VI usando os vocabulários de forma, handedness, slot e tags funcionais deste contrato. A compatibilidade foi conferida; `weapon_family` permanece não armazenado e não inferível. O conteúdo regional está registrado separadamente na Região 6.


## Proficiências de Armas

> **Sincronização 2026-11-14 (Classes de Armadura):** por decisão do autor, a **Especificação de Classes de Armadura e Proficiência de Armadura v1.0.0** (`docs/specs/ASTERION_ESPECIFICACAO_CLASSES_DE_ARMADURA_v1_0_0.md`) é a autoridade vigente para classes de armadura. Ela **revoga a revogação de 13/11 só para esta parte**: Veste, Leve, Média e Pesada voltam como classe do *template* de Cabeça, Torso, Mãos e Pés, com camada separada de Esquiva/Bloqueio por peça equipada e quatro Proficiências de Armadura (Veste inicial; Leve Nv. 10 / 1.000; Média Nv. 20 / 4.000; Pesada Nv. 30 / 10.000 Coroas) numa aba "Armaduras" do Treinador do Refúgio do Ocaso. Continuam revogados os núcleos corporais por categoria e os kits de Origem; o núcleo por slot, `SlotWeight`, `EconomySW` e os pools de secundários não mudam, e não há peso físico. Os valores foram aprovados como ponto de partida e exigem teste de balanceamento. Registro em código: `src/asterion/domain/regional_equipment.py` e `src/asterion/domain/armor_proficiency.py`.

**ASTERION — Especificação Final de Proficiências de Armas, Catálogo de Armas e Regras de Equipamento v1.0.0**

Arquivo: `docs/specs/ASTERION_ESPECIFICACAO_FINAL_PROFICIENCIAS_EQUIPAMENTO_v1_0_0.md`.
SHA-256 verificado: `a6e269fa01526f4e0245f4faa4257fd34e53c34e568898caca6e0f1364ea18e2`.

- Rege famílias de Proficiência, catálogo final de armas, matriz por Classe, Proficiência inicial, Treinador de Armas e equipamento inicial. O GDD v1.7.1 §24.2/§24.7 e o contrato v1.2.0 §9.9/§9.10 estão sincronizados com ela.
- Decisões do autor na implementação (2026-11-13): arma inicial Comum, só a arma (sem armaduras); Treinador no Refúgio do Ocaso; Arma do Contrapeso (martelo 1 mão) = Martelo; drops legados de Terras do Ocaso migrados e demais armas sem identidade recusadas no equipar.
- Registro em código: `src/asterion/domain/weapon_proficiency.py`.
- Classes de Armadura (emenda 2026-11-14): a Proficiência de Armas não muda; a Proficiência de Armadura é independente e fica na aba "Armaduras" do mesmo Treinador. Ver a sincronização de 2026-11-14 acima.

## Camada narrativa — Ação × Consequência

**ASTERION — Sistema Narrativo de Ação × Consequência v1.0.0**

Arquivos: `docs/specs/ASTERION_SISTEMA_ACAO_CONSEQUENCIA_NARRATIVA_v1_0_0.md` (contrato) e `docs/specs/ASTERION_HANDOFF_CLAUDE_CODE_NARRATIVA_v1_0_0.md` (handoff).

- Rege os 72 nós de escolha (36 Principais + 36 Secundárias), as memórias de personagem e de NPC, o rapport qualitativo e os ganchos futuros. Contratos ficam fora.
- **Override do GDD v1.6.0 §51.3/§55.1 (decisão do autor, 2026-11-12):** Coop de Missão é exclusivo de Chefes (P5, P6, S6, P12, P18, S18, P24, S24, P30, P36, S30, S36). Objetivos comuns, Elites e encontros roteirizados são Solo. Não reativar Coop de Missão por inferência a partir do GDD.
- As Fontes Regionais continuam autoridade de missões, gates, recompensas e encontros. A camada narrativa não altera XP, Coroas, Materiais, Equipamentos, combate, economia nem `world_state`.
- O catálogo `src/asterion/domain/narrative_choices_catalog.json` é derivado do contrato por `scripts/build_narrative_choice_catalog.py`; não editar à mão.
- `rapport_state` fica `neutral` até o autor definir as transições.
- **Prólogo (Documento A), aprovado pelo autor em 2026-11-14:** `docs/specs/ASTERION_DECISOES_PROLOGO_E_CONTRATOS_v1_0_0.md` (parte A) rege as 2 escolhas do Prólogo (`PRO_choice_aftermath`, `PRO_choice_first_fire`), com 3 opções, 6 reações de Alda/Oren (rascunho sujeito à aprovação final do autor), sem XP, Coroas nem combate. Incorporado ao contrato como apêndice §7A, fora da contagem de 72. O Documento B (Contratos Regionais) fica para depois do Beta.
- Falas de reação: `docs/specs/ASTERION_TEXTOS_REACAO_NPCS_v1_0_2.md` (v1.0.0 e v1.0.1 substituídas, mantidas como histórico), subordinado ao contrato (decisão do autor, 2026-11-12). Fala com `choice_id` fora do contrato, ou dita por NPC sem a memória da opção, não é exibida. Pendências de 2026-11-12 resolvidas na v1.0.1 (histórico em `docs/audits/TEXTOS_REACAO_PENDENCIAS_2026-11-12.md`).

## Fechamento de sistema — Contratos Regionais

**ASTERION — Contratos Regionais: Decisões de Design e Balanceamento v1.0.0**

Arquivo: `docs/specs/ASTERION_CONTRATOS_REGIONAIS_DECISOES_FECHADAS_v1_0_0.md`.

Fecha, por decisão do autor (2026-11-13), as lacunas do Documento B de Contratos Regionais: alvo individual por contrato, regra de contagem de Caça (só vitória Manual Solo) e Coleta (só ganho pós-ativação, exclui estoque prévio/prêmio próprio/transferência), regra de Material de recompensa (primeiro Material Básico regional; Coleta paga o próprio Material-alvo), os dois mapeamentos de Material (Ferro da Estrada → Ferro de Fuligem; Coleta das Planícies → Bronze de Marco), recalibração de XP/Coroas para ~25% (faixa 20–30%) do ganho de referência da região, e ausência de teto diário adicional (mantém 3 contratos simultâneos + renovação 24h). Não altera sistemas fora do escopo de Contratos Regionais.

## Exceção autoral — O Despertar dos Flagelos (2026-11-25)

**ASTERION — O Despertar dos Flagelos — Especificação de Implementação V1.0.0**

Arquivo: `docs/specs/ASTERION_DESPERTAR_DOS_FLAGELOS_V1_0_0.md`.
SHA-256 verificado: `6eb7a08edf977572c9def63015f0640996136c577816fa44248c8acf990f1a51` (atualizado em 2026-12-11: rodada de 30 s, decisão do autor, no lugar de 10 s).
Decisões técnicas e pendências: `docs/specs/ASTERION_DESPERTAR_DOS_FLAGELOS_DECISOES_TECNICAS.md`.

Por decisão do autor (2026-11-25), O Despertar dos Flagelos é uma **exceção autoral formal ao GDD v1.7.1 §21 e §49.15**. A regra geral de Evento Mundial continua válida; a exceção vale **somente** para o sistema dos Flagelos e **não altera** o Evento Mundial genérico (`domain/world_events.py`) nem A Ruptura do Véu.

- **Persistência:** o Flagelo não expira. Depois de nascer, permanece ativo até ser derrotado. Não existe deadline de 60 minutos.
- **Escalonamento:** nenhum. O Flagelo não ganha mais HP nem ATQ enquanto ninguém luta (decisão do Pedro, 2026-12-24, que revoga a regra de 2026-11-25: +8% HP Máximo e +3% ATQ a cada 15 minutos, até +80% e +30%). Um Flagelo já reforçado volta aos valores normais e mantém o HP atual. Continua sem `N^0,88` e sem ATQ por participante.
- **Vigor e recompensa:** 1 Vigor (decisão de 2026-11-30, ver "Decisão aprovada pelo autor — Vigor"; antes: 0). Recompensa-base `0,50×C + 3 materiais básicos regionais + 1 Fragmento/material específico do Flagelo`, com a infraestrutura de recompensa existente.
- **Elegibilidade:** 1 Participation Point (decisão do autor, 2026-12-25; antes: 3, que deixava sem prêmio quem só atacava). Vale sobre o §5 da especificação final. Não exige fases nem as 8 Ações Significativas do Evento Mundial genérico.

Também por decisão do autor (2026-11-25): IA simples e determinística (Preparada elegível → especial elegível de maior prioridade → ataque básico; recarga e alvo respeitados; recalcula se a ação deixou de ser executável); "aplicação significativa de efeito" é só o efeito que o motor de fato aplicou e que mudou o estado do alvo; desempate de ranking pelo instante do backend em que a métrica atingiu o valor; capacidade 200; reentrada 2 min sem limite.

**Especificação final aprovada (2026-11-25):** `docs/specs/ASTERION_O_DESPERTAR_DOS_FLAGELOS_ESPEC_FINAL.md` (SHA-256 `2d4d0e540dba48edb6c8074c6636359acc4d79898de71e1fc3ea6a4bfd7be021`). Fecha o que a V1.0.0 deixava pendente: os 54 equipamentos e as 54 Receitas (IDs literais), raridade/SW/Ofício por slot, metadata das armas, custo de Receita (fórmula global de Crafting × SW + Fragmento do Flagelo), sorteio do equipamento (1/9 por template), descoberta de Receita (25%, uma por morte, sem pity), textos de Bestiário/Códice, lock da Configuração durante o combate e esquiva global nos golpes do Flagelo. Prevalece sobre a V1.0.0 onde as duas diferem. Implementação: `src/asterion/domain/flagelo_catalog.py` e `src/asterion/domain/flagelo_lore.py`.

**Núcleo das Receitas lendárias (decisão do autor, 2026-11-25):** o §14 da especificação final foi corrigido em `c163d05` para refletir esta decisão (a versão anterior, com Núcleo próprio do Flagelo, está superada). Não existe "Núcleo do Flagelo". As Receitas lendárias usam o Núcleo de Masmorra já existente da 2ª Masmorra da Região (Galerias do Vigia, Nó Antigo, Observatório Afundado, Cisterna de Transferência, Bastilha Profunda, Câmara das Contradições), na quantidade 1 × SW; Núcleos de Chefe de Campanha não entram. Detalhe na decisão #48 de `docs/specs/ASTERION_DESPERTAR_DOS_FLAGELOS_DECISOES_TECNICAS.md`.

**Fechamentos da V1 (decisão do autor, 2026-11-25):** (1) **Bind:** os 54 equipamentos regionais do Flagelo são **Vinculados ao Adquirir**, pelo mecanismo global de Bind (sem sistema paralelo); (2) **Outros PvE equivalentes:** na V1 não existem; a contribuição é exatamente Caçada +1, Caçada em Grupo +1 por participante elegível, Desbravar +1, Contrato Regional +2, Missão Regional +4 e Masmorra +6, e nenhuma outra atividade concede pontos; (3) **Balanceamento:** kits e atributos baseline dos seis Flagelos permanecem como estão; a medição determinística sobre o motor real está em `docs/balance/FLAGELOS_BALANCEAMENTO_V1.md` (sem buff/nerf automático). Detalhe nas decisões #39, #50 e #51 de `docs/specs/ASTERION_DESPERTAR_DOS_FLAGELOS_DECISOES_TECNICAS.md`. A especificação final não foi editada (o SHA-256 acima continua válido).

**Pendente:** imagens dos seis Flagelos (a cargo do autor).

**Eventos para poucos jogadores (decisão do Pedro, 2026-12-24):** o jogo começa com 20 a 30 jogadores **no total**, de níveis diferentes. A referência dos eventos passa a ser cerca de 5 jogadores juntos, e não 10 a 20. Flagelos: HP em 30% e ATQ em 75% dos valores da v1.126 (Varkhenn 790/56; Nharvek 1.340/95; Azharel 2.160/136; Hemrath 3.040/203; Korvann 5.120/330; Vaelith 9.060/540); DEF, AGI e kits não mudam. A Ruptura do Véu: com menos de 20 jogadores o inimigo tem menos HP (60% com 5), para as 5 lutas caberem nos 60 minutos (`VEU_SMALL_GROUP_HP`). Estes valores substituem, só para HP e ATQ dos Flagelos, os da meta "boss de soulslike" abaixo. Rever quando houver mais jogadores.

**Exceção autoral — meta "boss de soulslike" (2026-12-11, delegada aos agentes):** o autor definiu a meta ("so quero que o boss pareça um boss de soulslike", para todo balanceamento do RPG) e delegou os números ao Systems Designer. Os atributos dos Flagelos em `domain/flagelos.py` deixam de seguir a tabela 3.7 da Escala Nova onde estão listados em `docs/balance/META_BOSS_SOULSLIKE_2026-12-11.md` (HP e ATQ de cinco Flagelos; DEF e AGI seguem a 3.7). O kit de Hemrath muda: Soro Corrosivo passa de golpe único (CD3) para AoE (CD4, mesmo coeficiente 0,85 e Veneno). Ajuste de HP após a medição V4 (2026-12-11), só HP, para o TTK cair na meta: Varkhenn 3.070 -> 2.640; Nharvek 5.300 -> 4.450; Azharel 9.340 -> 7.190; Hemrath 15.575 -> 10.125; Korvann 22.146 -> 17.050; Vaelith 38.241 -> 30.210 (ATQ, DEF, AGI e kit inalterados). Valores são provisórios até a remedição V5. Nenhuma espec. foi editada (SHA-256 acima continua válido).

## Exceção autoral — A Ruptura do Véu: nova batalha (2026-12-11)

Arquivo: `docs/specs/ASTERION_RUPTURA_DO_VEU_BATALHA_v0.1.0.md`. Decisões técnicas: `docs/specs/EVENTO_RUPTURA_DO_VEU_DECISOES_TECNICAS.md`.

Por decisão do autor (2026-12-11), que adotou para A Ruptura do Véu o modelo de combate do Flagelo já aprovado, e com os detalhes delegados aos agentes na mesma data, a batalha do Véu é uma **exceção autoral formal à especificação final v1.3.0 §13, §14 e §17 (janela e entrada)**. A exceção vale **somente** para A Ruptura do Véu e **não altera** o Evento Mundial genérico (`domain/world_events.py`) nem O Despertar dos Flagelos.

- **Janela:** rodada de 30 s (no lugar dos 10 s da decisão anterior e dos 20 s da v1.3.0), ou antes se todos os presentes que agem já agirem (fechamento antecipado). Quem não age em 30 s perde a vez, sem ação automática; o contador AFK (1/3, 2/3, 3/3) continua.
- **Entrada:** entrar num Núcleo abre a rodada (se não há) e o jogador age nela; não há espera pela próxima rodada nem bloqueio ao trocar de Núcleo. Sair do Núcleo apaga a ação da rodada aberta e devolve o Consumível. Quem entra no meio da rodada não é alvo do inimigo naquela rodada.
- **Consumíveis:** as seis famílias de combate do Flagelo (Cura, Proteção, Purificação, Antídoto, Dissipador, Resguardo), mesma recarga (CD2), no máximo 3 por luta; luta = desde a última derrota na ocorrência (sair e entrar de Núcleo não zera). Cura e Barreira de Consumível não contam para contribuição nem ranking.
- **Reentrada:** após a derrota, depois dos 2 min, o jogador volta com HP cheio e estado limpo (correção de falha existente: voltava com HP 0).
- **Não muda:** agenda, Fases e Núcleos, N global por fase, ordem de resolução do lote, IA e kits, elegibilidade, recompensa, XP, Vigor (cobrado no acerto), ranking, prazo de 60 min e `settle_occurrence`. Nenhuma espec. foi editada.
- **Meta "boss de soulslike" no Véu (2026-12-11, delegada aos agentes):** HP e ATQ de cada criatura recebem um fator extra (`VEU_TUNING` em `domain/veu_bestiary.py`, aplicado em `creature_stats`, um único ceil): valores V2, após a medição V1 (HP; ATQ): VEU-01 (0,79; 2,67), VEU-02 (0,79; 2,86), VEU-03 (0,79; 3,25); VEU-04 (0,73; 3,25), VEU-05 (0,73; 2,43), VEU-06 (0,73; 3,30); VEU-07 (0,97; 2,00), VEU-08 (0,97; 1,79); VEU-09 (1,70; 3,79), VEU-13 (1,70; 2,72); VEU-10 (1,30; 2,54), VEU-11 (1,30; 2,43); VEU-12 (0,83; 2,35), VEU-14 (0,83; 3,36); VEU-15 (1,35; 3,43); VEU-16/17 (0,83; 2,50); VEU-18 (1,85; 2,52). Antes da meta: 1,00 em todas. Desvio aceito: TTK de N=10 (18 a 26 min) não é perseguido, por causa do expoente N^0,88 da fonte, mantido. Mantidos: expoente de HP 0,88 e ATQ +1,5% por participante (`world_events.phase_scale`), categorias, arquétipos, DEF, AGI e kits, exceto que os Núcleos F e G (VEU-12 e VEU-15) receberam uma AoE nova em 2026-12-11, por autorização do autor; e o Chefe VEU-18 teve "Linha Impossível" ajustada de 0,75 (recarga 3) para 0,85 (recarga 2), decisão delegada aos agentes. Valores de primeira passada (estimados por modelo, não medidos); remedir com `tests/test_veu_balance.py`. Detalhe: `docs/balance/VEU_BALANCEAMENTO_2026-12-11.md`.
- **Luta única (decisão do autor, 2026-12-23):** só um Núcleo fica aberto por vez e todos lutam nele. As Fases I e II sorteiam 2 dos 3 Núcleos por ocorrência (sorteio determinístico, `drawn_nuclei`), jogados um depois do outro; a Fase III abre direto o Núcleo I (Chefe), e G e H não são jogados. Avançar de Fase continua exigindo 2 Núcleos vencidos. Quem está no Núcleo vencido passa junto para o seguinte. O N deixa de ficar congelado durante a fase: é recontado a cada Núcleo e cresce quando alguém entra, mantendo a porcentagem de vida já tirada; sair não o reduz. A fórmula de escala (`phase_scale`, `VEU_TUNING`), a recompensa, a elegibilidade e o prazo de 60 min não mudam. Substitui, no Véu, "N global por fase" e "Fases e Núcleos" do item "Não muda" acima.
- **Avisos (decisão do autor, 2026-12-23):** não há mais aviso 10 e 5 minutos antes da Ruptura. O grupo da comunidade recebe a abertura, a Fase 2, a chegada do Chefe e o fim (contida ou colapsada).

## Exceção autoral — Juramento da Guilda: luta simultânea (2026-12-23)

Por decisão do autor (2026-12-23), a Provação do Juramento passa a ser jogada ao mesmo tempo por todos os participantes, no modelo já aprovado para o Flagelo. Complementa o GDD §22.1; não altera o Flagelo, o Véu nem os demais combates.

- **Quem entra:** até 4 membros da mesma Guilda por luta (limite do GDD §22.1, mantido). Um membro abre uma sala, os outros entram por ela, e quem abriu começa. A Provação só é consumida no início da luta. Jogar sozinho continua permitido.
- **Turno:** rodada de 30 s, ou antes se todos os vivos já escolheram. Quem não escolhe perde a vez. As escolhas são resolvidas juntas, na iniciativa do motor.
- **Participação:** quem escolheu Atacar ou Arte e não chegou a agir porque um aliado venceu a luta naquela rodada conta como participante válido daquela luta. Só Defender continua não contando.
- **Avisos no grupo do Telegram:** abertura e resultado, um de cada por ciclo, no tópico 299 do grupo oficial (2026-12-24).
- **Não muda:** 3 Provações por ciclo, três lutas (Elite, Elite, Chefe), pontos 10/15/20 + 15, Faixas, recompensas, Tesouraria, escala do inimigo por tamanho do grupo e limite de 3 Consumíveis por personagem na Provação.
- **Quem cai:** continua vendo a luta, só com Abandonar Luta e Menu Principal. Se abandonar, sai sozinho: os aliados continuam, a Provação segue gasta e os pontos já ganhos ficam. De pé, só quem abriu pode abandonar, e isso encerra a Provação para todos (regra anterior, mantida).
- **Sem aviso no privado** no início da luta: a sala aberta vira a luta sozinha.
- **Recompensa do ciclo:** paga automaticamente no fechamento, sem aviso no privado. A tela aparece uma vez, na primeira visita ao Juramento depois do fim; depois fica em Último Resultado.
- **Narrações:** as descrições dos seis primeiros Juramentos do catálogo foram reescritas a pedido do autor e substituem as da fonte.
- **Escolha técnica:** sala sem movimento por 30 min some da lista (mesmo limite de inatividade da Provação).

## Exceção autoral — Expedição da Guilda: chefe no final (2026-12-24)

Por decisão do autor (2026-12-24), a Expedição termina com uma luta em grupo. Complementa o GDD §22.2 e §49.15; a viagem (inscrição, partida, três estágios e pontuação) não muda.

- **Chefe:** aparece quando a viagem acaba (quinta, 18:00). A luta começa às 20:00, ou antes, se todos os participantes entrarem na sala.
- **Luta simultânea:** todos agem no mesmo turno de 30 segundos, no modelo do Juramento. Todos entram com a vida cheia, com até 3 Consumíveis por pessoa. Três turnos seguidos sem agir tiram o jogador da luta.
- **Chefes:** os do Juramento, um por Rota, com a mesma força. A conta de grupo do Juramento (até 4) continua até 6 participantes.
- **Vitória:** mantém o resultado da viagem, no mínimo Concluída, e dá 8% do XP do nível a quem tem direito à recompensa.
- **Derrota, ou ninguém na sala:** o resultado cai um nível, sem XP.
- **Recompensa individual:** continua exigindo escolha em 2 dos 3 estágios. Quem faltou à luta ou caiu nela também recebe.
- **Avisos no grupo do Telegram:** chefe apareceu, chefe caiu e Guilda derrotada, no tópico 299 do grupo oficial. O cancelamento por falta de participantes é avisado só no privado dos inscritos.
- **Textos:** as descrições e os botões das cinco Rotas foram reescritos a pedido do autor; a qualidade de cada opção não mudou.

## Exceção autoral — Arma de uma mão em qualquer mão (2027-01-01)

Por decisão do autor, toda arma de uma mão pode ser equipada na Arma Principal ou na Secundária.
Arma da Principal usada na Secundária conta 50% do ATQ do núcleo e 10/18 dos secundários
(par de armas = arma de duas mãos: 240 de ATQ no Nv. 60); passiva, Runa e Encantamento inteiros.
Substitui a separação `main_only` / `secondary_only` (Contrato de Weapon Metadata v1.2.0 §6, "não
existe regra global de dual wield"). Cada arma mantém os próprios atributos em qualquer mão.
Continuam valendo: Escudo só na Secundária, arma de duas mãos bloqueia a Secundária,
Proficiência e lista da Classe. As armas "Guarda ..." passaram a se chamar pelo tipo
(migration `20270101_0103`).

## Fontes regionais vigentes

As Fontes Regionais FINAL possuem o mesmo nível hierárquico entre si dentro de seus respectivos escopos. Todas permanecem subordinadas à Fonte Mestra v1.7.1 para sistemas globais e não podem sobrescrever conteúdo de outra Região.

### Região 1 — Terras do Ocaso · Nv.1–10

**ASTERION — Conteúdo: Terras do Ocaso v1.0.19 FINAL**

Arquivo vigente: `ASTERION_CONTEUDO_TERRAS_DO_OCASO_v1.0.19_FINAL.md`.

> **Sincronização 2026-11-26:** o autor adotou a v1.0.19 FINAL no lugar da v1.0.18 FINAL, que passa a **histórica**. A v1.0.19 revê só a seção 33: Explorar substituído pelo menu Desbravar, todos os Locais descobertos desde o fim do Prólogo, toque num Local gera o evento do Desbravar canônico após a viagem pelo hub, Câmara do Poente sem evento e fim do XP de descoberta de Local. Os itens 2 e 5 do override abaixo foram revistos (ver a nota logo após o override).

> **Sincronização 2026-11-14:** o autor adotou a v1.0.18 FINAL no lugar da v1.0.17 FINAL, que passa a **histórica** (preservada só como registro, sem autoridade). A v1.0.18 reestrutura a navegação da Região: Refúgio do Ocaso como hub, Locais revelados pela ação Explorar, Travessia dos Braseiros oculta, nível do inimigo pelo Local, XP de descoberta de Local, Câmara do Poente com dois textos de entrada e remoção de travas de nível de Missão. Os pontos que contrariam a Fonte Mestra só valem pelo override registrado abaixo. A `ASTERION_CONTEUDO_TERRAS_DO_OCASO_v1.0.18_PROPOSTA.md` está **superada** pela FINAL: não é autoridade e não deve ser usada.

> **Histórico — v1.0.17 FINAL (2026-11-12):** o autor adotou a v1.0.17 no lugar da v1.0.16. A única mudança é a duração de `2T` da Barreira da **Égide do Selo** (mantém 8% do HP Máximo, CD4 e máximo 2 usos). O código já usava `2T` (`domain/road.py`, `egide_selo`); nenhum outro conteúdo ou valor regional muda.

A v1.0.16 substituiu integralmente a v1.0.15 como autoridade regional vigente. Preserva o conteúdo e os valores anteriores e fecha exclusivamente os pools temáticos de Material Básico do **Corvo de Fuligem**, **Alfa Cinéreo** e **Peregrino Calcinado**. Os pesos escolhem somente a identidade de cada unidade depois que chance e quantidade globais do contexto já foram resolvidas; não alteram Catalisadores, XP, Coroas, Equipamentos, Caçadas, Rondas, Desbravar ou qualquer outra regra econômica.

#### Override regional — Terras do Ocaso v1.0.18

> **Override regional — Terras do Ocaso v1.0.18.** Por decisão do autor (2026-11-14), a Fonte Regional Terras do Ocaso v1.0.18 prevalece sobre a Fonte Mestra (`ASTERION_GDD_Estrutural_v1.7.1_Fonte_Mestra.md`) apenas nos pontos abaixo e apenas para a Região 1 (Terras do Ocaso). Nada além disto é sobrescrito. Detalhe na Fonte Regional, seção 33.14.
>
> 1. **Desbravar — recarga e limite por hora (GDD §18.3 e §49.15, linha 4208).** Não existem recarga de 5 min nem limite de 6 tentativas por Local por 60 min nas Terras do Ocaso. Existe limite técnico anti-spam: intervalo mínimo de 3 s entre tentativas por personagem e 1 tentativa em resolução por vez. Ele não é regra econômica e não altera recompensa. Desbravar custa 1 Vigor; sem Vigor não bloqueia e aplica a penalidade ×0,5 (decisão de 2026-11-30).
> 2. **Explorar e Desbravar — "Local conectado", "não ignora gates", "não ignora requisitos de nível", "não teleporta" (GDD §18.3, linha 1123).** Nas Terras do Ocaso, a revelação de Local é feita pela ação **Explorar no Refúgio do Ocaso**: ação própria, 1 Vigor (decisão de 2026-11-30; antes 0), anti-spam de 3 s. Cada clique revela um Local ainda não descoberto da Região (Charneca, Bosque, Ruínas e Câmara do Poente), por sorteio uniforme, sem exigir conexão e sem verificar nível. "Local novo" não é resultado de Desbravar. **Nenhum Local é liberado por Missão:** Missão pode exigir o Local descoberto, não o revela. A revelação não concede Braseiro.
> 3. **Hub e "não existe exploração remota" (GDD §18.3, linha 1049).** O Refúgio do Ocaso é o hub da Região: liga a todos os Locais descobertos e todos voltam a ele; não há ligação Local–Local. Toda ida a um Local parte do Refúgio. Caçar, no Refúgio, escolhe o Local descoberto. Desbravar e Ronda atuam sobre o Local atual, o que preserva "sem exploração remota". Ida e volta custam 0 Vigor, 0 Coroas, 0 XP, fora de combate. A Travessia dos Braseiros fica oculta na Região, sem alterar a regra global. Braseiros seguem como checkpoint e recovery, com recovery no Braseiro do próprio Local (Câmara do Poente, sem Braseiro: Refúgio do Ocaso). Ao abrir o jogo, o personagem aparece onde estava.
> 4. **Faixas de Masmorra (GDD §49.15, linha 4182).** As faixas Nv.4–7 (Cripta do Ocaso) e Nv.8–10 (Galerias do Vigia) são recomendação de apresentação. Permanece um nível mínimo individual de entrada (GDD linha 1341): Cripta do Ocaso Nv.4, Galerias do Vigia Nv.8, em Solo e em Grupo.
> 5. **Meta de Exploração e "descoberta 100%" (GDD §49.7).** Nas Terras do Ocaso, a Exploração única fica entre 7,70% (piso, 7.529 XP) e 8,43% (teto, 8.242 XP) do requisito Nv.1→11 (97.800 XP), dentro da meta de 7–9%. O XP de descoberta de Local é `FixedPercentXP(min(nível de referência do Local, nível do personagem), 2,5%)`, só por Explorar, uma vez por Local; isto substitui, para descoberta de Local, a regra de 100% sem fator por nível. Referências: Charneca 4, Bosque 6, Ruínas 9, Câmara do Poente 10.
> 6. **Missões Principais de alto nível (GDD linha 849).** Nas Terras do Ocaso, Missões Principais e Secundárias não têm requisito de nível; dependem só do encadeamento de Missões. A linha 849 permanece válida nos demais contextos (por exemplo, Ascensão). O gate de nível da saída da Região (GDD §25) **não** é alterado.
> 7. **[REVOGADO em 2026-12-05 pela Baseline Numérica v2.0, `docs/balance/ASTERION_ESCALA_NOVA_v1.0.0_FINAL.md` §2.3.** Nas Terras do Ocaso o nível do inimigo passa a ser `clamp(nível de referência + k, unlock_level, max_level)`, com `k` sorteado em {0, 1, 2}; só entram criaturas com `unlock_level ≤ referência + 2`; em Grupo a referência é o maior nível entre os participantes válidos e o `unlock_level` continua requisito individual. O texto abaixo fica só como histórico.**] **Nível do inimigo e `unlock_level`.** Em **Solo**, o nível do inimigo é o `max_enemy_level` do Local/região e não escala com o jogador; o `unlock_level` das criaturas não se aplica (a linha 899 já delega o Solo à Fonte Regional). Em **Grupo**, o nível do inimigo também é o `max_enemy_level` do Local. **Conflito:** a linha 899 define, em Grupo, `encounter_reference_level` = maior nível atual entre os participantes válidos e `enemy_level = min(encounter_reference_level, max_enemy_level da criatura)`, congelado no `encounter_id`. Este item sobrescreve essa regra de nível. O `unlock_level` continua como requisito individual de cada membro em Grupo (isto já é a regra da linha 899 e não conflita). Se nenhuma criatura do Local é elegível para todos os membros, a Caçada não abre e a interface cita **todos** os membros que não cumprem o `unlock_level`. Reescrita necessária na consolidação do GDD: a regra `enemy_level = min(player_level, max_enemy_level)` não está no GDD (nem na v1.6.0 nem na v1.7.1); vem das Fontes Regionais v1.0.11 a v1.0.17 e deste índice (conferido em 2026-11-14). Motivo registrado: coerência com o estilo soulslike e carona coberta pelo `unlock_level` individual.
> 8. **PowerlevelFactor em Coop de Chefe.** O PowerlevelFactor (GDD linha 3795: `100/70/45/20/5%` para diferença `0-10 / 11-15 / 16-20 / 21-30 / 31+`) se aplica também à XP fixa de Missão em Coop de Chefe (P5, P6, S6). O GDD aplica o fator só à XP de inimigo (linha 3822) e não o define para XP fixa de Missão (linhas 3840-3842); esta Fonte Regional o define para P5, P6 e S6 (conferido em 2026-11-14, decisão do autor: manter como override).
> 9. **Ronda em Grupo.** A vitória manual válida em Grupo libera a Ronda do Local para todos os membros que participaram da vitória.

> **Nota 2026-11-26 (v1.0.19):** o item 2 passa a valer como "todos os Locais nascem descobertos; Explorar não existe mais; o toque num Local do menu Desbravar leva ao Local pelo hub e gera o evento do Desbravar canônico". O item 5 passa a valer como "não existe XP de descoberta de Local; a Exploração única nas Terras do Ocaso é `5.560 + 1.489 = 7.049 XP` = `7,21%` de `97.800 XP`, dentro da meta de 7–9%, sem compensação" (decisão do autor de 2026-11-26; TDO v1.0.19 §33.10). O texto dos itens acima fica como registro da decisão de 2026-11-14.

Não são override (conferido contra a Fonte Mestra): BKP de investigação Desbravar e de Habitat como marco único por criatura e por Local; S4 e S5 em Grupo; recovery por Local e Travessia oculta na Região (a regra global da Travessia e do Braseiro permanece). O texto de trabalho está em `docs/specs/RASCUNHO_OVERRIDE_FONTE_MESTRA_TDO_v1.0.18.md`. Os 9 itens devem entrar na próxima revisão do GDD.

### Região 2 — Vales dos Enforcados · Nv.11–20

**Vales dos Enforcados v1.0.6 FINAL**

Arquivo vigente: `ASTERION_CONTEUDO_VALES_DOS_ENFORCADOS_v1.0.6_FINAL.md`.

A v1.0.6 sucede a v1.0.5 exclusivamente para fechar o perfil numérico do encontro roteirizado da Etapa 7 de S12 — Os Nomes Presos à Madeira. Não altera economia, progressão, narrativa regional, demais criaturas, pools, Caçada, Ronda, Masmorras ou recompensas regionais.

### Região 3 — Planícies de Nareth · Nv.21–30

**Planícies de Nareth v1.0.2 FINAL**

Arquivo vigente: `ASTERION_CONTEUDO_PLANICIES_DE_NARETH_v1.0.2_FINAL.md`.

A v1.0.2 sucede a v1.0.1 exclusivamente para fechar em 2T as durações das nove Barreiras inimigas publicadas. Preserva o mapeamento de Material Básico por criatura em Caçada/Ronda definido na v1.0.1 e todo o restante do conteúdo regional.

### Região 4 — Várzeas Carmesins · Nv.31–40

**Várzeas Carmesins v1.0.3 FINAL**

Arquivo vigente: `ASTERION_CONTEUDO_VARZEAS_CARMESINS_v1.0.3_FINAL.md`.

A v1.0.3 sucede a v1.0.2 exclusivamente para esclarecer que sucesso ou falha/omissão na ação contextual dos Reservatórios Operacionais não altera a potência publicada de Transferência Externa (`165% ATQ`) nem cria consequências numéricas ou econômicas; cada Reservatório usado é consumido e não retorna, até o máximo publicado de três. Preserva todas as durações regionais de Barreira em `2T` e não cria default ou sistema universal. Todo o restante do conteúdo regional permanece inalterado. A Região cobre Nv.31–40 com saída para Nv.41 e define Locais, P19–P24, S19–S24, NPCs, Materiais Grau IV, criaturas, pools, economia, Crafting, Bestiário, Códice, Feitos e sistemas regionais, subordinados às regras globais da Fonte Mestra.

### Região 5 — Altos Cinéreos · Nv.41–50

**Altos Cinéreos v1.0.1 FINAL**

Arquivo vigente: `ASTERION_CONTEUDO_ALTOS_CINEREOS_v1.0.1_FINAL.md`.

A v1.0.1 FINAL harmoniza acesso persistente, navegação e atividades por Local. Escarpa exige P24 concluída + Nv.41 e registra acesso na etapa 1 de P25; Abrigo é descoberto na etapa 6 de P25. Pontes, Pedreiras e Bastilha abrem, respectivamente, pela ativação válida de P26 após P25 concluída + Nv.43, P27 após P26 concluída + Nv.45 e P28 após P27 concluída + Nv.47. Coração abre na etapa 7 de P29; Nv.50 continua exigido para iniciar P30. Caçada e Desbravar só são habilitados no Local correspondente após a conclusão de sua missão; Ronda exige também a primeira vitória manual válida posterior em Caçada no mesmo Local. S25 examina a ponte pelo lado da Escarpa sem antecipar acesso às Pontes. A revisão preserva os demais valores e conteúdos aprovados e não cria mecânica global.

Quando uma Fonte Regional especificar conteúdo dentro de parâmetros sistêmicos da Fonte Mestra, ambas devem ser aplicadas em conjunto. Em conflito estrutural ou numérico global, a Fonte Mestra prevalece; em conteúdo regional fechado dentro do próprio escopo, a revisão Regional vigente prevalece sobre rascunhos ou versões regionais anteriores.

### Região 6 — Confins do Véu · Nv.51–60

**Confins do Véu v1.0.0 FINAL — FINAL_APPROVED**

Arquivo vigente: `ASTERION_CONTEUDO_CONFINS_DO_VEU_v1.0.0_FINAL.md`.
SHA-256 integral verificado: `c86a0208888d14bbd653cda6174956df89b2233304dcca523d878b5b42a102fc`.

A aprovação de conteúdo regional C foi confirmada em 2026-10-18. Para sistemas, fórmulas e regras globais, prevalece o GDD Estrutural v1.7.1; para Lore, NPCs, identidades e limites, prevalece a Bíblia Canônica Consolidada v4.0.7 (substitui a v3.0 FINAL); esta Fonte define as decisões regionais C aprovadas, sem sobrepor aquelas autoridades. A §19.2 está sincronizada com o Contrato Global de Weapon Metadata v1.0.0 FINAL, registrado acima.

**Handoff à Engenharia:** autorizado após o registro desta Fonte FINAL e do Contrato Global de Weapon Metadata no índice. O handoff não significa que o conteúdo tenha sido implementado.

## Fonte Visual/UI

A apresentação player-facing deve seguir:

**ASTERION — Consolidação de Visual & UI v1.6.3 — sincronizada com Fonte Mestra v1.7.1 + Terras do Ocaso v1.0.19 + Vales dos Enforcados v1.0.6**

Arquivo vigente: `ASTERION_UI_DECISOES_2026-11-26_FINAL_SYNC_v1.6.3_TDO_v1.0.19_VALES_v1.0.6.md`.

> **Atualização 2026-11-26:** a v1.6.3 é cópia versionada da v1.6.2 com a seção 66 reescrita por decisão do autor: Menu Principal com `⛰️ Desbravar`, menu Desbravar, Locais descobertos desde o início, Câmara clicável e sem evento, Forja dentro do Mercado, remoção de Vínculos, HUD do Refúgio, formato `a/b` e telas do Prólogo. As seções 40, 41 e 64 recebem só notas de superação. A v1.6.2 passa a histórica.

> **Atualização 2026-11-16:** a v1.6.2 é cópia versionada da v1.6.1 com a seção 66.1 reescrita por decisão do autor. Nas Terras do Ocaso, o Refúgio passa a tela principal e recebe as ações regionais e atalhos globais aprovados; retornos regionais e fim de Missão levam ao Refúgio. O personagem continua reabrindo no Local atual. Após o Prólogo, fica fisicamente no Refúgio; a etapa 1 de P1 conduz à Estrada. A seção 66.1 prevalece sobre indicações conflitantes das seções 45.9 e 46.2. Campanha/Aventura não aparecem nas Terras do Ocaso e permanecem nas demais regiões. A v1.6.1 e a v1.6.0 passam a históricas.

Ela define nomenclatura, texto, estrutura de telas, navegação, estados visuais e UX do Bot do Telegram. É subordinada à Fonte Mestra para regras mecânicas/números e à Fonte Regional para conteúdo regional oficial.

Exemplos de mockup não criam regra mecânica ou conteúdo canônico quando a autoridade correspondente já definir outro valor/estado.

## Fontes complementares de Lore e Direção Visual

As Fontes abaixo complementam as autoridades estrutural, regional e de Visual/UI. Elas não podem sobrescrever regra mecânica, conteúdo regional FINAL ou apresentação player-facing já fechada em autoridade superior.

### Lore canônica complementar

**Arquivo vigente:** `ASTERION_LORE_BIBLE_CANON_v1.2.md`

A v1.2 substitui a v1.1. Preserva a Lore consolidada e atualiza o fundamento fisiológico das cinco Raças para anatomia racial v2.0, mantendo nomes, mecânicas, compatibilidade biológica e núcleos narrativos. Quando um fato já estiver definido em Fonte Mestra ou Regional vigente, essas Fontes superiores prevalecem.

### Autoridade visual vigente (direção, produção e Aparências)

**Arquivo vigente:** `ASTERION_AUTORIDADE_VISUAL_E_PRODUCAO_v6_4_12.docx` (v6.4.12, revisão de 2026-12-09). Define direção de arte (dark fantasy 2D ilustrado, contorno fino de nanquim, cores chapadas; pixel art aposentada), luz, câmera, paletas, Locais regionais, classes de imagem e área segura, Aparências regionais e assinatura de Classe. A v6.4.12 libera brilho mágico contido no foco ou na arma em Classes mágicas e Aparências temáticas (§1.4, §3.3, §8). Substitui a v6.4.11 e anteriores.

### Guia de produção no Midjourney

**Arquivo vigente:** `ASTERION_GUIA_MIDJOURNEY_v1.2.0.md` (2026-11-18). Como gerar as imagens: estilo travado com a ANC-01, parâmetros, modelos de prompt, matriz de armas por Classe. Substitui o v1.1.0. (A tabela §0.1 da Autoridade ainda cita o v1.1.0.)

### Direção visual — personagens, Raças, Classes e NPCs

**Arquivo vigente:** Autoridade Visual e de Produção v6.4.11, §7 (Raças e NPCs), §7.1 (Aparências regionais) e §8 (assinatura de Classe). A Bíblia Visual de Personagens v2.0 foi aposentada por ela.

A anatomia racial v2.0 continua obrigatória e vem da Bíblia Canônica §2 e §2.1.

### Direção visual especializada — Aparência Errante das Cinzas

**Arquivo vigente:** `ASTERION_APARENCIA_ERRANTE_DAS_CINZAS_FONTE_VISUAL_v1.3.md`

A v1.3 é a autoridade visual específica da Aparência regional **Errante das Cinzas**. Define identidade de coleção, variação de poses/olhares, famílias de armamento permitidas no escopo cosmético, materiais, fundos e QA do lote de 60 assets. Em seu escopo, prevalece sobre instruções genéricas da Matriz de Produção quando houver divergência, sem criar ou alterar mecânica, proficiência, inventário, Classe, Raça ou conteúdo regional.

### Direção visual — criaturas (Bestiário Canônico Visual)

**Arquivo vigente:** Bestiário Canônico Visual v2.1.3, conforme a Autoridade v6.4.11 §0.1. Esse arquivo não está no repositório. O `ASTERION_BESTIARIO_VISUAL_E_BIOMAS_v1.1.md` foi aposentado.

Define ecologia visual, anatomia, silhueta, materiais, escala, habitats, Variantes, Elites, criaturas de Masmorra e Chefes. Nas Regiões 1–2, mecânica e conteúdo continuam pertencendo às Fontes Regionais FINAL.

A v1.1 substitui a v1.0 para produção futura e acrescenta o dossiê visual canônico do **Guardião do Último Rastro**, preservando ambiguidade de identidade/origem e diferenciação obrigatória de Peregrino Calcinado, Custódio Sem Rosto, Guardião das Lápides, O Sem-Nome e Vigia Partido.

### Direção visual — ambientes

**Arquivo:** Autoridade Visual e de Produção v6.4.11, §5 (paletas e Locais regionais). O `ASTERION_AMBIENTES_LOCAIS_E_MASMORRAS_v1.0.md` foi aposentado.

Define identidade ambiental, arquitetura, materiais, função histórica, Locais, hubs, clímax, Masmorras, progressão visual e limites de spoiler.

### Especificação técnica de geração

**Arquivo:** instrução de geração no `ASTERION_GUIA_MIDJOURNEY_v1.2.0.md` (Autoridade §12). A Bíblia Técnica de Geração v1.1 não define mais o estilo visual; qualquer linguagem antiga de pixel art dentro dela está aposentada e subordinada à Autoridade Visual vigente.

Define **como renderizar** o conteúdo já autorizado: canvas, proporção, ilustração 2D, materiais, anatomia técnica, integridade de armas/focos, estados de pose, transparência, pós-processamento, nomenclatura e QA. Não cria Lore nem substitui as Bíblias especializadas.

### Controle operacional de produção

**Arquivo:** `ASTERION_MATRIZ_DE_PRODUCAO_VISUAL_v2.0.md`

Documento de produção, não Fonte de cânone. A v2.0 substitui a v1.3 e refaz as 10 âncoras raciais para anatomia v2.0, mantendo as 60 combinações Raça × Classe, armas, poses e fundos como estrutura operacional. Qualquer linha que conflite com Fonte autoritativa deve ser corrigida na Matriz, nunca na Fonte superior.

### Padrão global de Aparências temáticas (aposentado)

**Arquivo:** `ASTERION_PADRAO_GLOBAL_SKINS_TEMATICAS_v1.1.md`. Aposentado pela Autoridade Visual e de Produção v6.4.11 (§0.1). As Aparências seguem a Autoridade §7.1 e §8, e a anatomia racial v2.0 continua obrigatória.

### Direção visual especializada — Aparência Sobrevivente dos Vales

**Arquivo vigente:** `ASTERION_APARENCIA_SOBREVIVENTE_DOS_VALES_FONTE_VISUAL_v1.1.md`

A v1.1 substitui a v1.0 para incorporar anatomia racial v2.0 e referências documentais atualizadas; neste contêiner v2.0.1 também foi corrigido um carryover editorial indevido de exceções de armamento de `Errante das Cinzas`. `Sobrevivente dos Vales` segue as assinaturas globais de Classe; identidade regional e fundos permanecem.

### Guia operacional Raça × Classe

**Arquivo vigente:** `ASTERION_GUI_GERACAO_SKINS_RACA_CLASSE_v1.3.md`

A v1.3 substitui a v1.2 e exige que Classe e equipamento acomodem fisicamente chifres/orelhas/proporções raciais.

### Bundle Visual de recuperação

**Arquivo vigente:** `ASTERION_BUNDLE_VISUAL_CHATGPT_v2.0.md`

Espelho operacional dos documentos visuais vigentes para uso em Projeto ChatGPT. Não cria autoridade nova; em conflito prevalecem os documentos individuais acima.

### Contêiner visual do Projeto ChatGPT

**Arquivo vigente:** `ASTERION_CONSOLIDADO_RACAS_E_VISUAL_v2.0.2_PROJETO_FINAL.md`

Contêiner documental para economizar slots de Fontes do Projeto. Incorpora o índice de autoridade e as Fontes visuais especializadas, preservando a precedência interna de cada documento. Não cria mecânica, Lore ou conteúdo regional novo.

## Decisão visual vigente — legibilidade racial e anatomia v2.0

Para assets de seleção e personagens jogáveis, a identidade racial não pode depender apenas de postura, roupa ou texto. As cinco Raças possuem famílias fenotípicas recorrentes, com exceções possíveis por descendência mista. Assets de seleção usam o centro fenotípico; skins Raça × Classe preservam ao menos dois marcadores raciais fortes.

Fundos de seleção racial passam a usar motivos de herança próprios; fundos Raça × Classe combinam herança racial + função da Classe + adaptação regional quando aplicável. O mesmo fundo genérico de ruínas para todo o catálogo deve ser rejeitado.

## Regra para produção visual

Antes de gerar, refazer ou aprovar um asset:

1. localizar a entidade e o conteúdo na Fonte Mestra/Regional;
2. aplicar a Lore canônica e o gate de spoiler correspondente;
3. aplicar a Bíblia visual especializada do assunto;
4. aplicar a Fonte Visual/UI quando o asset pertencer a uma tela específica;
5. aplicar a Bíblia Técnica de Geração;
6. aplicar a Matriz de Produção quando houver âncora/linha correspondente;
7. reprovar assets com anatomia quebrada, objeto impossível, spoiler ou identidade visual contraditória mesmo que a atmosfera geral esteja boa;
8. não usar documentos antigos de prompts como autoridade quando divergirem das Fontes vigentes.

## Decisão visual aprovada em 06/10/2026 — arma-assinatura de Classe

Para as 60 Aparências padrão Raça × Classe, **toda skin deve exibir a arma-assinatura da Classe em leitura imediata**: Sentinela = arma de uma mão + escudo; Errante = duas armas curtas, preferencialmente uma em cada mão; Vigia = arco/besta; Tecelão = arma-foco de Trama; Oráculo = arma-foco simbólica/oracular; Luminar = cajado/bastão de combate-foco.

Estados `mãos livres`, Repouso ou Contemplação podem mudar a posição do armamento, mas não eliminar a assinatura. Tecelão, Oráculo e Luminar devem permanecer distinguíveis também pela linguagem formal de seus focos: técnico/Trama, simbólico/possibilidades e centrado/Luz, respectivamente.

As seis Classes da mesma Raça não podem reutilizar o mesmo traje-base como solução padrão. A diferenciação deve envolver arquitetura do torso, distribuição de equipamento, arma-assinatura e postura. Fundos monumentais genéricos repetidos — castelos, aquedutos, bandeiras e skylines épicos — devem ser rejeitados quando não vierem de fonte específica.

Esta decisão é **direção visual**, não regra mecânica de equipamento, proficiência, dano, inventário ou loadout.

## Decisão adicional aprovada no projeto

Em 20/09/2026 foi aprovada explicitamente a seguinte regra de estado inicial, necessária antes da primeira exposição de Vigor na HUD:

**Personagem novo inicia com Vigor cheio.** *(Atualizado em 2026-11-30: o máximo deixou de ser 100; ver "Decisão aprovada pelo autor — Vigor".)*

Esta é uma decisão aprovada pelo projeto e deve ser tratada como autoritativa para implementação até sua incorporação em futura consolidação textual da Fonte Mestra. Ela não altera:

- *(superado em 2026-11-30)* Vigor Máximo = 100, regeneração +1 a cada 14m24s e custos antigos de Vigor;
- reset das 06:00 não reabastece;
- regra de que Braseiro permanente não restaura Vigor.

## Decisão aprovada pelo autor — Vigor (2026-11-30)

O autor aprovou explicitamente a mudança do sistema de Vigor e autorizou alterar a regra canônica. Esta decisão **prevalece** sobre o GDD v1.7.1 §17 original, §18 (Ronda), §18.3 (Desbravar), §49.12, §49.15 e o resumo de Vigor, que foram **atualizados em paralelo** neste repositório para ficarem pareados com o código. Substitui também a decisão de 2026-09-20 ("Personagem novo inicia com 100 / 100 Vigor") e as linhas de Vigor 0 dos overrides de Flagelos e Terras do Ocaso acima.

- **Máximo por personagem:** `max_vigor = round(HP_base / 27 + AGI_base / 9)`, `ROUND_HALF_UP`, sem equipamento. **Fórmula alterada pelo autor no mesmo dia (variante A); a primeira versão era `HP_base / 20`.** HP e AGI base vêm de `class_stats(classe, nível)` (`domain/combat_math.py`), sem raça, equipamento, caminho ou talentos. Valores (Nv.1 → Nv.60): Sentinela 34 → 135, Errante 32 → 128, Vigia 32 → 129, Tecelão 31 → 123, Oráculo 32 → 130, Luminar 33 → 131 (Nv.1 → Nv.60). Personagem novo começa cheio.
- **Regeneração:** `+1` a cada 600 s (10 min), igual para todos, via função `regen_interval(personagem)` (hoje devolve 600).
- **Custo:** toda ação custa 1 Vigor — Caçada, Desbravar, Explorar, Masmorra, Evento Mundial, PvP e Flagelos. Masmorra a 1 é provisória (rebalancear depois). Deslocamento segue sem custo.
- **Vigor insuficiente (0) nunca bloqueia a ação.** Penalidade: XP ×0,5, Coroas ×0,5, chance de materiais e de outros drops ×0,5.
- **Poção de Vigor:** restaura 25% do `max_vigor`, **arredondado sempre para cima** (qualquer fração sobe); usável com qualquer Vigor abaixo do máximo (autor, 2027-01-02; antes só abaixo de 50%); 1 por ciclo diário às 06:00 America/Sao_Paulo.
- **Drop de Vigor (autor, 2027-01-02):** Poção / Odre por encontro: Comum 3% / 0,5%; Incomum 5% / 1%; Elite 15% / 3%; Chefe da Masmorra 40% / 8% (chefe da estrada igual); Flagelo 30% / 10%; Ruptura 30% / 8%. No Flagelo e na Ruptura, receita da Poção e do próximo Odre: 5% cada. O Odre que cai é o próximo degrau do personagem (até 10) e não repete se já estiver guardado. Vigor 0 corta a chance pela metade.
- **Detalhes confirmados pelo autor (2026-11-30):** Flagelos cobram 1 Vigor **por entrada** (não por ação de combate); PvP cobra 1 Vigor **por partida** (não por turno); Masmorra e Evento Mundial também **não bloqueiam** com Vigor 0 e pagam com a penalidade ×0,5 (a Masmorra consome na entrada o Vigor que existir, sem reembolso; a penalidade vale quando o Vigor era menor que o custo — ver Sincronização Masmorras v1.0).
- **Implementação da penalidade (escolhas técnicas, dentro da decisão acima):** Coroas e XP arredondam para cima; a chance de material/drop é sorteada por unidade, com 50% de sobreviver cada uma, usando a semente do conteúdo (resultado estável ao reabrir a tela). O bônus de Domínio do PvPvE continua só com Vigor cheio.
- **Caçada debita 1 Vigor sempre**, com vitória, derrota ou abandono. (Masmorra mantém a regra de reserva e liberação em falha.)
- **Ronda de Caça** foi removida pelo autor: as regras de Vigor dela saíram do GDD. A remoção do código da Ronda é feita pelo autor, fora desta tarefa.
- Implementação por etapas; enquanto o código não estiver alinhado, o `HANDOFF.md` marca o que ainda é o comportamento antigo.


## Decisão aprovada pelo autor — Gênero na criação de personagem (2026-11-13, reconfirmada em 2026-11-19)

O fluxo canônico de criação de personagem é:

**Nome → Gênero → Raça → Classe → Confirmação Final → Prólogo jogável "Cinzas na Estrada".**

- Gênero (Masculino ou Feminino) é uma escolha **obrigatória** da criação, entre Nome e Raça, e é revisável na Confirmação Final.
- A Fonte Mestra v1.7.1 e a Consolidação de Visual & UI v1.6.2 descrevem o fluxo sem Gênero. Nesse ponto específico, esta decisão as sobrepõe. Elas devem incorporá-la na próxima revisão.
- A especificação operacional do fluxo é `docs/specs/CHARACTER_CREATION_UI.md` (§45).
- **Não é válida** qualquer decisão anterior de remover Gênero da criação. Nenhuma implementação deve removê-lo.
- Esta decisão não define efeito mecânico de Gênero. Não altera Raça, Classe, números nem balanceamento.

## Regra para implementação

Antes de implementar um sistema:

1. localizar a regra estrutural/mecânica na Fonte Mestra;
2. localizar o conteúdo correspondente na Fonte Regional vigente quando for regional;
3. localizar a apresentação correspondente na Fonte Visual/UI;
4. aplicar decisões adicionais explicitamente aprovadas e registradas neste documento;
5. não inventar comportamento para preencher lacunas;
6. registrar conflito real em vez de escolher silenciosamente uma interpretação;
7. preservar IDs estáveis, idempotência, estado autoritativo, transações e `ruleset_version` onde aplicável.

## Snapshot de implementação histórico — criação e primeiro combate

As seções de implementação abaixo foram preservadas como registro operacional e não substituem as Fontes oficiais vigentes nem o snapshot mais recente de `REPASSE_TECNICO.md`.

O fluxo implementado permanece:

`/start → nome → raça → classe → confirmação final → prólogo Cinzas na Estrada → Cão Cinéreo`

O primeiro encontro continua com:

- Cão Cinéreo Nv.1, Comum, Predador;
- 244 HP / 50 ATQ / 45 DEF / 56 AGI;
- tutorial Atacar/Defender/primeira Arte;
- 320 XP fixos;
- 0 Vigor consumido;
- sem Saque/Coroas/Materiais;
- suppress do bônus adicional de 1% de primeira observação nesta ocorrência.

A implementação histórica do combate foi instanciada sob `gdd-1.4.2-baseline-1.0`. Patches não devem reescrever silenciosamente combates ativos. Combates antigos devem continuar reprodutíveis no ruleset armazenado; novas instâncias/transições seguras devem adotar a Fonte Mestra vigente.

## Snapshot histórico — primeiro Braseiro e fim do Prólogo

Após a vitória do tutorial:

- o personagem chega ao **Braseiro da Estrada**, primeiro Braseiro permanente das Terras do Ocaso;
- ele já aparece como **Descoberto**; não existe `[Ativar Braseiro]` nesse passo;
- `[Descansar]` restaura HP a 100% e remove estados comuns de combate;
- Braseiro permanente não restaura Vigor;
- não existe segunda tela de “Braseiro ativado”;
- concluir esse passo encerra o Prólogo;
- registrar idempotentemente o Feito **Cinzas na Estrada** (sem cosmético);
- iniciar automaticamente a Missão Principal **P1 — Vozes na Estrada**;
- abrir diretamente o Menu Principal;
- no primeiro Menu, o personagem está em **Terras do Ocaso · Estrada das Cinzas**, Nv.1, com **320 / 4.800 XP**;
- por decisão aprovada do projeto, o personagem inicia com Vigor cheio (era 100 / 100; máximo variável desde 2026-11-30).

A especificação focada histórica da implementação desse limite está em `docs/specs/PROLOGUE_BRAZIER_MENU_V1.4.3_TDO_V1.0.1.md`. Ela permanece como registro do PR que implementou o bloco e não substitui as Fontes vigentes para conteúdo posterior.

## Snapshot histórico — P1 Vozes na Estrada

A Fonte Regional v1.0.13 e a Fonte Visual/UI de 2026-10-04 eram as referências vigentes para P1 naquele momento. O fluxo abaixo é uma nota de implementação preservada como snapshot histórico e não substitui as autoridades atuais definidas acima.

O fluxo autoritativo é:

`Menu pós-Prólogo → Seguir pela Estrada → Pegadas na Cinza → Sulcos Recentes → Cão Cinéreo roteirizado → Refúgio do Ocaso → Alda Veyr → Oren Cal → Braseiro do Refúgio → conclusão de P1`.

Regras essenciais para a próxima implementação:

- os dois sinais são fixos e persistentes;
- o encontro da Etapa 3 usa **Cão Cinéreo Nv.1, Comum, Solo, sem Variante**, fora do pool normal de Caçada;
- o combate usa HUD normal, sem máscara pedagógica;
- esse encontro concede `0 XP` de inimigo, `0 XP` adicional de primeira observação e nenhuma recompensa econômica própria;
- derrota retorna ao **Braseiro da Estrada**, mantém P1 na Etapa 3 e permite nova tentativa com novo encontro;
- reconnect de tentativa ainda ativa retoma o mesmo encontro;
- Refúgio, Alda, Oren e Braseiro do Refúgio são registrados na ordem definida pela Fonte Regional;
- `[Ativar Braseiro]` não equivale a `[Descansar]` e não restaura HP;
- concluir P1 concede uma única vez `2.400 XP`, `120 Coroas`, `1 Ferro de Fuligem` vinculado e `1 Couro Escoriado` vinculado;
- no mesmo commit de conclusão são liberados Caçada Manual e Desbravar na Estrada; Ronda continua dependente da primeira vitória manual válida posterior;
- no fluxo normal, o Menu pós-P1 fica em **Refúgio do Ocaso**, Nv.1, `2.720 / 4.800 XP`, sem reapresentar P1 como ativa;
- a UI separa detalhe oficial da Missão de telas contextuais e usa `[Ver Objetivo]` apenas como navegação sem mutação;
- callbacks antigos, reconnect e outro dispositivo sempre reconstroem a partir do estado persistido.

A implementação jogável de P1 foi integrada ao `main` no commit squash `bc45b2746e4cf5666134d39291fa32a6cdac524e` (PR #10). A especificação técnica de P1 permanece como registro histórico em `docs/specs/P1_VOZES_NA_ESTRADA_V1.4.3_TDO_V1.0.2.md`.

## Próximo bloco aprovado — snapshot histórico

O plano abaixo descreve uma etapa anterior do desenvolvimento. Use `REPASSE_TECNICO.md` para o estado de implementação e próximos passos registrados mais recentemente.

O próximo bloco de produção parte do estado pós-P1 e implementa **Travessia Refúgio ↔ Estrada + Caçada Manual Solo + familiaridade da Ronda + Desbravar da Estrada**, sem iniciar ainda a execução automática da Ronda, Caçada em Grupo, P2/S1 ou outro Local.

A especificação técnica focada está em `docs/specs/ROAD_HUNT_EXPLORE_V1.4.3_TDO_V1.0.2.md`.

Para este bloco, esse documento também registra as decisões adicionais já aprovadas e ainda pendentes de consolidação textual nas Fontes: materialização global de Equipamento/Runa de Saque; identidade regional de Materiais; textos/registro de Desbravar; UI pós-combate/exploração; IA PvE normal; Ação Preparada; e pacotes Hemorrágico/Venenoso. Essas decisões são autoridade de implementação **somente no escopo explicitamente fechado pela especificação** e não autorizam reabrir balanceamento ou extrapolar para conteúdo não coberto.

---

## Nota de escopo do pacote essencial

Este consolidado é suficiente como autoridade de **design, Lore, direção visual e produção de assets** quando usado com Fonte Mestra, Fontes Regionais e Visual/UI do pacote essencial. Referências históricas a `REPASSE_TECNICO.md` e referências de implementação a `docs/specs/OPTIONAL_SIDE_QUEST_BOSSES_V2.md` permanecem externas: elas não foram fornecidas neste conjunto e não são reconstruídas por inferência. Para tarefas estritamente de estado de código/implementação ou da regra técnica específica de Chefe opcional de S18, anexar a especificação correspondente.

---

---

#### Override regional — Braseiros do Desbravar (decisão do autor, 2026-12-01)

> **Override regional — Braseiros do Desbravar.** Por decisão do autor (2026-12-01), os três Braseiros encontrados pelo Desbravar (Vento Morto, Galhos Mortos e Poente) deixam de ser descobertas únicas e passam a ser **repetíveis**. Cada um continua registrando o Braseiro para o personagem, que pode Descansar nele sempre que quiser. Só a **primeira** descoberta dá XP; as seguintes não dão XP. O peso no sorteio dos Braseiros sobe de 50 para 100 (a porcentagem exata é decisão do próprio código, ver `domain/road.py`). Nada além disto é sobrescrito; a Cripta, as Galerias e as demais descobertas seguem como estão.


---

#### Remoção de missões e locais — decisão do autor (2026-12-02)

> **Remoção de missões e locais.** Por decisão do autor (2026-12-02), saem do jogo as **missões principais P1–P36** e as **missões secundárias S1–S36**, com todo o seu código, tela e fluxo. As missões serão refeitas no futuro, por nova decisão do autor. Até lá, nenhuma fonte deste índice vale como regra de jogo para P1–P36 e S1–S36; as seções que as descrevem (inclusive os Overrides de Coop de Missão, Legado e Contratos que citam essas missões) ficam **suspensas** nessa parte.
>
> **Locais.** Somem os locais que não são cidade. Permanecem o **Refúgio do Ocaso** e os hubs de região já definidos no código (`MAP_REGION_HUBS`, `domain/road.py`): Vigília (VDE), Posto (Nareth), Porto (Várzeas), Abrigo (Altos) e Último Refúgio (Confins). Não há mais "Estrada das Cinzas" como local; ela só aparece como texto de Desbravar, se a nova implementação mantiver.
>
> **Desbravar.** Continua existindo, sem depender de nenhuma missão. Fica disponível no Refúgio e nos hubs, e gera eventos aleatórios, com ênfase em lutas. Os percentuais de sorteio seguem o código existente, sem números novos.
>
> **Prólogo.** Permanece como entrada do personagem. Não é missão principal nem secundária, e não é afetado por esta decisão.
>
> **Banco de dados.** Nenhuma migration é criada. Registros antigos de missões e locais ficam no banco, sem uso. Nada já existente é apagado. Esta seção não autoriza migration destrutiva.
>
> Nada além disto é sobrescrito. As Fontes Mestra e Regionais continuam como referência para o restante do jogo.


---

#### Encontro entre jogadores no Desbravar (PvPvE) — decisão do autor (2026-12-22)

> **Caçada e Ronda.** Não estão mais no jogo; o código e as telas delas saem. As tabelas antigas ficam no banco, sem uso, e nada é apagado.
>
> **Onde vale.** Por enquanto, só nas Terras do Ocaso, de propósito: é a base que o autor vai replicar nas outras Regiões.
>
> **Busca.** Quando o sorteio do Desbravar traz um encontro, o jogador vê uma busca narrada por até **10 segundos** (decisão do autor de 2026-12-23; antes 20). A barra anda sozinha, sem botão para pular, e a busca só abre quando outro jogador compatível desbravou a Região há pouco (2 minutos, proposta técnica a confirmar). Sem rival, o Desbravar continua com o resultado que já estava sorteado.
>
> **Quem enfrenta quem.** Solo enfrenta solo. Grupo enfrenta grupo, mesmo com tamanhos diferentes. Grupo contra solo continua em aberto. A faixa de nível da Região vale de forma **oculta**: a tela nunca a mostra.
>
> **Luta.** Rodadas simultâneas de **30 segundos**, como na Arena; quem se ausenta por 2 rodadas seguidas ou 3 no total perde. Se os dois se ausentam, ninguém vence. O vencedor vê a tela de vitória e só depois enfrenta a presa; se sair por ela, deixa a presa para trás, sem recompensa e sem gastar Vigor.
>
> **Grupo.** O Grupo **pode desbravar** (substitui a regra da Fonte Mestra de que o Desbravar é solo). Entra na etapa 2, depois do encontro 1x1.
>
> **Em aberto.** Marca de PK e a recompensa por derrotar um jogador marcado ainda não têm números; não implementar antes da decisão do autor.

---

## Arena da Vigília e Arena de Duelo (decisões do autor, 2026-12-22)

- **Primeira janela da Vigília:** 11:00 às 12:00 (Brasília). Vale sobre o `12:00 às 13:00` dos
  moldes da Fase C3. A segunda janela segue 19:00 às 20:00.
- **Fila:** sair da fila é livre. Sem Confirmação de Entrada (2026-12-04) não há Recarga de fila.
- **Times (2x2 a 4x4):** Rendição ou ausência (AFK) tiram só aquele jogador; o time segue e
  perde quando não sobrar ninguém.
- **Duelo por nome:** removido; o 1x1 da Arena de Duelo o substitui.

## PvP com turnos simultâneos e fim do bloqueio (decisões do autor, 2026-12-22)

- Vale para todo PvP (Arena da Vigília e Arena de Duelo, 1x1 a 4x4): 30 segundos por rodada,
  todos escolhem, e a rodada resolve por Agilidade. Quem cai antes da própria vez não age;
  Defender vale a rodada inteira; quem não escolhe perde a vez (2 faltas seguidas ou 3 no
  total removem por ausência).
- Classificação e Salão da Vigília mostram 8 jogadores por tela; o Salão continua Top 10.
- Não existe mais bloqueio entre jogadores. Os registros antigos ficam no banco, sem efeito.
