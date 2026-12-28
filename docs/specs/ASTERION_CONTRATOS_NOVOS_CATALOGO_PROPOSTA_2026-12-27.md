# Asterion: 36 Contratos novos (catálogo de textos)

**Data:** 2026-12-27. **Status:** PROPOSTA, espera a aprovação do Pedro. Não é regra oficial.

Só textos. Regras, quantidades e recompensas são definidas em outro documento.

## Como ler

- 6 por Região: 1 `CACA_DUPLA`, 1 `CACA_REGIAO`, 2 `BUSCA`, 1 `CACA_ELITE`, 1 `NARRATIVO`. Os códigos de tipo são sugestão.
- `{quantidade}`, `{xp}` e `{coroas}` são preenchidos pelo jogo.
- O emoji faz parte do contrato e aparece no botão e no título.
- Texto entre `_` é itálico (narração). Linha com `—` é fala.
- **Bastidor** nunca aparece para o jogador.
- Nos narrativos, o código embaralha a ordem dos botões.
- Nas listas "criaturas da Região" não entram Elites nem chefes.

## Linha de objetivo (modelo por tipo)

| Tipo | Linha abaixo da descrição |
|---|---|
| `CACA_DUPLA` | _Desbrave e derrote {quantidade} criaturas entre {especie_1} e {especie_2}, {nas_terras}._ |
| `CACA_REGIAO` | _Desbrave e derrote {quantidade} criaturas quaisquer {nas_terras}._ |
| `BUSCA` | _Desbrave {nas_terras} até encontrar {objeto}._ |
| `CACA_ELITE` | _Desbrave e derrote {quantidade} {criatura} {nos_locais}, {nas_terras}._ |
| `NARRATIVO` | _Desbrave {nas_terras} até encontrar quem fez o pedido, ou o sinal dele._ |

Recompensas, em todos: `{xp} XP` e `{coroas} Coroas`.

---

## R1: Terras do Ocaso

**Criaturas da Região:** `dog_cinereo`, `corvo_fuligem`, `peregrino_calcinado`, `aranha_cinza`, `cervo_escoriado`, `carnical_fuligem`, `mariposa_brasa`, `roedor_escombro`, `vigia_rachado`, `custodio_sem_rosto`.

### 🥩 Restos Disputados
- **id:** `CON_R1_RESTOS`
- **tipo:** `CACA_DUPLA`
- **criaturas:** `dog_cinereo`, `corvo_fuligem`
- **Descrição:** _Onde os cães comem, os corvos esperam, e quando a carne acaba os dois procuram mais. Os carroceiros já não sabem se olham para o chão ou para o céu. Reduza os dois antes da próxima partida._

### 🧹 Limpeza da Estrada
- **id:** `CON_R1_LIMPEZA`
- **tipo:** `CACA_REGIAO`
- **criaturas:** todas as da Região
- **Descrição:** _Não há um nome no pedido, só uma lista de coisas perdidas: um burro, dois sacos de sal, a coragem de um mensageiro. Qualquer criatura a menos é um trecho a mais que se atravessa._

### ✉️ Carta Molhada
- **id:** `CON_R1_CARTA`
- **tipo:** `BUSCA`
- **objeto:** a carta perdida
- **Descrição:** _Um mensageiro largou a bolsa para correr mais depressa. Voltou inteiro, sem a carta que levava. Quem a esperava continua perguntando na porta._
- **Achado, título:** ✉️ **A Carta**
- **Achado:** _Sob uma pedra chata, onde a chuva quase não chega, há um envelope endurecido de cinza e água. O lacre resistiu. Você o guarda junto ao peito sem abrir e toma o caminho de volta._

### 🧺 Carga Tombada
- **id:** `CON_R1_CARGA`
- **tipo:** `BUSCA`
- **objeto:** a carga perdida
- **Descrição:** _Uma carroça quebrou o eixo e ficou para trás com os mantimentos de um mês. O dono não quer a carroça. Quer saber se ainda há o que comer._
- **Achado, título:** 🧺 **A Carga**
- **Achado:** _A carroça está de lado, com as rodas cobertas de cinza. Dois cestos se abriram e já não servem. O terceiro continua amarrado, pesado e seco. Você o solta, joga a alça no ombro e vai._

