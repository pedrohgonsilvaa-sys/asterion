"""Stable presentation metadata for regional cosmetic collections."""

from dataclasses import dataclass, replace

from asterion.domain.chronicle import CHRONICLE_COSMETICS
from asterion.domain.guild_battle import GUILD_BATTLE_COSMETICS
from asterion.domain.guild_honor import GUILD_HONOR_COSMETICS
from asterion.domain.payments import PATRON_COSMETICS


@dataclass(frozen=True, slots=True)
class CosmeticDefinition:
    cosmetic_id: str
    cosmetic_type: str
    name: str
    achievement_id: str | None
    origin_label: str | None = None
    # Especificação consolidada 2026-11-26, Parte IV §3–§5: Raridade e descrição só
    # aparecem quando a Fonte as define; nenhum valor é inventado.
    rarity: str | None = None
    description: str | None = None
    # Emoji próprio do cosmético nos detalhes; sem ele vale o emoji do tipo.
    emoji: str | None = None

    @property
    def origin(self) -> str:
        if self.origin_label:
            return self.origin_label
        if self.achievement_id:
            return f"Feito · {self.achievement_id}"
        return "Concessão não definida pela Fonte"


COSMETICS = (
    CosmeticDefinition(
        "cosmetic.title.nareth.andarilho_de_nareth",
        "title",
        "Andarilho de Nareth",
        "feat.nareth.andarilho_de_nareth",
    ),
    CosmeticDefinition(
        "cosmetic.title.nareth.sobrevivente_do_eixo",
        "title",
        "Sobrevivente do Eixo",
        "feat.nareth.a_camara_se_cala",
    ),
    CosmeticDefinition(
        "cosmetic.frame.nareth.eixo_fraturado",
        "frame",
        "Eixo Fraturado",
        "feat.nareth.eixos_fraturados",
    ),
    CosmeticDefinition(
        "cosmetic.title.nareth.cacador_de_nareth",
        "title",
        "Caçador de Nareth",
        "feat.nareth.cacador_de_nareth",
    ),
    CosmeticDefinition(
        "cosmetic.appearance.nareth.sobrevivente_de_nareth",
        "appearance",
        "Sobrevivente de Nareth",
        "feat.nareth.horizonte_sem_norte",
    ),
    CosmeticDefinition(
        "cosmetic.title.nareth.sem_norte",
        "title",
        "Sem Norte",
        "feat.nareth.os_caminhos_que_nao_coincidem",
    ),
    CosmeticDefinition(
        "cosmetic.frame.nareth.meridiano_antigo",
        "frame",
        "Meridiano Antigo",
        "feat.nareth.a_rede_mede_ainda",
    ),
    CosmeticDefinition(
        "cosmetic.frame.nareth.planicies_de_nareth",
        "frame",
        "Planícies de Nareth",
        "feat.nareth.planicies_de_nareth",
    ),
    CosmeticDefinition(
        "cosmetic.title.tdo.andarilho_das_cinzas",
        "title",
        "Andarilho das Cinzas",
        "feat.tdo.andarilho_das_cinzas",
    ),
    CosmeticDefinition(
        "cosmetic.title.tdo.vigia_das_cinzas",
        "title",
        "Vigia das Cinzas",
        "feat.tdo.a_ultima_guarda",
    ),
    CosmeticDefinition(
        "cosmetic.frame.tdo.pedra_fraturada",
        "frame",
        "Pedra Fraturada",
        "feat.tdo.cinzas_fraturadas",
    ),
    CosmeticDefinition(
        "cosmetic.title.tdo.cacador_do_ocaso",
        "title",
        "Caçador do Ocaso",
        "feat.tdo.cacador_do_ocaso",
    ),
    CosmeticDefinition(
        "cosmetic.appearance.tdo.errante_das_cinzas",
        "appearance",
        "Errante das Cinzas",
        "feat.tdo.entre_aquilo_que_caca",
    ),
    CosmeticDefinition(
        "cosmetic.title.tdo.nome_apagado",
        "title",
        "Nome Apagado",
        "feat.tdo.nomes_sob_a_cinza",
    ),
    CosmeticDefinition(
        "cosmetic.frame.tdo.vigilia_antiga",
        "frame",
        "Vigília Antiga",
        "feat.tdo.a_ordem_ainda_permanece",
    ),
    CosmeticDefinition(
        "cosmetic.frame.tdo.ocaso",
        "frame",
        "Ocaso",
        "feat.tdo.terras_do_ocaso",
    ),
    CosmeticDefinition(
        "cosmetic.title.vde.andarilho_dos_vales",
        "title",
        "Andarilho dos Vales",
        "feat.vde.andarilho_dos_vales",
    ),
    CosmeticDefinition(
        "cosmetic.title.vde.sobrevivente_do_berco",
        "title",
        "Sobrevivente do Berço",
        "feat.vde.o_berco_silencia",
    ),
    CosmeticDefinition(
        "cosmetic.title.vde.cacador_dos_vales",
        "title",
        "Caçador dos Vales",
        "feat.vde.cacador_dos_vales",
    ),
    CosmeticDefinition(
        "cosmetic.title.vde.nome_entalhado",
        "title",
        "Nome Entalhado",
        "feat.vde.nomes_presos_madeira",
    ),
    CosmeticDefinition(
        "cosmetic.frame.vde.vales_dos_enforcados",
        "frame",
        "Vales dos Enforcados",
        "feat.vde.vales_dos_enforcados",
    ),
    CosmeticDefinition(
        "cosmetic.frame.vde.pedra_enlacada",
        "frame",
        "Pedra Enlaçada",
        "feat.vde.a_rede_nao_dorme",
    ),
    CosmeticDefinition(
        "cosmetic.frame.vde.raiz_fraturada",
        "frame",
        "Raiz Fraturada",
        "feat.vde.raizes_fraturadas",
    ),
    CosmeticDefinition(
        "cosmetic.appearance.vde.sobrevivente_dos_vales",
        "appearance",
        "Sobrevivente dos Vales",
        "feat.vde.entre_galhos_e_presas",
    ),
    CosmeticDefinition(
        "cosmetic.title.varzeas.andarilho_da_salmoura",
        "title",
        "Andarilho da Salmoura",
        "feat.varzeas.o_pulso_sob_a_lama",
        "Várzeas Carmesins",
    ),
    CosmeticDefinition(
        "cosmetic.title.varzeas.guardiao_dos_diques",
        "title",
        "Guardião dos Diques",
        "feat.varzeas.entre_os_diques",
        "Várzeas Carmesins",
    ),
    CosmeticDefinition(
        "cosmetic.title.varzeas.testemunha_de_hemaris",
        "title",
        "Testemunha de Hemaris",
        "feat.varzeas.nome_recuperado",
        "Várzeas Carmesins",
    ),
    CosmeticDefinition(
        "cosmetic.title.varzeas.persistente_sem_protocolo",
        "title",
        "Persistente sem Protocolo",
        "feat.varzeas.quarentena_encerrada",
        "Várzeas Carmesins",
    ),
    CosmeticDefinition(
        "cosmetic.frame.varzeas.ferruginosa",
        "frame",
        "Moldura Ferruginosa",
        "feat.varzeas.sem_paciente",
        "Várzeas Carmesins",
    ),
    CosmeticDefinition(
        "cosmetic.frame.varzeas.vidro_escurecido",
        "frame",
        "Moldura de Vidro Escurecido",
        "feat.varzeas.fluxo_contido",
        "Várzeas Carmesins",
    ),
    CosmeticDefinition(
        "cosmetic.appearance.varzeas.sobrevivente",
        "appearance",
        "Sobrevivente das Várzeas",
        "feat.varzeas.matriz_silenciada",
        "Várzeas Carmesins",
    ),
    CosmeticDefinition(
        "cosmetic.title.confins.testemunha_rota",
        "title",
        "Testemunha de Rota",
        "achievement.confins.primeira_marcha",
    ),
    CosmeticDefinition(
        "cosmetic.title.confins.leitor_incoerencias",
        "title",
        "Leitor de Incoerências",
        "achievement.confins.avesso_nomeado",
    ),
    CosmeticDefinition(
        "cosmetic.frame.confins.arquivo_duplo",
        "frame",
        "Arquivo Duplo",
        "achievement.confins.cadeia_ruptura",
    ),
    CosmeticDefinition(
        "cosmetic.frame.confins.marcos_do_veu",
        "frame",
        "Marcos do Véu",
        # v1.74: a fonte não diz como se ganha; o autor pediu uma forma simples. Ganha-se
        # com a mesma conquista da Cadeia da Ruptura (regra inventada, a rever).
        "achievement.confins.cadeia_ruptura",
    ),
    CosmeticDefinition(
        "cosmetic.frame.confins.ultima_referencia",
        "frame",
        "Última Referência",
        "achievement.confins.regente_primeira",
    ),
    CosmeticDefinition(
        "cosmetic.title.confins.guardiao_testemunhas",
        "title",
        "Guardião de Testemunhas",
        "achievement.confins.s36",
    ),
    CosmeticDefinition(
        "cosmetic.appearance.confins.viajante_veu",
        "appearance",
        "Viajante do Véu",
        "achievement.confins.regiao",
    ),
    CosmeticDefinition(
        "cosmetic.frame.altos.contrapeso_partido",
        "frame",
        "Contrapeso Partido",
        "achievement.altos.pedreira_primeira",
    ),
    CosmeticDefinition(
        "cosmetic.frame.altos.ponte_de_fuligem",
        "frame",
        "Ponte de Fuligem",
        "achievement.altos.bastilha_primeira",
    ),
    CosmeticDefinition(
        "cosmetic.frame.altos.altos_cinereos",
        "frame",
        "Altos Cinéreos",
        "achievement.altos.regiao",
    ),
    CosmeticDefinition(
        "cosmetic.appearance.altos.sobrevivente_dos_altos",
        "appearance",
        "Sobrevivente dos Altos",
        "achievement.altos.colosso_silenciado",
    ),
    *(
        CosmeticDefinition(cosmetic_id, kind, name, None, "Chamado de Asterion")
        for cosmetic_id, kind, name in (
            ("cosmetic.title.chamado.guia_da_estrada", "title", "Guia da Estrada"),
            ("cosmetic.title.chamado.voz_que_reune", "title", "Voz que Reúne"),
            ("cosmetic.frame.chamado.laco_das_cinzas", "frame", "Laço das Cinzas"),
            (
                "cosmetic.frame.chamado.circulo_dos_caminhantes",
                "frame",
                "Círculo dos Caminhantes",
            ),
            (
                "cosmetic.appearance.chamado.arauto_de_asterion",
                "appearance",
                "Arauto de Asterion",
            ),
        )
    ),
    *(
        CosmeticDefinition(
            item.cosmetic_id, item.cosmetic_type, item.name, None, "Trilha da Crônica"
        )
        for item in CHRONICLE_COSMETICS
    ),
    *(
        CosmeticDefinition(cosmetic_id, cosmetic_type, name, None, "Batalha de Guildas")
        for cosmetic_id, cosmetic_type, name in GUILD_BATTLE_COSMETICS
    ),
    *(
        CosmeticDefinition(cosmetic_id, cosmetic_type, name, None, "Patrono de Asterion")
        for cosmetic_id, cosmetic_type, name in PATRON_COSMETICS
    ),
    # No fim: os botões de Cosméticos guardam a posição no catálogo.
    *(
        CosmeticDefinition(cosmetic_id, cosmetic_type, name, None, "Honra da Guilda")
        for cosmetic_id, cosmetic_type, name, _ in GUILD_HONOR_COSMETICS
    ),
)

