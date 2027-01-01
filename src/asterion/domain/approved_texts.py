"""Emoji e descrição aprovados de Runas, Materiais e Consumíveis.

Tabelas de dados: o texto vem do autor. Nas descrições de Consumíveis, ``**…**`` marca o trecho em negrito. Três Runas receberam o ajuste de
ambientação aprovado (Vento Aberto, Prumo Firme e Sangria). Os Núcleos e os materiais de
Flagelo trazem a origem no fim da descrição.
"""

# ruff: noqa: E501  (tabelas de dados: uma linha por item)

from __future__ import annotations

# Runa (nome exibido) → (emoji, descrição)
RUNE_TEXTS: dict[str, tuple[str, str]] = {
    "Ferrão de Brasa": ("🔥", "Uma farpa de brasa presa no engaste, ainda quente de um fogo que ninguém viu acender. Foi colhida na fuligem das Terras do Ocaso. Quem a carrega sente cada golpe sair mais pesado."),
    "Lápide Cinzenta": ("🛡️", "Pedra lisa e fria, cortada de uma lápide sem nome nas Terras do Ocaso. Quem a porta sente o corpo firme, como se o Ocaso o tivesse ensinado a aguentar o que vem."),
    "Rastro do Andarilho": ("👣", "Marca gasta de passos que seguiram adiante quando outros ficaram para trás. A terra queimada do Ocaso ainda guarda pegadas iguais. Quem a leva pisa mais leve, como quem já aprendeu a não ser alcançado."),
    "Olho da Fresta": ("👁️", "Um olho entalhado que espia por uma fresta entre a fuligem e o resto do mundo. Aprendeu a vigiar nas Terras do Ocaso, onde piscar custa caro. Quem a porta enxerga o ponto fraco do inimigo meio instante antes dos outros."),
    "Agouro Rubro": ("🩸", "Um sinal vermelho que os velhos do Ocaso diziam anunciar o golpe certo. Não promete sorte alguma. Dá a quem a porta a sensação de que a lâmina vai encontrar o lugar fundo."),
    "Lume Teimoso": ("❤️", "Uma chama pequena que se recusa a apagar, mesmo sem lenha. Nasceu no Ocaso. Quem a porta sente o corpo resistir além do que deveria."),
    "Sombra Esquiva": ("🌫️", "Uma sombra que chega um passo antes do dono e sai do caminho primeiro. Nasceu entre a cinza das Terras do Ocaso. Quem a porta sente os golpes passarem de raspão."),
    "Portão de Fuligem": ("🚪", "Um portão pequeno, negro de fuligem, que se fecha na hora em que o golpe chega. No Ocaso, sobreviver começa por saber se fechar. Quem a porta sente uma guarda que não cede."),
    "Acúleo": ("🗡️", "Um espinho duro, arrancado de um tronco que o Vale já tinha dado por morto. Ainda fere, e fere melhor quando bem engastado. Quem o porta sente a ponta mais pesada em cada ataque."),
    "Carapaça Velha": ("🪵", "Casca grossa de árvore antiga dos Vales, endurecida por estações que ninguém contou. Quem a porta sente-se coberto por algo que já resistiu a muito mais."),
    "Salto das Copas": ("🐿️", "Um fio de resina e folha seca, de quem aprendeu a se mover por cima das raízes dos Vales. Quem a porta sente o corpo leve e ágil, como se o chão nunca fosse o único caminho."),
    "Nó Certeiro": ("🎯", "Um nó de madeira escura dos Vales, apertado com precisão de caçador. Quem o porta sente a mão firme e acha o ponto onde a lâmina entra."),
    "Presa da Forca": ("🪤", "Um dente guardado de uma caçada dos Vales que acabou mal para a presa. Quem a porta sente a frieza de quem sabe golpear fundo e não errar o momento."),
    "Seiva Negra": ("💧", "Seiva escura que escorre devagar de uma árvore doente dos Vales e ainda assim sustenta o tronco. Quem a porta sente a vida se agarrar ao que sobra, teimosa."),
    "Bruma Funda": ("🌁", "Bruma densa que se acumula no fundo dos Vales e esconde quem passa por ela. Quem a porta sente os golpes procurarem um corpo e encontrarem só vapor."),
    "Raiz Mestra": ("🌿", "A raiz principal, a que segura o resto quando o vento vem forte, arrancada dos Vales. Quem a porta sente-se ancorado e aguenta o golpe de frente."),
    "Lança do Meridiano": ("🔱", "Uma ponta fina, alinhada ao meridiano que cruza Nareth. Quem a porta sente o golpe seguir numa linha reta, sem desvio e sem hesitação."),
    # Ajuste aprovado: "mesmo quando as linhas de Nareth deixam de concordar".
    "Prumo Firme": ("⚖️", "Um peso de prumo de Nareth que não balança, mesmo quando as linhas de Nareth deixam de concordar. Quem o porta sente o corpo a prumo, difícil de derrubar."),
    # Ajuste aprovado: "nem abrigo" no lugar de "nem sombra".
    "Vento Aberto": ("🌄", "Um sopro guardado do horizonte, onde Nareth não tem parede nem abrigo. Quem a leva se move como quem tem espaço de sobra e nada a prendê-lo."),
    "Marco Zero": ("📍", "Um marco de pedra de onde as distâncias de Nareth são medidas. Quem o porta sente clareza fria: sabe onde está o alvo e onde está ele mesmo."),
    "Estrela Distante": ("⭐", "Uma luz fria de Nareth, tão longe que só a vê quem espera. Quem a porta sente a paciência de quem sabe que, quando o golpe chega, chega no ponto exato."),
    "Tenda Antiga": ("⛺", "Retalho de uma tenda de viajantes que atravessaram Nareth e não voltaram todos. Ainda guarda um pouco de abrigo, e quem o porta sente-se menos exposto."),
    "Miragem": ("🏜️", "Uma imagem trêmula de um corpo que não está onde parece estar, nascida em Nareth. Quem a porta sente o inimigo errar o lugar e acertar o ar."),
    "Muro de Eixo": ("🏛️", "Um trecho de muro do eixo de Nareth, o ponto de que todo o resto depende. Quem o porta sente-se sólido, e o primeiro impacto não o faz ceder fácil."),
    "Rompe-Dique": ("🪓", "Uma cunha de ferro feita para arrombar o dique quando a água já passou do limite. Nas Várzeas, tudo o que foi contido acaba saindo de uma vez. Quem a porta sente a pressão acumulada pronta para estourar."),
    "Comporta": ("🚧", "Uma comporta de metal escurecido, forjada para segurar a água por mais tempo do que deveria. Nas Várzeas, resistir é questão de contenção. Quem a porta se sente um muro que ainda não cedeu."),
    "Junco Ligeiro": ("🎋", "Um junco fino que se curva com a correnteza e volta inteiro. Cresce nas Várzeas, onde quem cede no momento certo não quebra. Quem o porta se move leve, sem lutar contra a água."),
    "Lanceta": ("💉", "Uma lâmina pequena de triagem, usada para decidir onde cortar e onde poupar. Quem a porta sente a frieza de escolher o ponto exato do golpe."),
    # Ajuste aprovado: sem atribuição cultural às Várzeas.
    "Sangria": ("🩸", "O corte de emergência, feito quando já não há outra saída. Quem a porta sente um golpe raro, mas fundo quando acerta."),
    "Sutura": ("🧵", "Um fio grosso, passado pela carne aberta para fechar o que o golpe abriu. Nas Várzeas, aguentar é remendar a tempo. Quem a porta sente o corpo se costurar de volta durante a luta."),
    "Correnteza": ("🌊", "A água que corre pela margem e não deixa o golpe firmar no mesmo lugar. Quem a porta escorre entre os ataques, sempre um passo fora de alcance."),
    "Eclusa": ("⚙️", "Uma eclusa de engrenagem pesada, que abre e fecha no tempo certo. Quem a porta sente o golpe bater no ferro e não passar."),
    # --- Grau V (Altos Cinéreos), textos aprovados pelo autor ---
    "Contrapeso Mudo": ("⚖️", "Um peso de basalto preso a um cabo curto, pendurado para equilibrar uma carga que já não existe. Nos Altos, o que cai de um lado sobe do outro. Quem o porta sente o equilíbrio voltar a seu favor."),
    "Contraforte Velho": ("🧱", "Um trecho de pedra escorada na rocha, como os nichos antigos onde o Abrigo do Peso se segura. Quem o porta resiste porque o resto da estrutura resiste junto."),
    "Cornija Estreita": ("🌉", "Uma lasca de borda de rocha, estreita como as trilhas da Escarpa da Cinza. Quem a porta aprende a andar onde só cabe um passo e sente o equilíbrio firme sob os pés."),
    "Leitura de Carga": ("📖", "Uma placa riscada com marcas de prioridade, lida pelos Leitores de Ordem antes de cada passagem. Quem a porta enxerga qual ponto aguenta e qual vai ceder."),
    "Cabo Tenso": ("🪢", "Um trecho de cabo esticado até o limite, que canta antes de ceder. Quem o porta sente o instante exato em que a tensão chega ao máximo e o golpe deve cair."),
    "Nicho do Peso": ("🏔️", "Um nicho de pedra escavado num contraforte, estreito, mas fundo o bastante para esconder um corpo do vento. No Abrigo do Peso, o que protege também sustenta. Quem o porta se sente abrigado e firme."),
    "Vento da Escarpa": ("🌬️", "Um sopro frio que desce pelos paredões da Escarpa da Cinza e leva a cinza embora. Quem o porta sai do caminho antes de o golpe chegar."),
    "Escora Firme": ("🛡️", "Uma viga de pedra e ferro encaixada na parede para segurar o que pende. Não ataca nem se move: apenas não cede. Quem a porta sente a firmeza de quem não vai cair."),
    # --- Grau VI (Confins do Véu), textos aprovados pelo autor ---
    "Marco Duplo": ("📍", "Uma placa de referência cravada em dois pontos ao mesmo tempo, com a mesma marca nos dois. Quem a porta golpeia na linha que os dois marcos concordam em chamar de reta."),
    "Resguardo Conferido": ("🛡️", "Uma placa de verificação pregada duas vezes, com a mesma marca nas duas. Nos Confins, o que foi conferido por mais de uma testemunha aguenta mais. Quem a porta se sente guardado por uma certeza dupla."),
    "Passo Verificado": ("🥾", "A marca de um passo que foi dado e conferido depois, na ida e na volta. Quem a porta cruza trechos em que a estrada e a memória discordam, sem perder o rumo."),
    "Testemunha Dupla": ("👁️", "Um registro assinado por duas testemunhas que não se conheciam. Quem o porta confia no que vê, porque alguém, em outro lugar, viu o mesmo."),
    "Fenda do Limiar": ("⚡", "Uma falha estreita num fragmento de pedra, de onde a estabilidade do lugar já cedeu. O golpe que acerta ali encontra o ponto mais fraco que o objeto tinha. Não é um portal."),
    "Estado Mantido": ("🕯️", "Um objeto que continua o mesmo, apesar de os registros dizerem que ele já deveria ter mudado. Nos Confins, permanecer é uma forma de resistir. Quem o porta sente a teimosia do que não se desfaz."),
    "Rota Ausente": ("🌫️", "Um pedaço de mapa que mostra um caminho onde a fundação não confirma nenhum. O golpe procura o alvo onde ele estava registrado, e o alvo já não está lá."),
    "Volta Conferida": ("↩️", "A marca de uma equipe que saiu e voltou, anotada nos dois registros. Quem a porta sente o golpe bater no que já foi confirmado e não passar."),
}