### 🐺 O Alfa
- **id:** `CON_R1_ALFA`
- **tipo:** `CACA_ELITE`
- **criaturas:** `alfa_cinereo` (Estrada das Cinzas)
- **Descrição:** _A matilha agora espera antes de atacar. Há um maior no meio dela, que escolhe quem cai primeiro. Quando um some, outro aprende o lugar. Derrube o que manda hoje._

### 🔔 Sino Rouco
- **id:** `CON_R1_SINO`
- **tipo:** `NARRATIVO`
- **criaturas:** `peregrino_calcinado`
- **Descrição:** _Um sino toca na estrada ao cair da luz, e não há templo por perto. Uma viúva jura que o filho saiu atrás do som e voltou sem falar. Ela quer que alguém descubra quem toca._
- **Cena:** _O sino está pendurado num galho seco, à altura da mão. A corda desce até o chão e some atrás de um monte de cinza, onde um homem curvado a puxa sem pressa. A batida é fraca. Entre uma e outra, ele vira a cabeça para a estrada, como quem conta quem chegou. No pescoço, traz um cordão de contas queimadas._
  — Ainda falta gente.

| Botão | Título da resposta | Resposta | Bastidor |
|---|---|---|---|
| ✋ Segurar a Corda | ✋ **A Corda** | _Você fecha a mão na corda antes da próxima puxada. O homem puxa duas vezes, sente o peso e não insiste. Senta na cinza, com as mãos abertas no colo, e o sino fica quieto. Você o desata do galho e o leva._ | sem luta |
| 🔪 Arrancar o Sino | 🔪 **O Galho** | _O galho parte com um estalo seco, e o sino bate no chão uma última vez. O homem se levanta de uma vez, coisa que um corpo daquele não devia fazer. A boca dele está cheia de cinza, e ele vem na sua direção._ | ⚔️ luta |
| 🔢 Contar as Batidas | 🔢 **A Conta** | _Você espera e conta. São sete batidas, uma pausa, e sete de novo. Na terceira volta, o homem perde o compasso, olha para os próprios dedos e solta a corda. Você amarra o badalo com uma tira de pano._ | sem luta |

---

## R2: Vales dos Enforcados

**Criaturas da Região:** `lobo_musgoso`, `gralha_vale`, `peregrino_enredado`, `aranha_cipo`, `cervo_no`, `lesma_turfa`, `sanguessuga_turfa`, `casca_errante`, `mariposa_breu_verde`, `broto_estrangulador`, `vigia_enraizado`.

### 🐾 Presa Marcada
- **id:** `CON_R2_PRESA`
- **tipo:** `CACA_DUPLA`
- **criaturas:** `lobo_musgoso`, `gralha_vale`
- **Descrição:** _A gralha grita onde há alguém ferido, e o lobo aprendeu a ouvir. Um caçador torceu o pé e passou a noite calado, com medo até de gemer. Quebre essa parceria._

### 🪓 Trilha Aberta
- **id:** `CON_R2_TRILHA`
- **tipo:** `CACA_REGIAO`
- **criaturas:** todas as da Região
- **Descrição:** _Os carregadores precisam descer antes que a comida estrague. Não importa o que você derrube pelo caminho: raiz, asa ou dente. Importa que eles passem._

### 🎒 Mochila Suspensa
- **id:** `CON_R2_MOCHILA`
- **tipo:** `BUSCA`
- **objeto:** a mochila perdida
- **Descrição:** _Uma coletora deixou a mochila presa nos galhos para escapar. Dentro estão as ferramentas com que sustenta a casa. Ela não tem como comprar outras._
- **Achado, título:** 🎒 **A Mochila**
- **Achado:** _Você a vê balançando num galho baixo, coberta de folhas coladas. A alça está roída até a metade. Dentro, as lâminas seguem embrulhadas num pano. Você corta o cipó que a segura e a apanha antes que caia._

### 🏮 Lanterna Acesa
- **id:** `CON_R2_LANTERNA`
- **tipo:** `BUSCA`
- **objeto:** o viajante perdido
- **Descrição:** _Alguém viu uma luz parada na névoa a noite inteira. Pode ser um viajante esperando socorro. Pode ser só o que sobrou dele. Vá até a luz._
- **Achado, título:** 🏮 **O Viajante**
- **Achado:** _A lanterna está no chão, quase sem óleo. Ao lado dela, um homem encolhido entre duas raízes abre os olhos e demora a acreditar em você. Ele não se feriu muito. Só não sabia mais para que lado ficava a subida._