# MD Cosméticos (§4–§11) e Fechamento Feitos/Cosméticos (§3, §4, §6): Raridade e emoji de
# cada cosmético do catálogo, por nome. As descrições só existem onde um MD as define.
_RARITY_AND_EMOJI = {
    "Ouvido no Chão": ("Comum", "🌱"),
    "Moldura do Sino Abafado": ("Raro", "🔕"),
    "Quem Conta no Escuro": ("Raro", "🕯️"),
    "Moldura do Nó de Turnos": ("Raro", "🪢"),
    "Segunda Testemunha": ("Épico", "👁️"),
    "Moldura da Água Erguida": ("Épico", "🌊"),
    "Sem Lugar na Fila": ("Épico", "🚶"),
    "Moldura das Duas Colunas": ("Lendário", "🪶"),
    "Quem Não Confirmou": ("Lendário", "🤐"),
    "Moldura da Palavra Acesa": ("Lendário", "🔥"),
    "Andarilho de Nareth": ("Raro", "🧭"),
    "Sobrevivente do Eixo": ("Épico", "🪨"),
    "Eixo Fraturado": ("Raro", "🧱"),
    "Caçador de Nareth": ("Raro", "🐺"),
    "Sobrevivente de Nareth": ("Raro", "🧍"),
    "Sem Norte": ("Épico", "🧭"),
    "Meridiano Antigo": ("Épico", "🗿"),
    "Planícies de Nareth": ("Lendário", "🌾"),
    "Andarilho das Cinzas": ("Comum", "🥾"),
    "Vigia das Cinzas": ("Raro", "🔥"),
    "Pedra Fraturada": ("Raro", "🪨"),
    "Caçador do Ocaso": ("Raro", "🐾"),
    "Errante das Cinzas": ("Épico", "🌫️"),
    "Nome Apagado": ("Épico", "📜"),
    "Vigília Antiga": ("Épico", "🕯️"),
    "Ocaso": ("Lendário", "🌘"),
    "Andarilho dos Vales": ("Comum", "🥾"),
    "Sobrevivente do Berço": ("Raro", "🌱"),
    "Caçador dos Vales": ("Raro", "🏹"),
    "Nome Entalhado": ("Épico", "🪵"),
    "Vales dos Enforcados": ("Épico", "🪢"),
    "Pedra Enlaçada": ("Épico", "🌀"),
    "Raiz Fraturada": ("Raro", "🌿"),
    "Sobrevivente dos Vales": ("Lendário", "🏞️"),
    "Andarilho da Salmoura": ("Raro", "🧂"),
    "Guardião dos Diques": ("Épico", "🛡️"),
    "Testemunha de Hemaris": ("Épico", "👁️"),
    "Persistente sem Protocolo": ("Lendário", "⚙️"),
    "Moldura Ferruginosa": ("Raro", "🔩"),
    "Moldura de Vidro Escurecido": ("Épico", "🪟"),
    "Sobrevivente das Várzeas": ("Épico", "🌊"),
    "Testemunha de Rota": ("Raro", "🛤️"),
    "Leitor de Incoerências": ("Épico", "🔍"),
    "Arquivo Duplo": ("Épico", "🗃️"),
    "Última Referência": ("Lendário", "📍"),
    "Marcos do Véu": ("Épico", "🪨"),
    "Guardião de Testemunhas": ("Épico", "🗝️"),
    "Viajante do Véu": ("Lendário", "🕸️"),
    "Contrapeso Partido": ("Raro", "⛓️"),
    "Ponte de Fuligem": ("Épico", "🌉"),
    "Altos Cinéreos": ("Lendário", "⛰️"),
    "Sobrevivente dos Altos": ("Lendário", "🌬️"),
    "Guia da Estrada": ("Raro", "🗺️"),
    "Voz que Reúne": ("Épico", "📯"),
    "Laço das Cinzas": ("Raro", "🪢"),
    "Círculo dos Caminhantes": ("Épico", "🔵"),
    "Arauto de Asterion": ("Lendário", "🪽"),
    "Ouvinte dos Ecos": ("Comum", "👂"),
    "Moldura do Pulso": ("Raro", "🫀"),
    "Testemunha da Convergência": ("Raro", "🔮"),
    "Moldura das Leituras Cruzadas": ("Épico", "📚"),
    "Manto de Quem Respondeu": ("Épico", "🧥"),
    "Contador de Pulsos": ("Épico", "⏱️"),
    "Moldura do Marco Gasto": ("Raro", "📏"),
    "Que Seguiu o Eco": ("Épico", "🔊"),
    "Vestes do Itinerante dos Ecos": ("Lendário", "🎒"),
    "Leitor de Inscrições Mudas": ("Lendário", "🪶"),
    "Moldura das Seis Estradas": ("Lendário", "6️⃣"),
    "Voz entre os Ecos": ("Lendário", "🗣️"),
    "Traje do Registrador de Campo": ("Épico", "📝"),
    "Moldura da Sequência Interrompida": ("Lendário", "⛓️"),
    "Manto da Última Leitura": ("Mítico", "📖"),
    "Campeão da Vigília": ("Mítico", "🏆"),
    "Estandarte Invicto": ("Mítico", "🚩"),
    "Linha que Não Cedeu": ("Lendário", "🧱"),
    "Frente Firme": ("Lendário", "⚔️"),
    "Veterano das Frentes": ("Épico", "🎖️"),
    "Patrono das Cinzas": ("Raro", "🪙"),
    "Vigília do Patrono": ("Raro", "🕯️"),
    "Aliado do Refúgio": ("Épico", "🤝"),
    "Guardião da Chama": ("Épico", "🔥"),
    "Luz do Refúgio": ("Lendário", "💡"),
    "Chama Perene": ("Lendário", "🔥"),
    "Manto do Patrono": ("Mítico", "👑"),
    "Portador do Estandarte": ("Raro", "🚩"),
    "Juramento de Ferro": ("Épico", "⛓️"),
    "Lenda da Bandeira": ("Lendário", "🏴"),
    "Coroa das Cinzas": ("Lendário", "👑"),
    "Traje da Bandeira": ("Lendário", "🧍"),
}
_COSMETIC_DESCRIPTIONS = {
    "Marcos do Véu": (
        "Uma moldura de marcos de pedra alinhados ao longo de uma estrada que o Véu "
        "tentou apagar."
    ),
    "Sobrevivente de Nareth": (
        "Uma aparência marcada por tudo aquilo que foi deixado para trás e pelo que "
        "precisou ser enfrentado para continuar avançando."
    ),
    "Andarilho de Nareth": (
        "Um nome conquistado por aqueles que atravessaram Nareth e seguiram adiante "
        "mesmo quando os caminhos deixaram de oferecer respostas."
    ),
    "Eixo Fraturado": (
        "Uma moldura marcada pelas rupturas de um caminho que já não pode ser "
        "percorrido da mesma forma."
    ),
}
# Descrições aprovadas pelo autor (apresentação apenas, sem poder, atributo ou bônus) para os
# cosméticos que os MDs não descrevem.
_APPROVED_DESCRIPTIONS = {
    "Sobrevivente do Eixo": (
        "Um nome dado a quem atravessou o que restou do Eixo e ainda carrega "
        "consigo o silêncio daquela travessia."
    ),
    "Caçador de Nareth": (
        "Um nome de quem aprendeu a ler os rastros das planícies e a enfrentar "
        "o que se move sob o horizonte."
    ),
    "Sem Norte": (
        "Um nome para quem seguiu adiante quando nenhum caminho coincidia com o"
        " outro e a direção deixou de ser uma certeza."
    ),
    "Meridiano Antigo": (
        "Uma moldura marcada pelas linhas de uma rede antiga, que ainda mede o "
        "mundo mesmo depois de esquecida."
    ),
    "Planícies de Nareth": (
        "Uma moldura que guarda a vastidão aberta das planícies, para quem as "
        "percorreu de ponta a ponta."
    ),
    "Andarilho das Cinzas": (
        "Um nome conquistado por quem atravessou os caminhos do Ocaso e deixou "
        "para trás as primeiras cinzas da jornada."
    ),
    "Vigia das Cinzas": (
        "Um nome de quem enfrentou o que ainda guardava a estrada e permaneceu "
        "de pé entre as ruínas."
    ),
    "Pedra Fraturada": (
        "Uma moldura de pedra rachada, lembrança dos lugares que foram partidos"
        " e ainda assim permaneceram."
    ),
    "Caçador do Ocaso": (
        "Um nome de quem aprendeu a conhecer as criaturas das Terras do Ocaso e a enfrentá-las."
    ),
    "Errante das Cinzas": (
        "Uma aparência de quem vaga entre as cinzas e carrega a poeira daquilo "
        "que já foi um caminho."
    ),
    "Nome Apagado": (
        "Um nome para quem reuniu registros de nomes que o tempo quase apagou e"
        " os manteve lembrados."
    ),
    "Vigília Antiga": (
        "Uma moldura que lembra uma guarda antiga, ainda de pé quando todo o resto já se calou."
    ),
    "Ocaso": (
        "Uma moldura reservada a quem concluiu a travessia das Terras do Ocaso "
        "e viu a luz se despedir."
    ),
    "Andarilho dos Vales": (
        "Um nome de quem percorreu os caminhos estreitos dos Vales e seguiu "
        "adiante entre as árvores."
    ),
    "Sobrevivente do Berço": (
        "Um nome de quem saiu do Berço com vida e carrega consigo o que ali permaneceu em silêncio."
    ),
    "Caçador dos Vales": (
        "Um nome de quem enfrentou o que habita entre os galhos e as presas dos Vales."
    ),
    "Nome Entalhado": (
        "Um nome gravado na madeira, para quem fez questão de lembrar aqueles "
        "que ali ficaram presos."
    ),
    "Vales dos Enforcados": (
        "Uma moldura de galhos retorcidos, lembrança de um lugar que não se "
        "esquece depois de atravessado."
    ),
    "Pedra Enlaçada": (
        "Uma moldura de pedra presa em fios e raízes, como uma rede que nunca descansa."
    ),
    "Raiz Fraturada": (
        "Uma moldura de raízes partidas, marcada por tudo o que se rompeu sob a"
        " terra e seguiu crescendo."
    ),
    "Sobrevivente dos Vales": (
        "Uma aparência marcada pela mata fechada e pelas feridas de quem "
        "atravessou os Vales dos Enforcados."
    ),
    "Andarilho da Salmoura": (
        "Um nome de quem percorreu as terras banhadas pela salmoura e aprendeu "
        "a seguir adiante entre elas."
    ),
    "Guardião dos Diques": (
        "Um nome para quem ajudou a manter de pé o que contém a maré e protege o que ainda resta."
    ),
    "Testemunha de Hemaris": (
        "Um nome de quem viu o que se passou em Hemaris e guarda a lembrança "
        "daquilo que presenciou."
    ),
    "Persistente sem Protocolo": (
        "Um nome de quem seguiu em frente quando nenhuma regra servia e foi "
        "preciso insistir por conta própria."
    ),
    "Contrapeso Partido": (
        "Uma moldura de basalto e correntes, marcada por cargas que já não sustentam peso algum."
    ),
    "Ponte de Fuligem": (
        "Uma moldura de cabos tensos e vigas escurecidas, que ainda geme sob o vento."
    ),
    "Altos Cinéreos": (
        "Uma moldura reservada a quem atravessou o vento, o basalto e o vazio "
        "até o Coração do Colosso."
    ),
    "Moldura Ferruginosa": (
        "Uma moldura de metal corroído, marcada pela ferrugem das Várzeas e "
        "pelo tempo que ali passou."
    ),
    "Moldura de Vidro Escurecido": (
        "Uma moldura de vidro turvo, que devolve apenas um reflexo escuro de "
        "quem olha através dela."
    ),
    "Sobrevivente das Várzeas": (
        "Uma aparência marcada pelo sal, pela lama e pelo caminho de quem "
        "atravessou as Várzeas Carmesins."
    ),
    "Testemunha de Rota": (
        "Um nome de quem acompanhou uma rota até o fim e pode contar o que ela revelou."
    ),
    "Leitor de Incoerências": (
        "Um nome de quem aprendeu a notar o que não se encaixa e a apontar onde"
        " o registro se contradiz."
    ),
    "Arquivo Duplo": (
        "Uma moldura de registros sobrepostos, em que cada página guarda uma "
        "versão diferente da mesma história."
    ),
    "Última Referência": (
        "Uma moldura reservada a quem alcançou o último ponto de referência e continuou adiante."
    ),
    "Guardião de Testemunhas": (
        "Um nome de quem protegeu aqueles que viram demais e manteve seus relatos a salvo."
    ),
    "Viajante do Véu": (
        "Uma aparência de quem atravessou os Confins do Véu e voltou carregando seus fios."
    ),
    "Guia da Estrada": (
        "Um nome de quem mostra o caminho a outros aventureiros e torna a estrada menos solitária."
    ),
    "Voz que Reúne": (
        "Um nome de quem chama outros à sua volta e faz de caminhantes dispersos uma só companhia."
    ),
    "Laço das Cinzas": (
        "Uma moldura de fios entrelaçados, que lembra os vínculos formados ao longo da estrada."
    ),
    "Círculo dos Caminhantes": (
        "Uma moldura em círculo, para quem caminha ao lado de outros e compartilha a jornada."
    ),
    "Arauto de Asterion": (
        "Uma aparência de quem leva o chamado de Asterion adiante e o anuncia por onde passa."
    ),
    "Ouvinte dos Ecos": (
        "Um nome de quem parou para escutar os ecos e guardou aquilo que eles repetiram."
    ),
    "Moldura do Pulso": (
        "Uma moldura que lembra um pulso constante, marcando o ritmo de algo "
        "que ainda não terminou."
    ),
    "Testemunha da Convergência": (
        "Um nome de quem presenciou a Convergência e pode afirmar que ela aconteceu."
    ),
    "Moldura das Leituras Cruzadas": (
        "Uma moldura de páginas sobrepostas, para quem comparou muitas leituras"
        " até que elas se encontrassem."
    ),
    "Manto de Quem Respondeu": (
        "Uma aparência de manto simples, de quem respondeu ao chamado quando poucos o fizeram."
    ),
    "Contador de Pulsos": (
        "Um nome de quem acompanhou cada pulso e manteve a conta do que se repetia."
    ),
    "Moldura do Marco Gasto": (
        "Uma moldura de pedra desgastada, como um marco que já guiou muitos antes de ficar apagado."
    ),
    "Que Seguiu o Eco": (
        "Um nome de quem seguiu um eco até a sua origem sem saber onde ele terminaria."
    ),
    "Vestes do Itinerante dos Ecos": (
        "Uma aparência de viagem longa, desgastada pelas muitas estradas que os ecos percorreram."
    ),
    "Leitor de Inscrições Mudas": (
        "Um nome de quem soube ler inscrições que já não diziam nada a ninguém."
    ),
    "Moldura das Seis Estradas": (
        "Uma moldura que reúne seis caminhos em um só, para quem percorreu todos eles."
    ),
    "Voz entre os Ecos": (
        "Um nome de quem se fez ouvir entre os ecos e teve a própria voz respondida."
    ),
    "Traje do Registrador de Campo": (
        "Uma aparência de quem anota tudo o que vê, para que nada seja "
        "esquecido depois da travessia."
    ),
    "Moldura da Sequência Interrompida": (
        "Uma moldura de elos partidos, marca de uma sequência que foi cortada antes do fim."
    ),
    "Manto da Última Leitura": (
        "Uma aparência reservada a quem chegou à última leitura e encerrou "
        "aquilo que os ecos começaram."
    ),
    "Campeão da Vigília": (
        "Um nome de prestígio de quem se destacou entre as guildas na Batalha da Vigília."
    ),
    "Estandarte Invicto": (
        "Uma moldura em forma de estandarte, para a guilda que manteve a "
        "bandeira erguida até o fim."
    ),
    "Linha que Não Cedeu": (
        "Um nome de quem sustentou a linha de frente quando tudo à volta recuava."
    ),
    "Frente Firme": "Uma moldura que lembra a firmeza de uma frente que não se deixou dobrar.",
    "Veterano das Frentes": (
        "Um nome de quem esteve em muitas frentes e carrega a experiência de cada uma delas."
    ),
    "Patrono das Cinzas": (
        "Um nome de quem sustenta Asterion e ajuda a manter acesa a chama entre as cinzas."
    ),
    "Vigília do Patrono": (
        "Uma moldura de vela acesa, em reconhecimento a quem ajuda a manter a vigília."
    ),
    "Aliado do Refúgio": "Um nome de quem se mantém ao lado do Refúgio e ajuda a protegê-lo.",
    "Guardião da Chama": "Um nome de quem cuida da chama para que ela não se apague.",
    "Luz do Refúgio": (
        "Uma moldura de luz suave, que lembra o calor de um abrigo em meio à escuridão."
    ),
    "Chama Perene": (
        "Uma moldura de chama que não se apaga, reservada a quem sustenta o "
        "Refúgio por muito tempo."
    ),
    "Manto do Patrono": "Uma aparência nobre, reservada aos maiores apoiadores de Asterion.",
    "Portador do Estandarte": (
        "Um nome de quem ergue a bandeira da Guilda quando ela ainda dá os primeiros passos."
    ),
    "Juramento de Ferro": (
        "Uma moldura de ferro rebitado, marca de uma promessa que a Guilda não deixou "
        "enferrujar."
    ),
    "Lenda da Bandeira": (
        "Um nome de quem carregou a bandeira até ela se tornar história contada em toda Asterion."
    ),
    "Traje da Bandeira": (
        "Cada remendo lembra uma batalha, cada mancha de cinza, uma estrada vencida em "
        "companhia. Só veste este traje quem ajudou a erguer a bandeira quando ela ainda "
        "era pouco mais que um pano ao vento."
    ),
    "Coroa das Cinzas": (
        "Uma moldura coroada de brasas, reservada à Guilda que alcançou o topo da própria Honra."
    ),
}
# Fase C1 (2026-12-03): a descrição de cada Aparência conta a história dela.
_APPEARANCE_LORE = {
    "Viajante de Asterion": (
        "Ninguém sabe quem costurou a primeira destas capas. Contam que ela passou de "
        "ombro em ombro pelas estradas, sempre deixada no último abrigo por quem não "
        "precisava mais dela, e sempre encontrada por quem estava só começando. Vesti-la é "
        "aceitar que você também vai deixá-la para alguém, um dia."
    ),
    "Sobrevivente de Nareth": (
        "Quando os marcos de Nareth pararam de apontar o caminho, as caravanas se perderam "
        "nas planícies por semanas. Os poucos que voltaram vinham vestidos com o que "
        "sobrou das tendas e das bandeiras. Desde então, quem atravessa Nareth sem norte e "
        "volta ganha o direito de usar a mesma roupa remendada."
    ),
    "Errante das Cinzas": (
        "Os primeiros que cruzaram o Ocaso depois da queda do céu voltaram cobertos de "
        "fuligem, e a fuligem nunca saiu. Os vilarejos passaram a chamá-los de Errantes "
        "das Cinzas, metade com medo, metade com respeito. O manto é herança deles: quem o "
        "veste prometeu não esquecer o que o fogo levou."
    ),
    "Sobrevivente dos Vales": (
        "Nos Vales dos Enforcados, os condenados eram deixados nas árvores para que a mata "
        "decidisse o fim. Alguns cortaram as cordas e fugiram pela floresta, vestidos com "
        "o couro que arrancaram dos próprios carrascos. Os poucos que desceram vivos "
        "guardaram um pedaço de corda, para lembrar que escaparam."
    ),
    "Sobrevivente dos Altos": (
        "Uma aparência marcada pelo vento, pela fuligem e pelo peso de quem atravessou "
        "os Altos Cinéreos."
    ),
    "Sobrevivente das Várzeas": (
        "Na noite em que a água das Várzeas ficou vermelha, as vilas da margem afundaram "
        "antes do amanhecer. Quem sobreviveu passou dias agarrado aos telhados, com a "
        "roupa encharcada de sal e lama rubra. Ninguém lavou essas roupas depois: elas são "
        "o registro do que a várzea levou."
    ),
    "Viajante do Véu": (
        "Os primeiros a entrar nos Confins do Véu voltaram mudos, e as roupas deles nunca "
        "pararam de se mexer. Os fios pálidos cresceram na trama enquanto dormiam, como se "
        "algo do outro lado quisesse acompanhá-los. Hoje, quem volta do Véu veste o traje "
        "por escolha, para avisar aos outros que já cruzou o limite."
    ),
    "Arauto de Asterion": (
        "Quando as regiões ainda não se falavam, os Arautos levavam notícias de uma "
        "muralha a outra, a pé e sem escolta. Muitos não chegaram. As vestes com asas "
        "bordadas passaram a ser dadas a quem carregasse o chamado de Asterion até o fim "
        "do caminho, custe o que custar."
    ),
    "Manto de Quem Respondeu": (
        "Quando o chamado ecoou pela primeira vez, poucos atenderam. Esses poucos não "
        "pediram brasão nem título; amarraram um nó de corda no fecho do manto e partiram. "
        "O nó virou o único sinal entre eles, e só quem estava lá desde o começo sabe "
        "dá-lo do jeito certo."
    ),
    "Vestes do Itinerante dos Ecos": (
        "Os Itinerantes seguiam os ecos de lugar em lugar, recolhendo o que cada um "
        "deixava para trás: uma pedra, um botão, um bilhete sem assinatura. Cada objeto ia "
        "para um bolso costurado na hora, até as roupas pesarem mais do que a bolsa. Quem "
        "as veste herda os bolsos e a promessa de continuar recolhendo."
    ),
    "Traje do Registrador de Campo": (
        "Depois que os arquivos de Asterion queimaram, alguns decidiram anotar tudo de "
        "novo, à mão, no próprio campo. Os Registradores andavam com tinta, cera e carvão, "
        "e escreviam até quando o chão tremia. O casaco é deles, e lembra que o que não se "
        "escreve some nas cinzas."
    ),
    "Manto da Última Leitura": (
        "Os ecos deixaram uma frase escrita pela metade em todas as ruínas que tocaram. Só "
        "alguns conseguiram ler a frase inteira, e quem leu nunca contou o final. O manto, "
        "coberto de letras que mudam de lugar, é dado a quem chegou à última página e "
        "fechou o que os ecos haviam aberto."
    ),
    "Manto do Patrono": (
        "Quando a estrada ainda estava sendo aberta, alguns sustentaram Asterion com o que "
        "tinham: ouro, abrigo, ferramentas e tempo. Não lutaram nas linhas de frente, mas "
        "sem eles não haveria linha nenhuma. O manto leva a gratidão de quem veio depois e "
        "o nome de quem ajudou a abrir o caminho."
    ),
}
# v1.85: lore de Títulos e Molduras no mesmo estilo das Aparências (história curta, sem
# números, bônus ou regras). Nomes, emojis, raridades e preços continuam nos blocos acima.
_TITLE_AND_FRAME_LORE = {
    # Títulos
    "Andarilho de Nareth": (
        "Nas planícies de Nareth, os marcos caíram um a um, e quem seguiu sem eles ganhou o "
        "nome de Andarilho. Não havia estrada a seguir, então cada passo virou a própria "
        "direção. Quem carrega o título sabe que o caminho se faz andando."
    ),
    "Sobrevivente do Eixo": (
        "O Eixo foi o primeiro caminho a se partir em Nareth. Os que o atravessaram quando a "
        "terra se abriu raramente falam do que viram. O título fica para quem saiu do outro "
        "lado e ainda ouve o silêncio daquela travessia."
    ),
    "Caçador de Nareth": (
        "Ninguém caça nas planícies sem aprender a ler o chão. Os caçadores de Nareth "
        "reconhecem o rastro antes do animal e o perigo antes do rastro. Este título é para "
        "quem aprendeu a enfrentar o que se move sob o horizonte."
    ),
    "Sem Norte": (
        "Quando as bússolas de Nareth começaram a girar sem parar, alguns seguiram mesmo "
        "assim. Não sabiam para onde iam, só que não podiam ficar parados. O título é dado a "
        "quem entendeu que a direção nem sempre é certeza, e que andar também é uma escolha."
    ),
    "Andarilho das Cinzas": (
        "As primeiras cinzas do Ocaso caíram sobre estradas que ainda eram novas. Os que as "
        "atravessaram voltaram com as botas marcadas e a voz rouca. O título guarda a memória "
        "da primeira travessia, quando ainda não se sabia o que viria depois."
    ),
    "Vigia das Cinzas": (
        "Em algumas ruínas do Ocaso, uma guarda ficou de pé depois que ninguém mais voltou "
        "para render os postos. Quem se manteve no lugar, entre o fogo e a poeira, recebeu o "
        "título de Vigia. Vigiar aqui é impedir que a escuridão ocupe o que restou."
    ),
    "Caçador do Ocaso": (
        "As criaturas das Terras do Ocaso não se deixam encontrar com facilidade, e quem as "
        "enfrenta aprende seus hábitos à força. Os caçadores mais antigos eram reconhecidos "
        "pelas marcas de patas que deixavam nas pedras. O título é sinal de quem conhece a "
        "presa e a própria sombra."
    ),
    "Nome Apagado": (
        "Muitos nomes foram arrancados dos registros do Ocaso quando as torres caíram. Alguém "
        "decidiu guardar os que restaram e escrevê-los de novo, à mão, um por um. O título é "
        "para quem se recusa a deixar um nome desaparecer sem deixar rastro."
    ),
    "Andarilho dos Vales": (
        "Os caminhos dos Vales dos Enforcados são estreitos, e cada curva parece levar a outra "
        "árvore. Quem os percorreu sem se perder recebeu o título de Andarilho, dito com "
        "respeito por quem ficou para trás. Atravessar a mata é uma coisa; sair dela, outra."
    ),
    "Sobrevivente do Berço": (
        "O Berço foi onde a vida dos Vales começou a se organizar, e também onde muita gente "
        "foi levada pela primeira vez. Quem saiu de lá com vida recebeu este título. Ele não "
        "celebra uma vitória, só lembra que alguém voltou para contar."
    ),
    "Caçador dos Vales": (
        "Entre os galhos dos Vales dos Enforcados, a caça se faz com paciência e silêncio. Os "
        "caçadores locais dizem que, às vezes, a presa é a própria floresta. O título é para "
        "quem distingue o que se move entre as árvores do que apenas as balança."
    ),
    "Nome Entalhado": (
        "Nos troncos dos Vales, cada nome entalhado é um aviso ou uma promessa. Quem começou a "
        "gravar os nomes dos que se perderam ali fez do tronco um registro. O título pertence "
        "a quem decidiu que ninguém seria esquecido pela floresta."
    ),
    "Andarilho da Salmoura": (
        "As terras da Várzea são banhadas por uma água salgada que corrói o ferro e tinge as "
        "roupas. Quem caminha ali por tempo suficiente aprende cada poça e cada margem "
        "traiçoeira. O título é de quem seguiu adiante sobre o sal."
    ),
    "Guardião dos Diques": (
        "Os diques das Várzeas Carmesins seguram uma maré que nunca descansa. Por muito tempo, "
        "poucos aceitaram cuidar deles, e quase nenhum recebeu glória por isso. O título vai "
        "para quem ajudou a manter de pé o que separa a vila da água."
    ),
    "Testemunha de Hemaris": (
        "Hemaris guardou seus acontecimentos com cuidado, e poucos estiveram lá para vê-los. "
        "Quem presenciou a cidade num de seus momentos mais difíceis passou a ser chamado de "
        "Testemunha. É um título pesado, porque quem o recebe precisa contar a verdade."
    ),
    "Persistente sem Protocolo": (
        "Quando as regras das antigas guildas deixaram de servir, alguns continuaram por conta "
        "própria, sem ordem nem ajuda. O título reconhece quem insistiu quando ninguém mais "
        "dizia o que fazer. Não há regra para isso, só a teimosia de seguir."
    ),
    "Testemunha de Rota": (
        "Algumas rotas do Véu parecem não levar a lugar nenhum, até que alguém chega ao fim e "
        "percebe o que estavam escondendo. Quem acompanhou um caminho inteiro até o último "
        "marco pode contar o que encontrou. O título prova que a rota valeu a pena."
    ),
    "Leitor de Incoerências": (
        "Nos Confins do Véu, os registros se contradizem com frequência, e a contradição costuma "
        "ser a primeira pista. Quem aprendeu a notar o que não se encaixa recebeu o título de "
        "Leitor. Ler, aqui, é perceber onde o texto mente."
    ),
    "Guardião de Testemunhas": (
        "Quem viu demais no Véu raramente volta a dormir em paz. Alguns se dispõem a proteger "
        "essas pessoas, guardando seus relatos e seus nomes. O título é para quem garante que "
        "o que foi visto não se perca e que quem viu não seja calado."
    ),
    "Guia da Estrada": (
        "Antes que as estradas tivessem nome, alguém precisava mostrar o caminho a quem chegava "
        "perdido. Os guias dessa época eram os primeiros a voltar para buscar quem ficou para "
        "trás. O título é dado a quem faz o mesmo pelos outros aventureiros."
    ),
    "Voz que Reúne": (
        "Entre viajantes dispersos, sempre há alguém que começa a chamar os outros pelo nome. "
        "Essa voz junta caminhantes que nunca tinham se visto e faz deles uma companhia. O "
        "título é para quem torna a estrada menos solitária."
    ),
    "Campeão da Vigília": (
        "Na Batalha da Vigília, as guildas se enfrentaram de um lado a outro da muralha. O "
        "campeão foi o nome que ficou gravado nos registros, lembrado por quem estava na linha "
        "de frente. O título reconhece quem se destacou entre todos."
    ),
    "Linha que Não Cedeu": (
        "Quando a frente começou a recuar, alguns guerreiros ficaram onde estavam. Não por "
        "ordem, mas por recusa. O título é dado a quem sustentou a linha enquanto tudo à volta "
        "indicava que era hora de recuar."
    ),
    "Veterano das Frentes": (
        "Cada frente de batalha deixa uma marca em quem a atravessa, e quem sobrevive a muitas "
        "acumula essas marcas. Os veteranos se reconhecem pela calma diante do combate e pela "
        "memória de cada campo. O título é para quem sabe o que cada frente custou."
    ),
    "Patrono das Cinzas": (
        "Entre as cinzas do Ocaso, nem tudo se perdeu. Alguns mantiveram vivas as obras de "
        "Asterion com recursos e apoio, mesmo quando ninguém mais se arriscava. O título é para "
        "quem sustenta a chama com o que tem."
    ),
    "Aliado do Refúgio": (
        "O Refúgio sobrevive porque muita gente decidiu ficar do lado dele. Esses aliados nem "
        "sempre aparecem nos registros, mas suas mãos estão em cada parede erguida. O título "
        "lembra quem escolheu proteger o abrigo quando era mais fácil partir."
    ),
    "Guardião da Chama": (
        "No centro do Refúgio, uma chama precisa ser alimentada todas as noites, ou ninguém "
        "enxerga o caminho de volta. Quem cuida dela recebe o título de Guardião. É um trabalho "
        "silencioso, feito longe dos olhares, mas sem ele o abrigo se apaga."
    ),
    "Ouvinte dos Ecos": (
        "Os ecos de Asterion não são fáceis de escutar. Quem parou para ouvi-los com atenção, "
        "sem pressa, aprendeu a reconhecer o que eles repetiam. O título é para quem guardou "
        "aquilo que o silêncio devolveu."
    ),
    "Testemunha da Convergência": (
        "A Convergência aconteceu diante de poucos olhos, e nem todos acreditaram que tivesse "
        "de fato acontecido. Quem esteve presente pode afirmar o que viu, sem medo de "
        "contradição. O título é a prova de uma presença."
    ),
    "Contador de Pulsos": (
        "Os pulsos da cidade marcam o tempo de um jeito que poucos percebem. Quem começou a "
        "anotar cada batida descobriu padrões que ninguém tinha visto. O título é para quem "
        "sabe contar o tempo que os outros deixam passar."
    ),
    "Que Seguiu o Eco": (
        "Um eco chegou até um caminhante, distante e sem explicação, e ele decidiu segui-lo. A "
        "estrada o levou por lugares sem nome, até que o som se calou. O título lembra que "
        "alguns caminhos começam com um simples som."
    ),
    "Leitor de Inscrições Mudas": (
        "Há inscrições nas ruínas que já não dizem nada a ninguém. Ainda assim, alguns "
        "aprenderam a lê-las e descobriram o que a pedra guardava antes de silenciar. O título "
        "é para quem ouve o que ninguém mais escuta."
    ),
    "Voz entre os Ecos": (
        "Num lugar onde todos só escutavam, alguém decidiu falar. O eco respondeu, e a fala "
        "voltou transformada, mas ainda reconhecível. O título é dado a quem se fez ouvir "
        "quando o silêncio parecia mais seguro."
    ),
    # Molduras
    "Eixo Fraturado": (
        "Esta moldura nasceu de um caminho que se partiu no meio de Nareth. Suas bordas parecem "
        "ter sido cortadas por algo que não queria ser seguido. Quem a usa lembra que nem toda "
        "estrada continua inteira depois da travessia."
    ),
    "Meridiano Antigo": (
        "Antes que as planícies tivessem nome, uma rede de linhas foi traçada para medir o "
        "mundo. Com o tempo, as linhas se apagaram, mas a moldura guarda o desenho delas. É "
        "para quem ainda sabe medir distâncias sem precisar de marcos."
    ),
    "Planícies de Nareth": (
        "Esta moldura foi inspirada na vastidão de Nareth, onde o horizonte parece nunca chegar. "
        "Quem percorreu a região de ponta a ponta leva consigo esse espaço aberto. É a lembrança "
        "de uma terra que não tem muros para esconder o caminho."
    ),
    "Pedra Fraturada": (
        "Os lugares partidos de Asterion deixaram pedras rachadas por toda parte, e muitas ainda "
        "estão de pé. Esta moldura é feita dessas pedras e de suas fissuras. Ela lembra que "
        "quebrar não é o mesmo que cair."
    ),
    "Vigília Antiga": (
        "Antes que as torres caíssem, uma guarda antiga cuidava dos portões do Ocaso. Esta "
        "moldura reproduz o desenho das antigas sentinelas, em metal escuro e bordas gastas. "
        "Quem a usa mantém a vigília de quem já não está mais lá."
    ),
    "Ocaso": (
        "As Terras do Ocaso ficaram para trás, mas a luz que se despediu delas ainda pinta as "
        "bordas desta moldura. Ela é reservada a quem concluiu a travessia e viu o último brilho "
        "do dia. É o sinal de que a estrada do Ocaso foi vencida."
    ),
    "Vales dos Enforcados": (
        "Galhos retorcidos formam esta moldura, como os que cercam os Vales dos Enforcados desde "
        "o início. Quem atravessou a mata sabe que cada galho guarda uma história. Ela é "
        "lembrança de um lugar que não se esquece depois de atravessado."
    ),
    "Pedra Enlaçada": (
        "Esta moldura é de pedra presa em fios e raízes, que parecem tê-la segurado por muito "
        "tempo. Ninguém sabe se a pedra protege as raízes ou o contrário. Ela lembra uma rede "
        "que nunca descansa, mesmo quando tudo à volta parece parado."
    ),
    "Raiz Fraturada": (
        "As raízes dos Vales se partiram sob a terra quando algo pesado passou por cima delas. "
        "Mesmo assim, continuaram crescendo, cada uma por um caminho diferente. Esta moldura é "
        "feita dessas raízes e lembra tudo o que se rompeu e seguiu vivo."
    ),
    "Moldura Ferruginosa": (
        "As Várzeas Carmesins corroeram o metal de tudo o que tocaram, e esta moldura é um dos "
        "restos mais antigos desse processo. A ferrugem conta quanto tempo ela passou submersa "
        "na água vermelha. Quem a usa carrega a marca de um lugar que não perdoa descuidos."
    ),
    "Moldura de Vidro Escurecido": (
        "Nas Várzeas, o vidro das casas afundadas ficou turvo pelo sal e pela lama. Esta "
        "moldura foi feita com um desses vidros, recolhido da margem. Ela não mostra o mundo com "
        "clareza, apenas devolve o reflexo escuro de quem a observa."
    ),
    "Arquivo Duplo": (
        "Os registros de Asterion foram copiados mais de uma vez, e cada cópia guardou um "
        "detalhe diferente. Esta moldura reúne páginas sobrepostas, cada uma contando uma versão "
        "da mesma história. Quem a usa sabe que a verdade costuma estar entre as versões."
    ),
    "Marcos do Véu": (
        "Ao longo de uma estrada que o Véu tentou apagar, marcos de pedra foram alinhados um a "
        "um. Mesmo sem o caminho, continuam de pé, apontando para onde alguém passou. Esta "
        "moldura lembra quem seguiu os marcos quando o Véu pediu que parassem."
    ),
    "Última Referência": (
        "Há um ponto em toda rota a partir do qual nenhum mapa serve. Quem chegou até ali e "
        "continuou não tem mais referências, só a própria decisão. Esta moldura é reservada a "
        "quem ultrapassou o último marco conhecido."
    ),
    "Contrapeso Partido": (
        "Os antigos contrapesos das pontes de Nareth carregavam cargas que hoje já não sustentam "
        "peso algum. Esta moldura é de basalto e correntes partidas, tiradas de uma dessas "
        "estruturas. Ela lembra o que foi feito para equilibrar e agora apenas pende no vazio."
    ),
    "Ponte de Fuligem": (
        "Sobre os abismos dos Altos Cinéreos, há pontes de cabos e vigas escurecidas pela "
        "fuligem. Elas ainda rangem quando o vento sopra, como se avisassem que continuam "
        "lá. Esta moldura lembra a travessia de quem cruzou uma delas com medo e com fé."
    ),
    "Altos Cinéreos": (
        "Esta moldura é feita de basalto e vento, como os picos dos Altos Cinéreos, onde a "
        "fuligem não assenta. Quem chega ao Coração do Colosso atravessa o vazio e volta com "
        "essa marca. É reservada a quem enfrentou a altura e não recuou."
    ),
    "Laço das Cinzas": (
        "Entre as cinzas, fios se entrelaçam como cordas de quem prometeu não se soltar. Esta "
        "moldura reúne esses fios e lembra os vínculos que se formam ao longo da estrada. É para "
        "quem não atravessa o Ocaso sozinho."
    ),
    "Círculo dos Caminhantes": (
        "Os caminhantes costumavam se sentar em roda antes de seguir cada um para o seu lado. "
        "Esta moldura é um círculo fechado, como essa roda ao redor da fogueira. É para quem "
        "caminha ao lado de outros e divide a jornada."
    ),
    "Estandarte Invicto": (
        "Um estandarte que nunca foi abaixado, nem quando a batalha parecia perdida. Esta "
        "moldura reproduz a forma de uma bandeira erguida até o fim. É para a guilda que manteve "
        "o estandarte de pé até o último golpe."
    ),
    "Frente Firme": (
        "Esta moldura lembra uma frente de batalha que não se deixou dobrar. Suas bordas são "
        "reforçadas como uma linha de escudos encostados. Ela é dada a quem manteve o lugar "
        "quando o inimigo empurrava com força."
    ),
    "Vigília do Patrono": (
        "Uma vela acesa numa janela, para que o patrono não se perca na noite. Esta moldura "
        "reproduz essa luz pequena e constante. Ela reconhece quem ajuda a manter a vigília, "
        "mesmo quando ninguém está olhando."
    ),
    "Luz do Refúgio": (
        "Esta moldura tem a luz suave de uma lamparina que ficou acesa no Refúgio por muitas "
        "noites. Ela lembra o calor de um abrigo no meio da escuridão. Quem a usa é um lembrete "
        "de que sempre há um lugar para voltar."
    ),
    "Chama Perene": (
        "A chama do Refúgio nunca foi apagada, e esta moldura reproduz essa persistência. Suas "
        "bordas parecem se mover como fogo que não cansa. Ela é reservada a quem sustentou o "
        "Refúgio por muito tempo, noite após noite."
    ),
    "Moldura do Pulso": (
        "Couro escuro e ferro fosco nas laterais, com marcas de entalhe em intervalos regulares, "
        "como horários anotados à faca. Esta moldura lembra um pulso constante, que marca o "
        "ritmo de algo que ainda não terminou."
    ),
    "Moldura das Leituras Cruzadas": (
        "Esta moldura é feita de páginas sobrepostas e cordões de registro, como uma estante "
        "inteira de leituras comparadas. Quem a usa passou horas juntando relatos até que eles "
        "finalmente se encontrassem. Ela lembra que cada leitura conta só parte da história."
    ),
    "Moldura do Marco Gasto": (
        "Pedra e ferro com riscos de medição quase apagados, como um marco que já guiou muitos "
        "antes de ser esquecido. Esta moldura lembra o caminho percorrido por quem veio antes. "
        "É para quem sabe que um marco serve aos outros mesmo depois de apagado."
    ),
    "Moldura das Seis Estradas": (
        "Esta moldura reúne seis faixas de material, uma para cada região percorrida em Asterion, "
        "como se cada estrada tivesse deixado um pedaço de si. Quem a usa passou por todas elas. "
        "É a prova de que o caminho foi percorrido inteiro."
    ),
    "Moldura da Sequência Interrompida": (
        "Ferro gasto com uma fileira de entalhes regulares que para no meio, sem terminar. Esta "
        "moldura é marca de uma sequência cortada antes do fim. Ela lembra que algumas histórias "
        "ficam pela metade, e que isso também faz parte do caminho."
    ),
}
COSMETICS = tuple(
    replace(
        item,
        rarity=_RARITY_AND_EMOJI[item.name][0],
        emoji=_RARITY_AND_EMOJI[item.name][1],
        description=_APPEARANCE_LORE.get(
            item.name,
            _TITLE_AND_FRAME_LORE.get(
                item.name,
                _COSMETIC_DESCRIPTIONS.get(
                    item.name, _APPROVED_DESCRIPTIONS.get(item.name, item.description)
                ),
            ),
        ),
    )
    for item in COSMETICS
)
RARITY_EMOJI = {"Comum": "⚪️", "Raro": "🔵", "Épico": "🟣", "Lendário": "🟠", "Mítico": "🔴"}