# Consumível (família) → (emoji, descrição)
CONSUMABLE_TEXTS: dict[str, tuple[str, str]] = {
    "healing": ("❤️‍🩹", "Um frasco de vidro grosso, selado com cera escura. O líquido é vermelho e espesso, com cheiro de ferro e erva amarga. Desce queimando, e por um instante a carne aberta lembra como se fechar. Em combate, **recupera 22% do seu HP Máximo** (nunca mais do que o HP que falta). Age só sobre você."),
    "purification": ("🧪", "Uma essência clara, quase sem cheiro, guardada em vidro fino. Ela procura o mal que ainda se agarra ao corpo e o dissolve devagar. Limpa o que corrompe a ferida e deixa o corpo começar a fechá-la. Em combate, **remove 1 efeito negativo removível de você** (de um efeito acumulável, remove 1 Acúmulo) **e cura 10% do HP Máximo**."),
    "antidote": ("🧪", "Um preparo amargo, de gosto metálico, feito para quem já sente o veneno correr nas veias. Corta o mal pela raiz antes que ele termine o trabalho. O fogo e o sangue que escorrem também cedem a ele. Em combate, **remove de você 1 efeito de dano contínuo (Veneno, Sangramento ou Queimadura) escolhido, com todos os seus Acúmulos, e cura 10% do HP Máximo**."),
    "vigor": ("🧪", "Uma infusão escura e forte, servida morna. Não fecha ferida, mas devolve o fôlego a quem já cansou de caminhar. Serve para a estrada, não para a luta. Só pode ser usada fora de combate e com o Vigor abaixo da metade do máximo; **recupera 25% do seu Vigor máximo**, arredondado para cima."),
    "protection": ("🧪", "Um tônico grosso que endurece a pele e firma os ossos por um instante curto. A proteção não se vê, mas o golpe seguinte chega mais fraco. Dura pouco e não perdoa descuido. Em combate, **cria em você uma Barreira de 20% do seu HP Máximo por 2 turnos**."),
    "dispeller": ("🧪", "Um pó volátil, lançado contra o inimigo antes que ele o perceba. Desfaz o que o sustenta, seja uma proteção ou um fortalecimento. O que foi erguido com esforço se desmancha no ar. Em combate, **remove 1 efeito positivo removível de 1 inimigo** (de um efeito acumulável, remove 1 Acúmulo). Efeitos protegidos ou não removíveis não podem ser escolhidos."),
    "warding": ("🧪", "Um preparado de uso único, de cheiro seco, que se bebe antes do perigo e não depois. Guarda o corpo contra a primeira influência hostil que o alcançar. O golpe ainda fere, mas o mal que viria com ele não se firma. Em combate, por 2 turnos, **bloqueia 1 efeito negativo removível que tentaria atingir você**; o dano do golpe continua normalmente. Não bloqueia Controle Rígido, fases, mecânicas fixas ou efeitos protegidos."),
}