### 🪢 Nó Vivo
- **id:** `CON_R2_NO`
- **tipo:** `CACA_ELITE`
- **criaturas:** `no_feroz` (Garganta dos Laços, Mata Suspensa)
- **Descrição:** _Há um emaranhado que corre, morde e volta a se fechar. Os cordoeiros juram que ele desfaz as amarras das pontes para ver quem cai. Corte esse antes que aprenda as outras._

### 🗣️ Voz Embaixo
- **id:** `CON_R2_VOZ`
- **tipo:** `NARRATIVO`
- **criaturas:** `peregrino_enredado`
- **Descrição:** _Uma voz pede ajuda debaixo de uma das passagens, sempre na mesma hora. Os carregadores taparam os ouvidos. Um deles, sem dormir, pagou para que alguém vá ver._
- **Cena:** _A voz vem do fundo, sob um trançado de raízes. Há uma corda amarrada a um toco, descendo para a sombra. Ela está frouxa, mas estremece a cada pedido. Na lama ao redor, só há um par de pegadas, e elas chegam sem voltar._
  — Puxa. Por favor, puxa.

| Botão | Título da resposta | Resposta | Bastidor |
|---|---|---|---|
| 💪 Puxar a Corda | 💪 **O Peso** | _Você puxa, e o que sobe é mais pesado que um homem. As raízes vêm junto. No meio delas há um corpo de pé, com os olhos abertos e a boca ainda pedindo. Os braços dele se erguem para você._ | ⚔️ luta |
| ❓ Perguntar um Nome | ❓ **O Silêncio** | _Você pergunta quem está ali. A voz repete o pedido, igual, com a mesma pausa no meio. Na quarta vez, você entende que não há resposta lá embaixo. Corta a corda rente ao toco, e a voz se afasta até sumir._ | sem luta |
| 🪨 Jogar uma Pedra | 🪨 **A Queda** | _A pedra some na sombra e demora a bater. Bate em madeira oca, duas vezes. A voz para no meio de uma palavra e não recomeça. Você marca o toco com um corte fundo, para o próximo que passar._ | sem luta |

---

## R3: Planícies de Nareth

**Criaturas da Região:** `galgo_meridiano`, `abutre_marco`, `errante_valas`, `escaravelho_canal`, `cervo_horizonte`, `lebre_marco_torto`, `serpe_campinas`, `casco_invertido`, `mariposa_eixo`, `aferidor_solto`, `vigia_meridiano`.

### 🧭 Rota Vigiada
- **id:** `CON_R3_ROTA`
- **tipo:** `CACA_DUPLA`
- **criaturas:** `galgo_meridiano`, `abutre_marco`
- **Descrição:** _O galgo derruba quem está na linha, e o abutre já está pousado no marco seguinte. Os guias pedem a rota limpa dos dois, ou não levam mais ninguém._

### 📏 Campo Seguro
- **id:** `CON_R3_CAMPO`
- **tipo:** `CACA_REGIAO`
- **criaturas:** todas as da Região
- **Descrição:** _Os colonos querem plantar antes que o vento mude. Ninguém ali sabe dar nome a tudo o que ronda o terreno. Sabem contar quantos voltam do campo. Melhore a conta._

### 🗺️ Mapa Dobrado
- **id:** `CON_R3_MAPA`
- **tipo:** `BUSCA`
- **objeto:** o mapa perdido
- **Descrição:** _Uma guia perdeu o mapa em que anotava os desvios de cada semana. Sem ele, a próxima caravana anda às cegas. O vento já teve tempo de levá-lo longe._
- **Achado, título:** 🗺️ **O Mapa**
- **Achado:** _O couro dobrado ficou preso entre as pedras de um marco, batendo com o vento. A tinta borrou nas bordas, mas os riscos a carvão continuam legíveis. Você o aperta sob o braço e refaz os próprios passos._

