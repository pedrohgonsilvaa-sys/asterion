"""Stable presentation metadata for regional cosmetic collections."""

from dataclasses import dataclass, replace

from asterion.domain.chronicle import CHRONICLE_COSMETICS
from asterion.domain.guild_battle import GUILD_BATTLE_COSMETICS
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
        None,
    ),
    CosmeticDefinition(
        "cosmetic.title.varzeas.guardiao_dos_diques",
        "title",
        "Guardião dos Diques",
        None,
    ),
    CosmeticDefinition(
        "cosmetic.title.varzeas.testemunha_de_hemaris",
        "title",
        "Testemunha de Hemaris",
        None,
    ),
    CosmeticDefinition(
        "cosmetic.title.varzeas.persistente_sem_protocolo",
        "title",
        "Persistente sem Protocolo",
        None,
    ),
    CosmeticDefinition("cosmetic.frame.varzeas.ferruginosa", "frame", "Moldura Ferruginosa", None),
    CosmeticDefinition(
        "cosmetic.frame.varzeas.vidro_escurecido",
        "frame",
        "Moldura de Vidro Escurecido",
        None,
    ),
    CosmeticDefinition(
        "cosmetic.appearance.varzeas.sobrevivente",
        "appearance",
        "Sobrevivente das Várzeas",
        None,
    ),
    CosmeticDefinition(
        "cosmetic.appearance.varzeas.capa_porto_salmoura",
        "appearance",
        "Capa do Porto da Salmoura",
        None,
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
)

# MD Cosméticos (§4–§11) e Fechamento Feitos/Cosméticos (§3, §4, §6): Raridade e emoji de
# cada cosmético do catálogo, por nome. As descrições só existem onde um MD as define.
_RARITY_AND_EMOJI = {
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
    "Capa do Porto da Salmoura": ("Lendário", "⚓"),
    "Testemunha de Rota": ("Raro", "🛤️"),
    "Leitor de Incoerências": ("Épico", "🔍"),
    "Arquivo Duplo": ("Épico", "🗃️"),
    "Última Referência": ("Lendário", "📍"),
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
    "Testemunha da Convergência": ("Raro", "👁️‍🗨️"),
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
    "Chama Perene": ("Lendário", "🕯️‍🔥"),
    "Manto do Patrono": ("Mítico", "👑"),
}
_COSMETIC_DESCRIPTIONS = {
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
    "Capa do Porto da Salmoura": (
        "Uma aparência de capa pesada, de quem conhece os cais e as marés do Porto da Salmoura."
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
    "Capa do Porto da Salmoura": (
        "No Porto da Salmoura, a capa encerada é dada a quem ajuda a puxar um barco da "
        "tempestade. Não se compra nem se pede; só se recebe das mãos de um pescador, sem "
        "cerimônia. Quem a carrega fora do porto leva junto uma dívida antiga de gratidão, "
        "e qualquer cais da costa a reconhece."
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
COSMETICS = tuple(
    replace(
        item,
        rarity=_RARITY_AND_EMOJI[item.name][0],
        emoji=_RARITY_AND_EMOJI[item.name][1],
        description=_APPEARANCE_LORE.get(
            item.name,
            _COSMETIC_DESCRIPTIONS.get(
                item.name, _APPROVED_DESCRIPTIONS.get(item.name, item.description)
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