# Material (id) → (nome exibido, emoji, descrição).
# Núcleos e materiais de Flagelo: emoji e descrição da lista aprovada dos Flagelos, com a
# origem ao fim do texto.
MATERIAL_TEXTS: dict[str, tuple[str, str, str]] = {
    # --- Terras do Ocaso ---
    "material.tdo.ferro_de_fuligem": ("Ferro de Fuligem", "🧲", "Ferro bruto, enegrecido pela fuligem das Terras do Ocaso. Recolhido de sucata e ruínas da região, ainda guarda o cheiro de fogo antigo. Serve de matéria-prima para a forja, como nas peças de Fuligem do Ferreiro."),
    "material.tdo.couro_escoriado": ("Couro Escoriado", "🐗", "Couro curtido pelo uso e marcado por arranhões fundos. Foi tirado das criaturas que rondam as Terras do Ocaso. Conserva resistência suficiente para os trabalhos de couro."),
    "material.tdo.erva_cinzenta": ("Erva Cinzenta", "🌾", "Erva pálida, colhida em solo coberto de cinza nas Terras do Ocaso. Cresce onde pouca coisa resiste. Entra no preparo de remédios e no ofício de alquimia."),
    "material.tdo.residuo_ocaso": ("Resíduo do Ocaso", "⚱️", "Resíduo condensado das forças que atravessam as Terras do Ocaso. Ele é recolhido ao fim da jornada pela região, até nos destroços do Prólogo. Complementa o ferro e outros materiais nos trabalhos de ofício."),
    "material.tdo.catalisador_elite_i": ("Catalisador de Elite I", "🧪", "Componente raro, extraído de criaturas formidáveis das Terras do Ocaso. Não se encontra nos adversários comuns. Serve de catalisador em trabalhos de forja avançados."),
    "material.tdo.fragmento_aprimoramento_i": ("Pó de Têmpera I", "✨", "Lasca de poder condensado, moída até virar pó fino. É o Pó de Têmpera da Região das Terras do Ocaso. Serve para reforçar equipamentos durante o Aprimoramento."),
    "material.tdo.nucleo_cripta_ocaso": ("Brasa Sepulcral", "⚰️", "Uma brasa escura do tamanho de um punho, fria por fora, que guarda um fio de calor no centro. Cheira a cinza de ossário e a pedra úmida. Nada nela diz a quem pertencia o fogo. Núcleo da Cripta do Ocaso, na primeira Masmorra das Terras do Ocaso. Sai do fundo do complexo funerário, onde ficam os nomes apagados e o Sem-Nome. A Cripta não prova pós-vida, e este núcleo também não."),
    "material.tdo.nucleo_galerias_vigia": ("Lanterna Morta", "🏮", "Uma lente de vidro fosco presa a uma armação de metal envelhecido, apagada há muito tempo. Se a luz volta por um instante, é por pouco, e some sem explicação. Ainda parece vigiar a direção de onde veio. Núcleo das Galerias do Vigia, rede asteriana de guarda e contenção sob as Ruínas do Vigia. Sai do fim das Galerias, onde os protocolos defensivos continuam sem demanda. Não há prova de que eles tenham consciência."),
    "material.tdo.nucleo_vigia_partido": ("Olho Partido", "👁️", "Um disco de vidro escuro, trincado ao meio, que parece olhar mesmo quebrado. Uma rachadura o atravessa como uma pálpebra mal fechada. Os guardas do Refúgio o chamam de resto de uma vigília que não terminou. Núcleo do Vigia Partido, Chefe regional das Terras do Ocaso, retirado da Câmara do Poente quando ele cai. O Vigia é um complexo de guarda e contenção. O núcleo não indica quem ou o que era."),
    # --- Vales dos Enforcados ---
    "material.vde.ferro_enredado": ("Ferro Enredado", "🔩", "Ferro bruto, preso entre raízes e cordas apodrecidas nos Vales dos Enforcados. Sai da terra úmida marcado pelo ambiente. Ainda serve para trabalhos de forja."),
    "material.vde.couro_musgoso": ("Couro Musgoso", "🧤", "Couro curtido pelo uso e coberto de musgo nos Vales dos Enforcados. As criaturas que o vestiam vivem entre troncos e umidade. Conserva resistência suficiente para os trabalhos de couro."),
    "material.vde.erva_de_turfa": ("Erva de Turfa", "🍀", "Erva escura, colhida na turfa encharcada dos Vales dos Enforcados. Brota em terreno difícil, onde o chão engole quem pisa errado. Serve ao preparo de remédios e ao ofício de alquimia."),
    "material.vde.resina_enredada": ("Resina Enredada", "🍯", "Resina espessa, colhida de plantas retorcidas dos Vales dos Enforcados. Escorre devagar e gruda em tudo o que toca. Pode ser usada em preparos e acabamentos."),
    "material.vde.catalisador_elite_ii": ("Catalisador de Elite II", "⚗️", "Componente raro, extraído de criaturas formidáveis dos Vales dos Enforcados. Poucos adversários o carregam. Serve de catalisador em trabalhos de forja avançados."),
    "material.vde.fragmento_aprimoramento_ii": ("Pó de Têmpera II", "🌟", "Lasca de poder condensado, moída até virar pó fino. É o Pó de Têmpera da Região dos Vales dos Enforcados. Serve para reforçar equipamentos durante o Aprimoramento."),
    "material.vde.nucleo_matriarca_das_raizes": ("Semente Mãe", "🌳", "Um caroço denso e pesado, coberto de fibras finas que ainda se mexem devagar. Não germina, mas também não seca. Dizem que o Vale o reconhece onde quer que ele esteja. Núcleo da Matriarca das Raízes, Chefe regional dos Vales dos Enforcados, tirado do Berço da Matriarca quando a zona cede. Marca a convergência de raízes, solo e estruturas naquele ponto."),
    "material.vde.nucleo_fosso_raizes": ("Raiz Funda", "🕳️", "Um feixe de raízes finas e negras, enrolado sobre si mesmo. Está frio e úmido, e as pontas mostram até onde a raiz desceu. Quem o segura sente o peso do vazio abaixo. Núcleo do Fosso das Raízes, fenda sob a Mata Suspensa onde raízes e passarelas cruzam o vazio. Sai do fundo da fenda, depois de O Que Pende."),
    "material.vde.nucleo_no_antigo": ("Nó Vivo", "🪢", "Um nó de raiz e fio antigo, apertado de um modo que ninguém consegue repetir. Desatá-lo não parece possível, e cortá-lo parece errado. Continua firme, como se ainda houvesse carga a segurar. Núcleo do Santuário do Nó Antigo, estrutura asteriana semiafundada e invadida por raízes. Santuário é nome moderno e não prova nada religioso. Sai de dentro, depois do Guardião do Nó Antigo."),
    # --- Planícies de Nareth ---
    "material.nareth.bronze_de_marco": ("Bronze de Marco", "🥉", "Bronze resistente, recolhido de marcos e estruturas antigas das Planícies de Nareth. O tempo o escureceu, mas não o venceu. Pode ser fundido para trabalhos de forja."),
    "material.nareth.couro_de_horizonte": ("Couro de Horizonte", "🐂", "Couro curtido pelo vento e pelas longas distâncias das Planícies de Nareth. Foi tirado das criaturas que cruzam a região aberta. Conserva resistência suficiente para os trabalhos de couro."),
    "material.nareth.erva_de_vento": ("Erva de Vento", "🌾", "Erva fina e seca, colhida ao vento das Planícies de Nareth. Vergam sem quebrar, mesmo nos ventos mais duros. Serve ao preparo de remédios e ao ofício de alquimia."),
    "material.nareth.po_de_eixo": ("Pó de Eixo", "🪨", "Pó fino, recolhido de ruínas e estruturas antigas das Planícies de Nareth. Resta de peças que um dia giraram. Pode ser aproveitado em trabalhos de ofício."),
    "material.nareth.catalisador_elite_iii": ("Catalisador de Elite III", "🔮", "Componente raro, extraído de criaturas formidáveis das Planícies de Nareth. Poucos adversários o carregam. Serve de catalisador em trabalhos de forja avançados."),
    "material.nareth.fragmento_aprimoramento_iii": ("Pó de Têmpera III", "💫", "Lasca de poder condensado, moída até virar pó fino. É o Pó de Têmpera da Região das Planícies de Nareth. Serve para reforçar equipamentos durante o Aprimoramento."),
    "material.nareth.nucleo_galerias_meridiano": ("Agulha Cega", "🗺️", "Uma agulha de bússola sem ponta marcada, que gira devagar e depois para sem apontar nada. Ao redor dela, qualquer mapa parece ter um erro pequeno. Cartógrafos a mantêm longe das mesas de trabalho. Núcleo das Galerias do Meridiano, infraestrutura subterrânea de distribuição e referência de Nareth. Sai da parte mais funda, onde os circuitos voltam ao mesmo eixo, depois de O Que Retorna. Não se confirma loop temporal consciente."),
    "material.nareth.nucleo_observatorio_afundado": ("Lente Submersa", "🔭", "Uma lente grossa, de borda gasta, ainda úmida de uma água que nunca seca. Quem olha por ela vê o chão inclinado em outro ângulo. A mesma lente, noutra mão, mostra o ângulo certo. Núcleo do Observatório Afundado, setor inferior de calibração de Nareth, inclinado e parcialmente soterrado. Sai de lá depois do Guardião da Referência. Não é observatório astronômico."),
    "material.nareth.nucleo_arconte_invertido": ("Coroa Invertida", "🔻", "Um aro de metal escuro, com as pontas voltadas para dentro. Cabe numa cabeça só se for virado ao contrário. As marcas gravadas no aro concordam e discordam entre si. Núcleo do Arconte Invertido, Chefe regional das Planícies de Nareth, retirado da Câmara do Arconte, centro de coordenação hoje ocupado por referências contraditórias."),
    # --- Várzeas Carmesins ---
    "material.varzeas.ferro_de_salmoura": ("Ferro de Salmoura", "⚓", "Ferro bruto, corroído pela salmoura das Várzeas Carmesins. Sai do lodo marcado pelo ambiente de onde foi recolhido. Ainda serve para trabalhos de forja."),
    "material.varzeas.couro_de_varzea": ("Couro de Várzea", "🐊", "Couro curtido pelo uso e pela umidade das Várzeas Carmesins. Foi tirado das criaturas que vivem no terreno alagado. Conserva resistência suficiente para os trabalhos de couro."),
    "material.varzeas.junco_ferruginoso": ("Junco Ferruginoso", "🎋", "Junco fibroso, avermelhado como ferrugem, colhido em terrenos encharcados das Várzeas Carmesins. Cresce em água que mancha tudo o que toca. Serve a diferentes trabalhos artesanais."),
    "material.varzeas.soro_antigo": ("Soro Antigo", "🧫", "Líquido espesso, guardado há muito tempo nas Várzeas Carmesins. Seu tempo de espera o deixou denso e escuro. Pode ser aproveitado em preparos de alquimia."),
    "material.varzeas.catalisador_elite_iv": ("Catalisador de Elite IV", "💉", "Componente raro, extraído de criaturas formidáveis das Várzeas Carmesins. Poucos adversários o carregam. Serve de catalisador em trabalhos de forja avançados."),
    "material.varzeas.fragmento_aprimoramento_iv": ("Pó de Têmpera IV", "🌠", "Lasca de poder condensado, moída até virar pó fino. É o Pó de Têmpera da Região das Várzeas Carmesins. Serve para reforçar equipamentos durante o Aprimoramento."),
    "material.varzeas.nucleo_enfermaria_afundada": ("Febre Afogada", "⚕️", "Um frasco de vidro grosso, cheio de um líquido turvo que nunca esquenta nem esfria. A rolha está selada com cera velha e pede cuidado ao ser manuseada. Os boticários do Porto da Salmoura mantêm esse frasco sob quarentena. Núcleo da Enfermaria Afundada, antiga ala de triagem e tratamento das Várzeas, parcialmente submersa. Sai de lá depois de O Persistente, tema de manutenção clínica que perdeu a capacidade de encerrar."),
    "material.varzeas.nucleo_cisterna_transferencia": ("Gota Turva", "🫙", "Uma gota espessa, presa dentro de uma cápsula de vidro, que treme sem ninguém tocar. A cor oscila entre vermelho ferrugem e cinza. Basta uma leve pressão para que ela se mexa por dentro. Núcleo da Cisterna de Transferência, instalação de armazenamento, bombeamento e redistribuição de recursos biológicos nas Várzeas. Sai depois do Coração de Transferência, nó biotécnico e não coração literal."),
    "material.varzeas.nucleo_matriz_rubra": ("Pulso Rubro", "🫀", "Um nódulo de metal e membrana, com batidas lentas que se sentem na palma da mão. O ritmo é regular demais para ser de carne. Quem o carrega o guarda longe da pele. Núcleo da Matriz Rubra, Chefe regional das Várzeas Carmesins, tirado da Câmara da Matriz, instalação biotécnica que continuou operando sem supervisão. Não indica sangue nem vampirismo."),
    # --- Altos Cinéreos ---
    "material.altos.ferro_contrapeso": ("Ferro de Contrapeso", "⚙️", "Ferro bruto, tirado de contrapesos e estruturas dos Altos Cinéreos. Carrega a marca do ambiente de onde foi recolhido. Ainda serve para trabalhos de forja."),
    "material.altos.couro_escarpa": ("Couro de Escarpa", "🐐", "Couro curtido pelo uso e pelas pedras das escarpas dos Altos Cinéreos. Foi tirado das criaturas que vivem nas alturas da região. Conserva resistência suficiente para os trabalhos de couro."),
    "material.altos.liquen_pedreira": ("Líquen de Pedreira", "🍄", "Líquen áspero, arrancado das pedras da pedreira dos Altos Cinéreos. Gruda na rocha e cede só a quem insiste. Pode ser aproveitado em preparos de alquimia."),
    "material.altos.cinza_basalto": ("Cinza de Basalto", "🌋", "Cinza fina, recolhida de terrenos marcados pelo fogo e pela pedra nos Altos Cinéreos. Resta do basalto que a região guarda. Serve a diferentes ofícios."),
    "material.special.altos.core.colosso_cinereo": ("Peito do Colosso", "🗿", "Um bloco de basalto e metal de dobradiças enferrujadas, grande demais para uma mão só. Está frio e é mais pesado do que parece. Por dentro, ainda guarda a marca de uma carga que ele distribuía. Núcleo do Colosso Cinéreo, Chefe regional dos Altos Cinéreos, retirado do Coração do Colosso, núcleo estrutural que distribuía cargas e protegia sistemas nas falhas regionais. Um por personagem."),
    "material.special.altos.core.pedreira_contrapeso": ("Pedra-Lastro", "⛏️", "Um bloco de pedra lisa, cortado com a precisão de quem repete o mesmo corte por séculos. Tem uma argola de ferro no topo e um peso fora do comum. As Companhias de Escarpa o usam como medida de carga. Núcleo da Pedreira do Contrapeso, instalação de extração e movimentação de blocos dos Altos Cinéreos, onde os ciclos autônomos seguem sem demanda. Sai de lá depois de Peso sem Fim."),
    "material.special.altos.core.bastilha_profunda": ("Chave Funda", "🏰", "Uma chave pesada de metal escuro, com dentes que não combinam com nenhuma porta conhecida. O cabo tem marcas de prioridade que se contradizem. Os Leitores de Ordem a guardam sem tentar abrir nada com ela. Núcleo da Bastilha Profunda, coordenação estrutural e armazenamento de ordens de emergência dos Altos. Sai de lá depois do Guardião do Contrapeso, onde protocolos incompatíveis disputam prioridade."),
    "material.tdo.catalisador_elite_v": ("Catalisador de Elite V", "🧬", "Componente raro, extraído de criaturas formidáveis dos Altos Cinéreos. Poucos adversários o carregam. Serve de catalisador em trabalhos de forja avançados."),
    "material.tdo.fragmento_aprimoramento_v": ("Pó de Têmpera V", "⭐", "Lasca de poder condensado, moída até virar pó fino. É o Pó de Têmpera da Região dos Altos Cinéreos. Serve para reforçar equipamentos durante o Aprimoramento."),
    # --- Confins do Véu ---
    "material.confins.ferro_baliza": ("Ferro de Baliza", "🚩", "Ferro bruto, tirado de balizas e marcos dos Confins do Véu. Guarda a marca do ambiente de onde foi recolhido. Ainda serve para trabalhos de forja."),
    "material.confins.couro_marcha": ("Couro de Marcha", "🥾", "Couro curtido pelo uso e por longas marchas nos Confins do Véu. Foi tirado das criaturas que percorrem a região. Conserva resistência suficiente para os trabalhos de couro."),
    "material.confins.musgo_limiar": ("Musgo de Limiar", "🫧", "Musgo recolhido em locais úmidos e sombrios, junto ao limiar dos Confins do Véu. Cresce onde a luz chega pouco. Serve de base para preparos de alquimia."),
    "material.confins.po_referencia": ("Pó de Referência", "📜", "Pó fino, recolhido de ruínas e estruturas antigas dos Confins do Véu. Resta de coisas que serviam de guia. Pode ser aproveitado em trabalhos de ofício."),
    "material.tdo.catalisador_elite_vi": ("Catalisador de Elite VI", "🌀", "Componente raro, extraído de criaturas formidáveis dos Confins do Véu. Poucos adversários o carregam. Serve de catalisador em trabalhos de forja avançados."),
    "material.tdo.fragmento_aprimoramento_vi": ("Pó de Têmpera VI", "🌌", "Lasca de poder condensado, moída até virar pó fino. É o Pó de Têmpera da Região dos Confins do Véu. Serve para reforçar equipamentos durante o Aprimoramento."),
    "material.special.confins.core.arquivo_retorno": ("Folha do Retorno", "📚", "Uma folha de registro dobrada em quatro, com nomes de equipes escritos na mesma letra e na mesma tinta. As datas não fecham e cada nome aparece mais de uma vez. A tinta ainda parece fresca. Núcleo do Arquivo do Retorno, arquivo operacional dos Confins do Véu usado para registrar equipes e confirmar o retorno de rotas. Certos estados repetidos permanecem materialmente presentes. Sai de lá depois de O Que Chega Antes."),
    "material.special.confins.core.camara_contradicoes": ("Eco Contrário", "🌀", "Uma placa fina e curva que parece devolver um som antes de ele ser feito. Duas versões do mesmo eco coexistem e nenhuma delas pode ser tomada como a falsa. Quem a segura ouve primeiro a resposta e depois a pergunta. Núcleo da Câmara das Contradições, sistema criado para reconciliar leituras incompatíveis durante a emergência e que hoje mantém versões mutuamente excludentes. Sai de lá depois da Testemunha Impossível."),
    "material.special.confins.core.regente_fraturado": ("Registro Sobreposto", "📑", "Uma massa fina de folhas, marcas e matéria fria, presa umas às outras como se cada uma tivesse sido escrita por cima da anterior. Nenhuma leitura fecha com a outra, e nenhuma delas pode ser dada como falsa. Os registros da Câmara da Regência o tratam como o que restou do Regente depois que o protocolo foi encerrado. Recolhido na Câmara da Regência, nos Confins do Véu, do corpo do Regente Fraturado depois de sua queda. Só existe um por quem conclui o confronto. Os Cartógrafos da Ausência o guardam sem tentar resolver o que está escrito nele."),
    # --- Flagelos ---
    "material.flagelo.fragmento_cinza_condensada": ("Cinza Densa", "♨️", "Cinza que não se desfaz ao vento: pesa na mão como argila seca e guarda um calor baixo, que não se apaga. Fica presa às placas escuras do Flagelo das Cinzas. Ferreiros do Refúgio dizem que ela tem o peso de coisa que caiu e ainda não acabou de cair. Solta-se das placas de Varkhenn, o Flagelo das Cinzas, quando ele tomba nas Terras do Ocaso. O nome oficial do material é Fragmento de Cinza Condensada. De onde vem a cinza, ninguém sabe dizer."),
    "material.flagelo.fibra_laco_morto": ("Laço Morto", "🧵", "Uma fibra grossa e escura, rígida como corda seca, ainda torcida no último nó que deu. Não apodrece e não solta o que prendeu. Quem a manuseia sente um puxão leve, como se a corda ainda esperasse tensão. Arrancada das fibras que atravessam o corpo de Nharvek, o Flagelo dos Laços, nos Vales dos Enforcados. Os guias da Vigília do Vale a reconhecem pelos nós, não por qualquer rito. Não está provado que tenha relação com a rede de raízes do Vale."),
    "material.flagelo.marco_meridiano_partido": ("Marco Partido", "🪦", "Um fragmento de pedra de marcação, cortado reto de um lado e quebrado do outro. As duas bordas apontam direções que não coincidem, por mais que se gire a peça. Os Cartógrafos do Meridiano a guardam como prova de que um marco pode discordar de si mesmo. Recolhido do corpo de Azharel, o Flagelo do Meridiano, nas Planícies de Nareth, depois da queda. O nome oficial é Marco do Meridiano Partido. Não se concluiu nada sobre deslocamento no tempo ou no espaço."),
    "material.flagelo.coagulo_salmoura_rubra": ("Coágulo Rubro", "🩸", "Massa densa e vermelha, rija por fora e úmida por dentro, que guarda o gosto de ferro e sal. Não coagula como sangue: endurece como sedimento de salmoura. A cor das Várzeas é mineral, e este coágulo repete essa cor sem provar origem em carne. Retirado das bolsas e válvulas de Hemrath, o Flagelo Rubro, nas Várzeas Carmesins, depois que ele cai. O nome oficial é Coágulo de Salmoura Rubra. A semelhança com as instalações antigas não prova que o Flagelo venha delas nem que os Hemários tenham culpa."),
    "material.flagelo.peso_fraturado": ("Peso Fraturado", "⚓", "Um bloco de pedra e metal rachado de ponta a ponta, que ainda pesa o que pesava inteiro. Nenhum cabo o sustenta, e mesmo assim ele puxa a mão para baixo. Os Mantenedores do Peso o chamam de carga sem dono. Desprende-se das placas e dos cabos de Korvann, o Flagelo do Contrapeso, nos Altos Cinéreos, quando ele cai. A semelhança com os sistemas de sustentação dos Altos não prova que seja máquina antiga nem fabricação asteriana."),
    "material.flagelo.fragmento_leitura_incompativel": ("Leitura Avessa", "📜", "Uma lasca clara que parece guardar duas leituras do mesmo instante, sem que uma anule a outra. Quem a examina vê coisas diferentes sem poder dizer qual está certa. No Último Refúgio ela é registrada em duplicata e sempre por duas testemunhas. Recolhida do corpo de Vaelith, o Flagelo da Fratura, nos Confins do Véu, depois da queda. O nome oficial é Fragmento de Leitura Incompatível. Sua existência não prova que o Avesso tenha vontade nem que haja viagem no tempo."),
}