### 🛞 Roda Parada
- **id:** `CON_R3_RODA`
- **tipo:** `BUSCA`
- **objeto:** o carroceiro perdido
- **Descrição:** _Uma carroça saiu do posto para uma viagem curta e não voltou na hora. Nem na seguinte. A família não sabe se ele se atrasou ou se a estrada ficou mais longa para ele._
- **Achado, título:** 🛞 **O Carroceiro**
- **Achado:** _Ele está sentado na sombra da carroça, com uma roda solta ao lado. Jura que parou há uma hora, e a barba dele diz outra coisa. Você divide a água, ajuda a calçar o eixo e aponta a direção do posto._

### 🐕 Líder Veloz
- **id:** `CON_R3_LIDER`
- **tipo:** `CACA_ELITE`
- **criaturas:** `alfa_horizonte` (Campinas do Meridiano, Canais Secos)
- **Descrição:** _Os galgos correm em bando quando há um maior à frente. Ele não desvia de cerca, de gente nem de fogo. Pare o que puxa a corrida, e os outros se espalham._

### 💧 Água Contada
- **id:** `CON_R3_AGUA`
- **tipo:** `NARRATIVO`
- **criaturas:** `errante_valas`
- **Descrição:** _Os odres deixados no abrigo amanhecem mais leves. Os colonos já brigaram entre si por causa disso. Alguém precisa descobrir quem bebe._
- **Cena:** _As marcas saem do abrigo e descem para uma vala seca. No fundo, um vulto coberto de poeira segura um odre contra o peito. Ele não bebe. Derrama a água, gole por gole, numa rachadura do chão, e espera. Há outros odres vazios enfileirados ao lado._
  — O canal está quase cheio.

| Botão | Título da resposta | Resposta | Bastidor |
|---|---|---|---|
| ✊ Tomar o Odre | ✊ **O Odre** | _Você agarra o couro e puxa. O vulto não solta. Levanta-se junto, com a poeira escorrendo dos ombros, e a outra mão já procura o seu pescoço. O odre fica entre os dois._ | ⚔️ luta |
| 🤝 Oferecer o Seu | 🤝 **A Troca** | _Você estende o próprio cantil. Ele aceita, esvazia tudo na rachadura e, com cuidado, entrega de volta o odre que segurava. Depois segue pela vala, procurando outra fenda. Você recolhe o que ainda serve._ | sem luta |
| 📣 Avisar que Encheu | 📣 **O Aviso** | _Você diz que o canal já está cheio. O vulto olha a rachadura por muito tempo, assente e larga o odre. Caminha vala acima, devagar, como quem termina o turno. Você junta os couros e volta ao abrigo._ | sem luta |

---

## R4: Várzeas Carmesins

**Criaturas da Região:** `cao_salmoura`, `garca_ferruginosa`, `portador_rubro`, `aranha_junco`, `cervo_ferrugem`, `caramujo_horto`, `lampreia_varzea`, `enxerto_horto`, `mariposa_soro`, `enguia_tubo`, `vigia_hemaris`.

### 🛶 Margem Livre
- **id:** `CON_R4_MARGEM`
- **tipo:** `CACA_DUPLA`
- **criaturas:** `cao_salmoura`, `garca_ferruginosa`
- **Descrição:** _Quem foge dos cães corre para a água, e é lá que as garças esperam. Os barqueiros querem atracar sem escolher de que modo sangrar._

### 🔱 Várzea Limpa
- **id:** `CON_R4_VARZEA`
- **tipo:** `CACA_REGIAO`
- **criaturas:** todas as da Região
- **Descrição:** _A maré baixou e deixou tudo à vista, inclusive o que devia ficar no fundo. Os moradores pedem braços antes que a água volte a esconder. Derrube o que encontrar._

### 🫙 Frascos Perdidos
- **id:** `CON_R4_FRASCOS`
- **tipo:** `BUSCA`
- **objeto:** a caixa de remédios
- **Descrição:** _Uma caixa de remédios caiu do barco na travessia. Há gente febril esperando no porto, e não haverá outra remessa tão cedo._
- **Achado, título:** 🫙 **A Caixa**
- **Achado:** _A caixa encalhou entre os juncos, com a tampa para cima. A água rubra manchou a madeira, mas a palha lá dentro está seca e os frascos, inteiros. Você a ergue acima da cintura e procura chão firme._