COSMETICS_BY_ID = {item.cosmetic_id: item for item in COSMETICS}
COSMETIC_BY_ACHIEVEMENT = {
    item.achievement_id: item for item in COSMETICS if item.achievement_id is not None
}
# Only three player-facing categories exist (GDD 33.4). ``emblem`` and ``banner``
# survive solely as legacy values in the database and are never listed.
COSMETIC_TYPES = ("appearance", "title", "frame")
COSMETIC_TYPE_LABELS = {
    "appearance": "🧍 Aparência · Visual",
    "title": "🎖️ Título · Identidade",
    "frame": "🖼️ Moldura · Perfil",
}
COSMETIC_TYPE_NOUNS = {
    "appearance": "Aparência",
    "title": "Título",
    "frame": "Moldura",
}
# Molde C1 §9.2: ``✅ Equipar`` é o padrão para equipar cosméticos.
COSMETIC_USE_BUTTONS = {
    "appearance": "✅ Equipar",
    "title": "✅ Equipar",
    "frame": "✅ Equipar",
}
# Player-facing name of the starting appearance (UI 7). It is not a catalog entry:
# it is what the character shows when no Appearance is selected.
DEFAULT_APPEARANCE_NAME = "Viajante de Asterion"


@dataclass(frozen=True, slots=True)
class InitialCosmetic:
    """Aparência e Título iniciais: não são itens do catálogo, valem sem seleção."""

    name: str
    description: str
    rarity: str
    origin: str
    closing: str | None = None