MATERIAL_TEXTS |= {
    # --- Componentes de Ofício (etapa 3, 2026-12-28) ---
    "material.oficio.liga_temperada": ("Liga Temperada", "🔩", "Uma barra curta de metal misto, aquecida e esfriada até perder o que tinha de frágil. O Ferreiro a faz; o Joalheiro a usa para prender o que não pode soltar. Entra nas Receitas de Joalheiro a partir do nível 18 do Ofício."),
    "material.oficio.tira_curtida": ("Tira Curtida", "🎗️", "Couro cortado fino, curtido e batido até não ceder mais. O Curteiro a faz; o Ferreiro a usa em punhos, correias e forros. Entra nas Receitas de Ferreiro a partir do nível 18 do Ofício."),
    "material.oficio.vidro_lapidado": ("Vidro Lapidado", "🔍", "Vidro limpo, de paredes iguais, lapidado à mão. O Joalheiro o faz; o Alquimista guarda nele o que vidro comum não segura. Entra nas Receitas de Alquimista a partir do nível 18 do Ofício."),
    "material.oficio.selo_runico": ("Selo Rúnico", "🔖", "Uma placa pequena com uma marca que não se lê, só se sente. O Artífice o faz; o Curteiro o costura por dentro do couro. Entra nas Receitas de Curteiro a partir do nível 18 do Ofício."),
    "material.oficio.banho_alquimico": ("Banho Alquímico", "🛁", "Líquido espesso e sem cheiro, onde a peça descansa antes de receber a marca. O Alquimista o faz; o Artífice mergulha nele Runas e Encantamentos. Entra nas Receitas de Artífice a partir do nível 18 do Ofício."),
}