### 📒 Caderno Salgado
- **id:** `CON_R4_CADERNO`
- **tipo:** `BUSCA`
- **objeto:** o caderno de contas
- **Descrição:** _Uma barqueira perdeu o caderno onde anota quem lhe deve e a quem ela deve. Sem as páginas, cada dívida vira uma briga. Ela pede que você não leia._
- **Achado, título:** 📒 **O Caderno**
- **Achado:** _Ele está enfiado na forquilha de um tronco, inchado de água salgada. As folhas grudaram umas nas outras, o que ao menos guarda os segredos. Você o embrulha num pano e o leva sem abrir._

### 👑 Uivo Fundo
- **id:** `CON_R4_UIVO`
- **tipo:** `CACA_ELITE`
- **criaturas:** `alfa_salmoura` (Diques Rubros, Brejos do Pulso)
- **Descrição:** _Os cães do dique pararam de latir juntos. Agora esperam um uivo mais grave, e só então avançam. Encontre quem dá a ordem da noite e encerre-a._

### 🚪 Porta Batida
- **id:** `CON_R4_PORTA`
- **tipo:** `NARRATIVO`
- **criaturas:** `portador_rubro`
- **Descrição:** _Batem nas palafitas depois do escurecer, três vezes, e deixam um recipiente vazio no degrau. Quem abriu a porta não quer contar o que viu. Descubra o que vêm buscar._
- **Cena:** _A figura está parada diante de uma casa de porta trancada. Traz nas costas uma armação com recipientes de vidro turvo, e um deles já está erguido para o degrau. Bate três vezes. Lá dentro, alguém segura o choro de uma criança. A figura vira o rosto coberto para você._
  — Entrega pendente.

| Botão | Título da resposta | Resposta | Bastidor |
|---|---|---|---|
| 🛡️ Ficar na Porta | 🛡️ **O Degrau** | _Você se põe entre a figura e a madeira. Ela inclina a cabeça, mede o seu corpo de cima a baixo e desenrola um tubo fino do braço. A criança atrás da porta para de chorar. A figura avança._ | ⚔️ luta |
| 🫙 Levar o Recipiente | 🫙 **A Isca** | _Você apanha o vidro do degrau e anda para longe das casas. A figura o segue, sempre à mesma distância, até a beira do canal. Você lança o recipiente na água, e ela entra atrás, sem hesitar._ | sem luta |
| 📝 Riscar a Lista | 📝 **A Baixa** | _Há uma placa de anotações presa à armação. Você passa a lâmina sobre a última linha. A figura consulta a placa, demora, recolhe o recipiente e toma o caminho de onde veio. A porta não se abre._ | sem luta |

---

## R5: Altos Cinéreos

**Criaturas da Região:** `creature.altos.lobo_escarpa`, `creature.altos.abutre_fuligem`, `creature.altos.escaravelho_basalto`, `creature.altos.carneiro_peso`, `creature.altos.quebra_cabos`, `creature.altos.lagarto_escoria`, `creature.altos.morcego_chamine`, `creature.altos.carcaca_mineral`, `creature.altos.pombo_selo`, `creature.altos.vigia_carga`.

### 🧗 Subida Perigosa
- **id:** `CON_R5_SUBIDA`
- **tipo:** `CACA_DUPLA`
- **criaturas:** `creature.altos.lobo_escarpa`, `creature.altos.abutre_fuligem`
- **Descrição:** _O lobo encurrala na borda e o abutre termina o serviço com as asas. Nenhum carregador sobe sozinho, e em dupla tampouco voltam todos. Limpe a subida._

### 📦 Passagem Alta
- **id:** `CON_R5_PASSAGEM`
- **tipo:** `CACA_REGIAO`
- **criaturas:** todas as da Região
- **Descrição:** _O comboio está parado no frio, com os fardos no chão. Cada noite ali custa mais que a carga. Abra caminho contra o que houver na pedra, no cabo ou no ar._

### 🧰 Ferramentas Caídas
- **id:** `CON_R5_FERRAMENTAS`
- **tipo:** `BUSCA`
- **objeto:** o rolo de ferramentas
- **Descrição:** _Um ferreiro viu o rolo de ferramentas escorregar pela borda. Ouviu quando parou, lá embaixo. Sem ele não há conserto de cabo nem de gancho._
- **Achado, título:** 🧰 **O Rolo**
- **Achado:** _O rolo de couro ficou preso numa saliência, a um braço abaixo do caminho. Você se deita na pedra gelada, estica a mão e o pesca pela correia. Alguma peça tilinta lá dentro. Parece estar tudo ali._