# Textos, Raridade e Origem fechados na especificação consolidada (Parte IV §3.1, §4.1).
INITIAL_APPEARANCE = InitialCosmetic(
    DEFAULT_APPEARANCE_NAME,
    _APPEARANCE_LORE[DEFAULT_APPEARANCE_NAME],
    "Comum",
    "Aparência Inicial",
)
INITIAL_TITLE = InitialCosmetic(
    "Caminhante das Cinzas",
    "O primeiro título de quem atravessou as cinzas e encontrou um caminho onde antes "
    "havia apenas ruínas.",
    "Comum",
    "Prólogo",
)
# Legacy TDO cosmetics converted to their canonical equivalent (GDD 33.4, TDO 17).
LEGACY_COSMETIC_CONVERSIONS = {
    "cosmetic.emblem.tdo.nome_apagado": "cosmetic.title.tdo.nome_apagado",
    "cosmetic.banner.tdo.ocaso": "cosmetic.frame.tdo.ocaso",
}
# Legacy TDO cosmetics with no canonical equivalent: rows are kept, never listed or granted.
RETIRED_LEGACY_COSMETICS = (
    "cosmetic.emblem.tdo.lapide_raspada",
    "cosmetic.emblem.tdo.selo_fraturado",
    "cosmetic.banner.tdo.profundezas_do_ocaso",
    "cosmetic.banner.tdo.ultima_vigilia",
)
