
from asterion.application.cosmetic_catalog import COSMETIC_BY_ACHIEVEMENT


def test_vales_cosmetic_catalog_has_all_eight_regional_entitlements():
    expected = {
        "feat.vde.andarilho_dos_vales": (
            "cosmetic.title.vde.andarilho_dos_vales",
            "title",
            "Andarilho dos Vales",
        ),
        "feat.vde.o_berco_silencia": (
            "cosmetic.title.vde.sobrevivente_do_berco",
            "title",
            "Sobrevivente do Berço",
        ),
        "feat.vde.cacador_dos_vales": (
            "cosmetic.title.vde.cacador_dos_vales",
            "title",
            "Caçador dos Vales",
        ),
        "feat.vde.nomes_presos_madeira": (
            "cosmetic.title.vde.nome_entalhado",
            "title",
            "Nome Entalhado",
        ),
        "feat.vde.raizes_fraturadas": (
            "cosmetic.frame.vde.raiz_fraturada",
            "frame",
            "Raiz Fraturada",
        ),
        "feat.vde.a_rede_nao_dorme": (
            "cosmetic.frame.vde.pedra_enlacada",
            "frame",
            "Pedra Enlaçada",
        ),
        "feat.vde.vales_dos_enforcados": (
            "cosmetic.frame.vde.vales_dos_enforcados",
            "frame",
            "Vales dos Enforcados",
        ),
        "feat.vde.entre_galhos_e_presas": (
            "cosmetic.appearance.vde.sobrevivente_dos_vales",
            "appearance",
            "Sobrevivente dos Vales",
        ),
    }

    actual = {
        achievement_id: (
            definition.cosmetic_id,
            definition.cosmetic_type,
            definition.name,
        )
        for achievement_id, definition in COSMETIC_BY_ACHIEVEMENT.items()
        if achievement_id.startswith("feat.vde.")
    }
    assert actual == expected