### 🧣 Pegadas na Neve
- **id:** `CON_R5_PEGADAS`
- **tipo:** `BUSCA`
- **objeto:** a carregadora perdida
- **Descrição:** _Uma carregadora se separou do grupo quando a fuligem desceu. Levava pouca roupa e nenhum fogo. O grupo esperou o quanto pôde._
- **Achado, título:** 🧣 **A Carregadora**
- **Achado:** _Você a encontra sob uma laje, abraçada aos joelhos, com os lábios roxos e a carga ainda ao lado. Ela resmunga que não largaria o fardo. Você a põe de pé, passa o braço dela pelo ombro e começa a descer._

### 🐏 Chifre Maior
- **id:** `CON_R5_CHIFRE`
- **tipo:** `CACA_ELITE`
- **criaturas:** `elite.altos.quebra_escarpas` (Escarpa da Cinza, Pontes de Fuligem, Pedreiras Suspensas)
- **Descrição:** _Há marcas fundas na parede, na altura do peito, e um trecho de caminho a menos a cada semana. O que faz isso não foge de ninguém. Derrube-o antes que derrube a passagem._

### 🕯️ Lugar Vago
- **id:** `CON_R5_LUGAR`
- **tipo:** `NARRATIVO`
- **criaturas:** `creature.altos.carneiro_peso`
- **Descrição:** _No abrigo de pedra, alguém deixa todo dia um prato de comida para um vigia que não desce. O prato volta cheio. Quem cozinha pede que você o leve até lá._
- **Cena:** _O posto é um buraco de pedra com um banco e um cobertor duro de gelo. O banco está vazio. Há rastros de botas rumo à parte estreita do caminho e, ali, um carneiro enorme de cabeça baixa, imóvel. Atrás dele, encostado à parede, um homem não ousa se mexer._
  — Não faça barulho. Faz horas.

| Botão | Título da resposta | Resposta | Bastidor |
|---|---|---|---|
| 📢 Chamar o Bicho | 📢 **A Marrada** | _Você grita e bate a arma na pedra. A cabeça pesada gira na sua direção, e o homem escorrega para longe pela parede. Os cascos raspam o chão uma vez. Não há espaço para sair da frente._ | ⚔️ luta |
| 🍲 Empurrar o Prato | 🍲 **O Cheiro** | _Você deixa o prato no chão e o empurra com o pé até a parte larga. O carneiro cheira o ar, vem devagar e afunda o focinho na comida. O vigia passa por trás, sem respirar. Vai comer depois._ | sem luta |
| ⏳ Esperar com Ele | ⏳ **A Espera** | _Você se senta onde o homem possa vê-lo e não diz nada. O frio entra pelas botas. Muito depois, o carneiro bufa, dá meia-volta e sobe a encosta. O vigia desaba no banco e aceita o prato._ | sem luta |

---

## R6: Confins do Véu

**Criaturas da Região:** `creature.confins.cao_nevoa`, `creature.confins.gralha_duas_sombras`, `creature.confins.lebre_dobra`, `creature.confins.caranguejo_referencia`, `creature.confins.andarilho_repetido`, `creature.confins.aranha_limiar`, `creature.confins.cervo_passo_duplo`, `creature.confins.sanguessuga_palida`, `creature.confins.casca_reflexo`, `creature.confins.mariposa_sem_horizonte`, `creature.confins.vigia_desfasado`.

### 🌫️ Aviso Falso
- **id:** `CON_R6_AVISO`
- **tipo:** `CACA_DUPLA`
- **criaturas:** `creature.confins.cao_nevoa`, `creature.confins.gralha_duas_sombras`
- **Descrição:** _A gralha grita de um lado e o cão chega pelo outro. Quem aprendeu a confiar no ouvido já não volta para ensinar. Cale o aviso e o que vem depois dele._

### 🔥 Volta Segura
- **id:** `CON_R6_VOLTA`
- **tipo:** `CACA_REGIAO`
- **criaturas:** todas as da Região
- **Descrição:** _O refúgio pede que o entorno fique quieto por uma noite. Ninguém sabe dizer quantas coisas rondam, porque algumas são contadas duas vezes. Derrube as que puder._