MATERIAL_EXTENSIONS: dict[str, str] = {
    "material.tdo.ferro_de_fuligem": (
        'Pesa mais do que parece e deixa uma mancha escura nos dedos que não sai com água. Os ferreiros do Refúgio dizem que a fuligem nunca vai embora, só muda de dono.'
    ),
    "material.tdo.couro_escoriado": (
        'Fica áspero ao toque e cheira a poeira e sangue seco. Os curtidores do Refúgio o reconhecem pelas cicatrizes antes de perguntar de que bicho veio.'
    ),
    "material.tdo.erva_cinzenta": (
        'As folhas se desfazem em cinza se apertadas com força. Os boticários do Refúgio a colhem de manhã, antes que o vento do Ocaso leve o pouco de vida que ela guarda.'
    ),
    "material.tdo.residuo_ocaso": (
        'Brilha fraco, como brasa que esqueceu de apagar. Ninguém sabe dizer de onde a região o tira, só que ele reaparece onde algo acabou de cair.'
    ),
    "material.tdo.catalisador_elite_i": (
        'É morno ao toque, mesmo depois de dias longe do corpo que o carregava. Os ferreiros o guardam à parte, porque ele só serve a quem sabe a hora de usá-lo.'
    ),
    "material.tdo.fragmento_aprimoramento_i": (
        'Escorre entre os dedos como areia cinzenta e deixa um brilho tênue na palma. Quem aprimora uma peça com ele costuma jurar que o metal respondeu.'
    ),
    "material.vde.ferro_enredado": (
        'Vem com fiapos de raiz presos nas dobras, que não saem nem na fornalha. Os ferreiros dizem que ele lembra o formato do que o prendeu e resiste a ser endireitado.'
    ),
    "material.vde.couro_musgoso": (
        'Fica úmido mesmo depois de seco e solta um cheiro de terra funda. Os curtidores da Vigília do Vale o lavam três vezes e ainda assim ele guarda o verde nas costuras.'
    ),
    "material.vde.erva_de_turfa": (
        'Tem um amargor que fica na língua por horas. Os coletores amarram uma corda na cintura antes de colhê-la, e não por superstição.'
    ),
    "material.vde.resina_enredada": (
        'Endurece devagar, e quem a toca com a mão nua leva o rastro dela por um dia inteiro. Alguns guias do Vale a usam para marcar o caminho entre as árvores.'
    ),
    "material.vde.catalisador_elite_ii": (
        'Pulsa de leve, num compasso que não é o de ninguém por perto. Os ferreiros o tratam com luvas grossas e não o deixam sozinho na oficina.'
    ),
    "material.vde.fragmento_aprimoramento_ii": (
        'Tem a cor da névoa do Vale e se acomoda nas frestas do metal como orvalho. Dizem que ele sussurra quando a peça está pronta para receber mais.'
    ),
    "material.nareth.bronze_de_marco": (
        'Traz gravados, às vezes, restos de letras que ninguém consegue ler por inteiro. Os Cartógrafos do Meridiano o separam em silêncio, como quem guarda um mapa desfeito.'
    ),
    "material.nareth.couro_de_horizonte": (
        'É seco e esticado, com a cor do capim queimado. Os viajantes dizem que um casaco feito dele sente a mudança do tempo antes de quem o veste.'
    ),
    "material.nareth.erva_de_vento": (
        'Estala ao vento como papel fino e se espalha ao menor descuido. Os boticários a guardam em jarros fechados, porque ela parece querer voltar ao campo.'
    ),
    "material.nareth.po_de_eixo": (
        'Tem um brilho metálico baixo e se agarra à pele como farinha. Os Mantenedores dizem que cada grão foi parte de algo que girava antes de parar.'
    ),
    "material.nareth.catalisador_elite_iii": (
        'É frio e leve, sem peso que combine com o tamanho. Os ferreiros o usam com pressa, como quem sabe que a Planície cobra o que se demora.'
    ),
    "material.nareth.fragmento_aprimoramento_iii": (
        'Tem o tom dourado seco dos campos de Nareth e levanta poeira fina a cada toque. Dizem que quem o usa sente o vento mudar de direção por um instante.'
    ),
    "material.varzeas.ferro_de_salmoura": (
        'Cria uma crosta branca nas bordas, que racha em placas quando secam. Os ferreiros dizem que ele nunca para de enferrujar, só aprende a esperar.'
    ),
    "material.varzeas.couro_de_varzea": (
        'É escorregadio e escuro, com um brilho gorduroso que não sai. Os curtidores o deixam secar longe do fogo, porque ele solta o cheiro do lodo ao menor calor.'
    ),
    "material.varzeas.junco_ferruginoso": (
        'Mancha de vermelho tudo o que embrulha e racha ao dobrar. Os artesãos das Várzeas o trançam ainda molhado, antes que a cor vire ferrugem de verdade.'
    ),
    "material.varzeas.soro_antigo": (
        'Fica turvo se agitado e clareia devagar, como se decidisse o que fazer. Os alquimistas o guardam com a tampa lacrada e não explicam por quê.'
    ),
    "material.varzeas.catalisador_elite_iv": (
        'Tem uma cor de ferida recente que não escurece com o tempo. Os ferreiros o seguram com pinças e evitam olhá-lo por muito tempo.'
    ),
    "material.varzeas.fragmento_aprimoramento_iv": (
        'Tinge de rosa o que toca e deixa um gosto de sal no ar. Dizem que a peça aprimorada com ele sempre parece úmida ao amanhecer.'
    ),
    "material.altos.ferro_contrapeso": (
        'É denso e frio, com marcas de cabo ainda gravadas na superfície. Os Mantenedores do Peso o reconhecem pelo som: ele bate como sino abafado.'
    ),
    "material.altos.couro_escarpa": (
        'É duro e quebradiço nas bordas, mas aguenta frio que racharia outros couros. Os caçadores dos Altos dizem que ele nunca esquenta por inteiro.'
    ),
    "material.altos.liquen_pedreira": (
        'Solta um pó pálido quando esfregado e cheira a pedra molhada. Os coletores levam uma faca curta para arrancá-lo, e voltam sempre com as mãos arranhadas.'
    ),
    "material.altos.cinza_basalto": (
        'É escura como carvão e pesa mais do que a cinza comum. Os Mantenedores dizem que ela não vem de fogo algum, só de pedra que lembra ter sido fogo.'
    ),
    "material.tdo.catalisador_elite_v": (
        'Faz o ar ao redor tremer, como calor sobre pedra. Os ferreiros dos Altos o fundem de madrugada, quando o vento cai e a oficina fica quieta.'
    ),
    "material.tdo.fragmento_aprimoramento_v": (
        'Tem o brilho metálico do basalto polido e arranha o vidro se esfregado. Dizem que a peça aprimorada com ele fica mais difícil de empunhar, mas não de quebrar.'
    ),
    "material.confins.ferro_baliza": (
        'Fica quente em um lado e gelado no outro, sem que ninguém explique. Os guias do Véu dizem que cada baliza aponta para um caminho que já não existe.'
    ),
    "material.confins.couro_marcha": (
        'É duro e surrado, com a marca de passos que não eram dele. Os viajantes dizem que botas feitas desse couro nunca se perdem, apenas demoram a chegar.'
    ),
    "material.confins.musgo_limiar": (
        'É frio e solta uma umidade que parece vir de outro lugar. Os alquimistas dizem que ele cresce só onde a luz hesita antes de entrar.'
    ),
    "material.confins.po_referencia": (
        'Cintila de leve quando ninguém olha e some do vidro onde se guarda. Os cartógrafos o espalham sobre o pergaminho, esperando que ele mostre o que o mapa esqueceu.'
    ),
    "material.tdo.catalisador_elite_vi": (
        'Parece mais leve a cada vez que é erguido e deixa um zumbido nos ouvidos. Os ferreiros o usam uma vez só, porque dizem que ele não perdoa a segunda.'
    ),
    "material.tdo.fragmento_aprimoramento_vi": (
        'Tem a cor do céu antes da noite e some entre os dedos se apertado. Dizem que quem aprimora uma peça com ele ouve, por um instante, o Véu respirar.'
    ),
}

# v3.0: as descrições curtas ganham um fecho no mesmo tamanho das aprovadas mais detalhadas.
MATERIAL_TEXTS = {
    key: (name, emoji, f"{text} {MATERIAL_EXTENSIONS[key]}" if key in MATERIAL_EXTENSIONS else text)
    for key, (name, emoji, text) in MATERIAL_TEXTS.items()
}

# Chave da Masmorra: descrição funcional (não passou pela lista de descrições aprovadas).
MATERIAL_TEXTS["material.dungeon_key"] = (
    "Chave da Masmorra",
    "🗝️",
    "Abre a entrada de qualquer Masmorra. Cada entrada gasta uma.",
)

MATERIAL_EMOJI_BY_NAME: dict[str, str] = {
    name: emoji for name, emoji, _ in MATERIAL_TEXTS.values()
}
RUNE_EMOJI_BY_NAME: dict[str, str] = {name: emoji for name, (emoji, _) in RUNE_TEXTS.items()}