### 📖 Registro Perdido
- **id:** `CON_R6_REGISTRO`
- **tipo:** `BUSCA`
- **objeto:** a folha do registro
- **Descrição:** _O vento arrancou uma folha do livro de chegadas do refúgio. Há nomes ali que ninguém decorou. Sem ela, não se sabe quem ainda está lá fora._
- **Achado, título:** 📖 **A Folha**
- **Achado:** _A folha está presa sob uma pedra, posta ali com capricho, e você não sabe por quem. A letra é a do livro. Há um nome escrito duas vezes. Você dobra o papel e o leva sem corrigir nada._

### 🧳 Bagagem Adiantada
- **id:** `CON_R6_BAGAGEM`
- **tipo:** `BUSCA`
- **objeto:** a mala do viajante
- **Descrição:** _Um viajante chegou ao refúgio sem a mala e jura que ainda não a perdeu. Ela está em algum ponto do caminho. Traga-a antes que ele mude de ideia._
- **Achado, título:** 🧳 **A Mala**
- **Achado:** _Ela está no meio da estrada, limpa, sem uma gota de orvalho. Ao lado há marcas de quem a pousou com calma e seguiu andando. A alça ainda guarda algum calor. Você a apanha e não espera para ver o dono das marcas._

### 👣 Duas Pegadas
- **id:** `CON_R6_PEGADAS`
- **tipo:** `CACA_ELITE`
- **criaturas:** `elite.confins.predador_duas_pegadas` (Marcha Nebulosa)
- **Descrição:** _Os rastros aparecem aos pares, lado a lado, e há um só animal. Os guias param o grupo quando os veem. Vá até onde eles param e termine o que deixa essas marcas._

### 🚶 Mesma Pergunta
- **id:** `CON_R6_PERGUNTA`
- **tipo:** `NARRATIVO`
- **criaturas:** `creature.confins.andarilho_repetido`
- **Descrição:** _Um homem bate no refúgio, pergunta se já é amanhã e vai embora. Voltou quatro vezes na mesma noite. Os moradores querem dormir e não querem ser cruéis._
- **Cena:** _Você o alcança pouco depois da última luz do abrigo. Ele anda em passos iguais, pisando nas próprias pegadas, com um chapéu molhado nas mãos. Para ao ouvir você. A roupa dele está limpa demais para quem andou a noite toda. Os olhos esperam uma resposta._
  — Desculpe o incômodo. Já é amanhã?

| Botão | Título da resposta | Resposta | Bastidor |
|---|---|---|---|
| 🌅 Responder que Sim | 🌅 **O Amanhã** | _Ele sorri, aliviado, e põe o chapéu. Agradece duas vezes, com as mesmas palavras, e segue para longe do refúgio. As pegadas novas não repetem as antigas. Você volta para avisar que podem dormir._ | sem luta |
| 🌙 Dizer que Não | 🌙 **A Noite** | _O sorriso dele não muda, mas o chapéu cai. Ele pergunta de novo, mais perto, e de novo, já sem pausa entre as palavras. Na última vez, as mãos dele vêm antes da voz._ | ⚔️ luta |
| 👣 Apagar as Pegadas | 👣 **A Trilha** | _Você arrasta a bota sobre o rastro que leva ao abrigo. O homem procura o próximo passo, não acha e olha em volta. Escolhe outra direção e vai por ela, devagar, sem perguntar nada._ | sem luta |

---

## Pontos para conferir

- **Elites são raros** (peso de 2% a 9% no sorteio do Local). A quantidade precisa levar isso em conta. O sorteio é o de `HuntLocationProfile.creature_weights` em `road.py`.
- **Nível:** o filtro atual (`contracts.py`) olha uma criatura por contrato. Os tipos com várias criaturas precisam de regra própria.
- **Caça dupla:** cada par divide pelo menos o primeiro Local da Região.
- **Nome "Hemaris":** o roteiro proíbe citá-lo antes do fim do Ato 3. Os textos novos não citam, mas a lista de criaturas da R4 inclui o Vigia Hemaris, que já existe nos contratos atuais.
- **Encaixe com as Secundárias:** conferir se algum nome ou tema repete o trabalho do outro documento.
