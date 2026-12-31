"""Automatic image catalog built from the local ``assets/`` folder.

Maps screen image keys to ``file:`` refs. A ref may hold a ``*`` wildcard that
selects among the variants (``.v01``, ``.v02`` ...) of one image; the variant is
drawn at random each time the screen is sent (see ``media.resolve_asset_file``).
Keys that have no art here are simply absent, so those screens stay text-only.
"""

from __future__ import annotations

import hashlib
import logging
import re
import unicodedata
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

from asterion.application import road
from asterion.application.knowledge_catalog import CREATURE_PRESENTATION, LOCATION_LABELS
from asterion.bot.creation_ui import Screen
from asterion.bot.media import assets_root
from asterion.domain import side_missions, story
from asterion.domain.creation import CLASSES, GENDERS, RACES
from asterion.domain.encounters import REGIONS as ENCOUNTER_REGIONS
from asterion.domain.encounters import of_region as encounters_of
from asterion.domain.expedition_catalog import EXPEDITION_ROUTE_CATALOG
from asterion.domain.road import CREATURE_CATALOG
from asterion.domain.story_lair import (
    ARCONTE_LAIR_ID,
    BERCO_LAIR_ID,
    CAMARA_LAIR_ID,
    COLOSSO_LAIR_ID,
    MATRIZ_LAIR_ID,
    REGENCIA_LAIR_ID,
)
from asterion.domain.veu_bestiary import VEU_CREATURES
from asterion.domain.visuals import VISUALS, visual_art_key

# Creation step -> file stem in assets/creation.
_CREATION = {
    "intro": "tela_inicio_asterion",
    "name": "cc.nome",
    "gender": "cc.genero",
    "race": "cc.raca",
    "class": "cc.classe",
    "confirm": "cc.confirmacao",
}

# Brazier id prefix -> folder in assets/bonfire.
_BONFIRE_REGION = {
    "tdo.brazier.": "terras do ocaso",
    "varzeas.brazier.": "varzeas carmesins",
    "nareth.brazier.": "planicies de nareth",
    "bonfire.altos.": "altos cinereos",
    "bonfire.confins.": "confins do veu",
    "vde.brazier.": "vales dos enforcados",
}

# Brazier ids whose art file does not carry the same name as the id suffix.
_BONFIRE_FILE = {
    "tdo.brazier.refugio_do_ocaso": "braseiro_refugio",
    "vde.brazier.garganta_dos_lacos": "braseiro_lacos",
    "vde.brazier.mata_suspensa": "braseiro_copas_suspensas",
    "vde.brazier.vigilia_do_vale": "braseiro_vigilia",
}

# Prologue state -> (dedicated file stem in assets/maps/terras do ocaso, fallback image key).
# A dedicated ``prologo_*`` file wins; otherwise the closest canonical art already shipped is used,
# so no Prologue screen is ever rendered without a picture.
_PROLOGUE_ART = {
    "rastros": ("prologo_rastros", "p1"),
    "destrocos": ("prologo_destrocos", "local:Estrada das Cinzas"),
    "queimada": ("prologo_queimada", "local:Estrada das Cinzas"),
    "silencio": ("prologo_silencio", "local:Estrada das Cinzas"),
    "pedras": ("prologo_pedras", "local:Estrada das Cinzas"),
    "vitoria": ("prologo_vitoria", "local:Estrada das Cinzas"),
    "derrota": ("prologo_derrota", "tdo.brazier.estrada"),
    "refugio": ("prologo_refugio", "local:Refúgio do Ocaso"),
}

# Screens that show the first permanent Brazier keep their historical key.
_ALIASES = {"brazier_estrada": "tdo.brazier.estrada"}

# Main-menu button art in assets/menu: image key of the screen it opens -> file stem.
_MENU_ART = {
    # Um mural por Região (R1..R6), com o NPC que entrega os contratos.
    **{
        f"menu.contratos.R{number}": f"menu_contratos_{slug}"
        for number, slug in enumerate(
            ("ocaso", "vales", "nareth", "varzeas", "altos", "confins"), start=1
        )
    },
    "menu.oficios": "menu_oficios",
    "menu.aventura": "menu_aventura",
    "menu.batalha_guildas": "menu_batalha_guildas",
    "menu.juramento": "menu_juramento",
    "menu.grupo": "menu_grupo",
    "menu.pvp": "menu_pvp",
    "menu.cronica": "menu_cronica",
    "menu.armazem": "menu_armazem",
    "menu.eventos_mundiais": "menu_eventos_mundiais",
    "menu.eventos": "menu_eventos",
    "menu.masmorras": "menu_masmorras",
    "menu.despertar": "menu_despertar_dos_flagelos",
    "menu.ruptura": "menu_ruptura_do_veu",
    "menu.calendario": "menu_calendario",
    "menu.forja": "menu_forja",
    "menu.patrono": "menu_patrono",
    "menu.salao_vigilia": "menu_salao_vigilia",
    "menu.classificacao": "menu_classificacao",
    "menu.classificacao_vigilia": "menu_classificacao_vigilia",
    "menu.arena_vigilia": "menu_arena_vigilia",
    "menu.dadiva": "menu_dadiva",
    "menu.chamado": "menu_chamado",
    "menu.codigos": "menu_codigos",
    "menu.comunidade": "menu_comunidade",
    "menu.social": "menu_social",
    "menu.mercado": "menu_mercado",
    "menu.loja_pessoal": "menu_loja_pessoal",
    "menu.guilda": "menu_guilda",
    "menu.configuracoes": "menu_configuracoes",
    "menu.codice": "menu_codice",
    "menu.beneficios": "menu_beneficios",
    "menu.codice.bestiario": "menu_codice_bestiario",
    "menu.codice.mundo": "menu_codice_mundo",
    "menu.codice.locais": "menu_codice_locais",
    "menu.codice.povos": "menu_codice_povos",
    "menu.codice.figuras": "menu_codice_figuras",
    "menu.codice.historia": "menu_codice_historia",
    "menu.codice.misterios": "menu_codice_misterios",
    "menu.codice.cronicas": "menu_codice_cronicas",
}


# Location (road constants) -> (folder in assets/maps, file stem).
_MAP_LOCATIONS = {
    road.ROAD: ("terras do ocaso", "estrada"),
    road.REFUGE: ("terras do ocaso", "refugio"),
    road.CHARNECA: ("terras do ocaso", "charneca"),
    road.BOSQUE: ("terras do ocaso", "bosque"),
    road.RUINS: ("terras do ocaso", "ruinas"),
    "Câmara do Poente": ("terras do ocaso", "camara_poente"),
    road.VDE_GARGANTA: ("vales dos enforcados", "garganta"),
    road.VDE_VIGILIA: ("vales dos enforcados", "vigilia"),
    road.VDE_MATA: ("vales dos enforcados", "mata"),
    road.VDE_BAIXIOS: ("vales dos enforcados", "baixios"),
    road.VDE_CLAUSTRO: ("vales dos enforcados", "claustro"),
    road.VDE_BERCO: ("vales dos enforcados", "berco"),
    road.NARETH_CAMPINAS: ("planicies de nareth", "campinas"),
    road.NARETH_POSTO: ("planicies de nareth", "posto"),
    road.NARETH_CANAIS: ("planicies de nareth", "canais"),
    road.NARETH_CAMPOS: ("planicies de nareth", "campos"),
    road.NARETH_OBSERVATORIO: ("planicies de nareth", "observatorio_eixo"),
    road.NARETH_CAMARA: ("planicies de nareth", "camara_arconte"),
    road.VARZEAS_DIQUES: ("varzeas carmesins", "diques"),
    road.VARZEAS_PORTO: ("varzeas carmesins", "porto"),
    road.VARZEAS_BREJOS: ("varzeas carmesins", "brejos"),
    road.VARZEAS_HORTOS: ("varzeas carmesins", "hortos"),
    road.VARZEAS_GALERIAS: ("varzeas carmesins", "galerias_transferencia"),
    road.VARZEAS_CAMARA: ("varzeas carmesins", "camara_matriz"),
    road.ALTOS_ESCARPA: ("altos cinereos", "escarpa"),
    road.ALTOS_ABRIGO: ("altos cinereos", "abrigo"),
    road.ALTOS_PONTES: ("altos cinereos", "pontes"),
    road.ALTOS_PEDREIRAS: ("altos cinereos", "pedreiras"),
    road.ALTOS_BASTILHA: ("altos cinereos", "bastilha"),
    road.ALTOS_CORACAO: ("altos cinereos", "coracao_colosso"),
    road.CONFINS_MARCHA: ("confins do veu", "marcha"),
    road.CONFINS_ULTIMO_REFUGIO: ("confins do veu", "ultimo_refugio"),
    road.CONFINS_ESTRADAS_AUSENTES: ("confins do veu", "estradas"),
    road.CONFINS_FRATURAS_LIMIAR: ("confins do veu", "fraturas"),
    road.CONFINS_NO_CENTRAL: ("confins do veu", "no_central"),
    road.CONFINS_CAMARA_REGENCIA: ("confins do veu", "camara_regencia"),
}

# Screens of one quest share its art: "s2" also serves "s2_detail", "p1_completed"...
_QUEST_SUFFIXES = ("", "_detail", "_giver", "_objective", "_completed", "_recovery")
_QUEST_FILE = re.compile(r"^([ps]\d+)_.+\.v\d\d\.(?:png|jpe?g)$", re.IGNORECASE)
_IMAGE_EXTENSIONS = ("jpg", "jpeg", "png")

logger = logging.getLogger(__name__)

# Race -> file prefix in assets/characters.
_RACE_CODE = {
    "remanescente": "rem",
    "velado": "vel",
    "cinereo": "cin",
    "hemario": "hem",
    "alvorano": "alv",
}

_MONSTER_FOLDERS = (
    "terras do ocaso",
    "vales dos enforcados",
    "planicies de nareth",
    "varzeas carmesins",
    "altos cinereos",
    "confins do veu",
)
_MONSTER_REGION_FOLDER = {
    "tdo": "terras do ocaso",
    "vde": "vales dos enforcados",
    "nareth": "planicies de nareth",
    "varzeas": "varzeas carmesins",
    "altos": "altos cinereos",
    "confins_do_veu": "confins do veu",
}
_CREATURES_BY_ID = {creature.creature_id: creature for creature in CREATURE_CATALOG}

# Location ids that do not use the same short stem as their monster artwork.
_HABITAT_FILE_STEMS = {
    "tdo.location.bosque_calcinado": "bosque",
    "tdo.location.camara_do_poente": "camara_poente",
    "tdo.location.charneca_da_fuligem": "charneca",
    "tdo.location.cripta_do_ocaso": "cripta",
    "tdo.location.estrada_das_cinzas": "estrada",
    "tdo.location.galerias_do_vigia": "galerias_vigia",
    "tdo.location.ruinas_do_vigia": "ruinas",
    "vde.location.baixios_enredados": "baixios",
    "vde.location.fosso_das_raizes": "fosso",
    "vde.location.garganta_dos_lacos": "garganta",
    "vde.location.mata_suspensa": "mata",
    "vde.location.santuario_do_no_antigo": "santuario",
    "nareth.location.camara_do_arconte": "camara_arconte",
    "nareth.location.campinas_do_meridiano": "campinas",
    "nareth.location.campos_invertidos": "campos",
    "nareth.location.canais_secos": "canais",
    "nareth.location.galerias_do_meridiano": "galerias_meridiano",
    "nareth.location.observatorio_afundado": "observatorio_afundado",
    "nareth.location.observatorio_do_eixo": "observatorio_eixo",
    "varzeas.location.brejos_do_pulso": "brejos",
    "varzeas.location.diques_rubros": "diques",
    "varzeas.location.galerias_transferencia": "galerias_transferencia",
    "varzeas.location.hortos_hemaris": "hortos",
    "location.altos.bastilha_carga": "bastilha",
    "location.altos.escarpa_cinza": "escarpa",
    "location.altos.pedreiras_suspensas": "pedreiras",
    "location.altos.pontes_fuligem": "pontes",
    "location.confins.estradas_ausentes": "estradas",
    "location.confins.fraturas_limiar": "fraturas",
    "location.confins.marcha_nebulosa": "marcha",
    "location.confins.no_central": "no_central",
}
_VARIANT_FILE_STEMS = {
    "furious": "furioso",
    "furioso": "furioso",
    "resistant": "resistente",
    "resistente": "resistente",
    "agile": "agil",
    "agil": "agil",
    "hemorrhagic": "hemorragico",
    "hemorragico": "hemorragico",
    "venomous": "venenoso",
    "venenoso": "venenoso",
}

# The asset names follow the phase evidence used by these two bosses, whose
# phase II and III form names are not in alphabetical order.
_BOSS_TRANSFORMATION_PHASE_FORMS = {
    "arconte_invertido": ("corrigir_o_que_permanece", "a_medida_impossivel"),
    "matriz_rubra": ("persistencia", "emergencia"),
}

# Region key of the region map screens -> (folder, stem) in assets/maps.
_MAP_REGIONS = {
    "tdo": ("terras do ocaso", "terras_do_ocaso"),
    "vde": ("vales dos enforcados", "vales_dos_enforcados"),
    "nareth": ("planicies de nareth", "planicies_de_nareth"),
    "varzeas": ("varzeas carmesins", "varzeas_carmesins"),
    "altos": ("altos cinereos", "altos_cinereos"),
    "confins": ("confins do veu", "confins_do_veu"),
}

# Dungeon family id -> (folder, stem) in assets/maps.
_DUNGEONS = {
    "dungeon.tdo.cripta_ocaso": ("terras do ocaso", "cripta"),
    "dungeon.tdo.galerias_vigia": ("terras do ocaso", "galerias_vigia"),
    "dungeon.vde.fosso_raizes": ("vales dos enforcados", "fosso"),
    "dungeon.vde.santuario_no_antigo": ("vales dos enforcados", "santuario"),
    "dungeon.nareth.galerias_meridiano": ("planicies de nareth", "galerias_meridiano"),
    "dungeon.nareth.observatorio_afundado": ("planicies de nareth", "observatorio_afundado"),
    "dungeon.varzeas.enfermaria_afundada": ("varzeas carmesins", "enfermaria"),
    "dungeon.varzeas.cisterna_transferencia": ("varzeas carmesins", "cisterna"),
    "dungeon.altos.pedreira_contrapeso": ("altos cinereos", "pedreira_contrapeso"),
    "dungeon.altos.bastilha_profunda": ("altos cinereos", "bastilha_profunda"),
    "dungeon.confins.arquivo_retorno": ("confins do veu", "arquivo"),
    "dungeon.confins.camara_contradicoes": ("confins do veu", "contradicoes"),
}


def _slug(name: str) -> str:
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return "_".join(plain.lower().split())


def npc_key(name: str) -> str:
    return f"npc.{_slug(name)}"


# Pasta das artes de cada ato da história (em ``assets/missions`` e ``assets/maps``).
_STORY_FOLDERS = {1: "terras do ocaso", 2: "vales dos enforcados", 3: "planicies de nareth",
                  4: "varzeas carmesins", 5: "altos cinereos",
                  6: "confins do veu"}
# (ato, tela) -> (arte definitiva, o que usar enquanto ela não existe). O arquivo definitivo,
# posto em ``assets/missions/<pasta>`` ou ``assets/npcs/<pasta>``, entra sozinho.
_PLACA = "placa_antiga.v01.jpg"
_RAIZ = "a2_a_raiz_dos_nomes.v01.jpg"
_NOMES = "s12_os_nomes_presos_a_madeira.v04.jpg"
_DARA = "npc:dara venn"
_NERA = "npc:nera voss"
_POCOS = ("a3_tres_pocos.v01.jpg", "s15_sob_o_mesmo_ceu.v01.jpg")
_BRISA = ("retrato_brisa_kol.v01.jpg", "p17_medir_o_que_permanece.v01.jpg")
_MORN = "npc:sera morn"
_CASA_EDDA = ("a4_a_casa_de_edda.v01.jpg", "p20_o_pulso_sob_a_lama.v04.jpg")
_NOITE = ("a4_a_noite.v01.jpg", "s22_protocolos_sem_paciente.v01.jpg")
_EDDA = ("retrato_edda_roan.v01.jpg", "s23_fluxo_de_emergencia.v02.jpg")
_TESSA_ALTOS = ("retrato_tessa_marn.v01.jpg", "p29_antes_da_convergencia.v04.jpg")
_PRECIPICIO = ("a5_ansel_no_precipicio.v01.jpg", "p30_o_colosso_cinereo.v01.jpg")
_SERA_NOL = "npc:sera nol"
_A6_PORTA = ("a6_a_porta_sem_casa.v01.jpg", "s32_a_casa_que_nao_chegou.v01.jpg")
_A6_MESA = ("a6_a_mesa_para_tres.v01.jpg", "s32_a_casa_que_nao_chegou.v04.jpg")
_A6_NO = "p34_a_ancora_central.v04.jpg"  # provisória dos retratos de quem chega ao Nó
_STORY_NEW_ART: dict[tuple[int, str], tuple[str, str]] = {
    (1, "3.4"): (_PLACA, "p6_o_vigia_partido.v02.jpg"),
    (2, "0.1"): ("retrato_ansel_tarn.v01.jpg", "vigilia.v01.jpg"),
    **{(2, s): (_RAIZ, _NOMES) for s in ("2.2", "2.2A", "2.2B", "2.2C")},
    (2, "3.4"): (_PLACA, "p12_a_matriarca_das_raizes.v02.jpg"),
    **{(2, s): ("retrato_tessa_marn.v01.jpg", _DARA) for s in ("1.1C", "1.1D", "1.1E")},
    (2, "3.5D"): ("retrato_tessa_marn.v01.jpg", _NOMES),
    **{
        (2, s): ("retrato_ruta.v01.jpg", "s8_o_peso_da_passagem.v02.jpg")
        for s in ("1.3", "1.3D")
    },
    **{
        (2, s): ("retrato_orsk_dhal.v01.jpg", "s8_o_peso_da_passagem.v04.jpg")
        for s in ("1.4", "1.4A", "1.4B", "1.4C", "1.4D", "1.4E")
    },
    (2, "item"): ("a2_os_tres_volumes.v01.jpg", _DARA),
    (3, "0.1"): ("retrato_ansel_tarn.v01.jpg", "posto.v01.jpg"),
    **{(3, s): ("retrato_tessa_marn.v01.jpg", _NERA) for s in ("1.1A", "1.1B", "1.1C")},
    **{(3, s): ("retrato_tessa_marn.v01.jpg", _NERA) for s in ("1.5C", "1.5D")},
    **{(3, s): _POCOS for s in ("1.3", "1.3A", "1.3B", "1.3C")},
    **{(3, s): _BRISA for s in ("1.4A", "1.4B", "1.4E", "2.2E", "3.1B")},
    (3, "1.4C"): ("talen_orm.jpg", "npc:talen orm"),
    (3, "3.4"): (_PLACA, "p18_o_arconte_invertido.v04.jpg"),
    (3, "item"): ("a3_os_tres_volumes.v01.jpg", _NERA),
    (4, "0.1"): ("retrato_ansel_tarn.v01.jpg", "porto.v01.jpg"),
    **{(4, s): _CASA_EDDA for s in ("1.3", "1.3A", "1.3B", "1.3C", "1.3D", "1.3E")},
    **{
        (4, s): _EDDA
        for s in ("2.4", "2.4A", "2.4B", "2.4C", "2.4D", "2.4E", "2.4F")
    },
    (4, "3.4"): (_PLACA, "p24_a_matriz_rubra.v04.jpg"),
    **{(4, s): _NOITE for s in ("3.0A", "3.0B", "3.0C", "3.0E")},
    (4, "item"): ("a4_os_tres_volumes.v01.jpg", _MORN),
    (5, "0.1"): ("retrato_ansel_tarn.v01.jpg", "abrigo.v01.jpg"),
    **{(5, s): (_PLACA, "p30_o_colosso_cinereo.v04.jpg") for s in ("3.4", "3.4B")},
    **{(5, s): _TESSA_ALTOS for s in ("3.0A", "3.0B", "3.0C", "3.0D")},
    **{(5, f"3.5{s}"): _PRECIPICIO for s in ("", *"ABCDEFGHIJ")},
    (5, "item"): ("a5_os_tres_volumes.v01.jpg", "npc:maro keln"),
    (6, "0.1"): ("sera_nol.jpg", _SERA_NOL),
    **{(6, s): ("retrato_tessa_marn.v01.jpg", _SERA_NOL) for s in ("0.1B", "0.1C")},
    **{
        (6, s): ("retrato_mirela_tav.v01.jpg", "s31_duas_vezes_a_mesma_estrada.v01.jpg")
        for s in ("1.3", "1.3A", "1.3B", "1.3C")
    },
    **{(6, s): _A6_PORTA for s in ("1.4", "1.4A", "1.4B", "1.4C")},
    (6, "2.2C"): ("retrato_tessa_marn.v01.jpg", _A6_NO),
    **{(6, s): ("retrato_orsk_dhal.v01.jpg", _A6_NO) for s in ("2.2D", "2.2E")},
    **{(6, s): ("retrato_brisa_kol.v01.jpg", _A6_NO) for s in ("2.2F", "2.2G")},
    **{(6, s): ("retrato_edda_roan.v01.jpg", _A6_NO) for s in ("2.2H", "2.2I")},
    (6, "2.2L"): ("retrato_hald_brun.v01.jpg", _A6_NO),
    **{(6, f"2.4{s}"): _A6_MESA for s in ("", *"ABCDEFG")},
    **{(6, s): (_PLACA, "p36_o_regente_fraturado.v02.jpg") for s in ("3.4", "3.4B")},
    (6, "4.8"): ("a6_o_diario.v01.jpg", "s31_duas_vezes_a_mesma_estrada.v01.jpg"),
    (6, "item"): ("a6_os_tres_volumes.v01.jpg", _SERA_NOL),
}


# Tela com arte própria ainda sem arquivo: usa a imagem que a tela já usava.
PREVIOUS_IMAGE_KEY = {
    "menu.oficios": "menu.loja_pessoal",
    "menu.aventura": "adventure",
    "menu.batalha_guildas": "links",
    "menu.juramento": "links",
    "menu.grupo": "links",
    "menu.pvp": "pvp",
    "menu.cronica": "menu",
    "menu.armazem": "warehouse",
    "menu.eventos_mundiais": "world_events",
}


def story_screen_file(act: int, screen: str) -> str:
    """Nome (sem versão) da arte opcional de uma tela da História: ``a1_t2_3a``."""
    return f"a{act}_t{screen.lower().replace('.', '_')}"


def _own_story_art(base: Path, act: int, screen: str) -> str | None:
    """Arte própria da tela: na pasta do ato ou, no epílogo, na de outra Região."""
    stem = story_screen_file(act, screen)
    for folder in (_STORY_FOLDERS.get(act), *_STORY_FOLDERS.values()):
        if folder and (ref := _pattern(base, f"missions/{folder}", stem)):
            return ref
    return None


def story_art_key(act: int, screen: str) -> str | None:
    """Chave da imagem de uma tela que ainda pode ganhar arte própria."""
    if (act, screen) in _STORY_NEW_ART:
        return f"story:{act}:{screen}"
    return f"story:{act}:{screen}" if _own_story_art(assets_root(), act, screen) else None


def _story_art(base: Path, images: dict[str, str], act: int, name: str, fallback: str):
    stem = name.rsplit(".", 1)[0]
    if stem.endswith(".v01"):
        # Arte compartilhada: sorteia entre as versões (.v01, .v02...).
        for folder in (*(f"missions/{f}" for f in _STORY_FOLDERS.values()),
                       *sorted(f"npcs/{d.name}" for d in (base / "npcs").glob("*"))):
            one = stem.removesuffix(".v01")
            if ref := _pattern(base, folder, one):
                many = len(list((base / folder).glob(f"{one}.v[0-9][0-9].*"))) > 1
                if many:
                    return ref
    for extension in _IMAGE_EXTENSIONS:
        for kind in ("missions", "npcs"):
            found = sorted((base / kind).glob(f"*/{stem}.{extension}"))
            if found:
                return f"file:{found[0].relative_to(base).as_posix()}"
    if fallback.startswith("npc:"):
        return images.get(npc_key(fallback.removeprefix("npc:")))
    for kind in ("missions", "maps"):
        if (base / kind / _STORY_FOLDERS[act] / fallback).is_file():
            return f"file:{kind}/{_STORY_FOLDERS[act]}/{fallback}"
    return None


# First name shown in presentations -> file name (without extension) in assets/npcs.
_NPC_FILE_BY_FIRST_NAME = {
    "Alda": "alda veyr",
    "Corvin": "corvin brumn",
    "Darian": "darian veyr",
    "Doren": "doren vask",
    "Hesa": "hesa tor",
    "Oren": "oren cal",
    "Sila": "sila renn",
    "Thorin": "torren vhal",
    "Vael": "vael orin",
}
_NPC_PRESENTATION_MARKS = ("✒", "🪖", "⚒")


def npc_key_from_text(text: str) -> str | None:
    """Key of the NPC speaking on a screen whose first line starts with a presentation mark.

    Presentations show "Nome, a Alcunha" (no surname), so the first name picks the file.
    """
    first = text.splitlines()[0].strip() if text else ""
    if not first.startswith(_NPC_PRESENTATION_MARKS):
        return None
    body = re.sub(r"^[^\w]+", "", first)
    head = re.split(r",| · ", body, maxsplit=1)[0].strip()
    if head in _NPC_FILE_BY_FIRST_NAME:
        return npc_key(_NPC_FILE_BY_FIRST_NAME[head])
    name = body.split(" · ")[0].strip()
    return npc_key(name) if name else None


def character_key(race: str, gender: str, character_class: str | None = None) -> str:
    key = f"char.{race}.{gender}"
    return f"{key}.{character_class}" if character_class else key


def character_image_key(race: str, gender: str | None, character_class: str) -> str:
    """Image key for an established character, with a fallback for older records."""
    if gender not in GENDERS:
        return "character"
    return character_key(race, gender, character_class)


def _location_art_stem(location: str) -> str:
    if location in _MAP_LOCATIONS:
        return _MAP_LOCATIONS[location][1]
    if location in _HABITAT_FILE_STEMS:
        return _HABITAT_FILE_STEMS[location]
    label = LOCATION_LABELS.get(location, location)
    for map_label, (_folder, stem) in _MAP_LOCATIONS.items():
        if map_label.casefold() == label.casefold():
            return stem
    return _slug(label)


def _variant_art_stem(variant: str | None) -> str | None:
    if not variant:
        return None
    return _VARIANT_FILE_STEMS.get(_slug(variant))


def creature_image_key(
    creature_id: str,
    location: str | None = None,
    variant: str | None = None,
) -> str:
    key = f"creature:{creature_id}"
    if location is None:
        return key
    key += f":map:{_location_art_stem(location)}"
    state = _variant_art_stem(variant)
    return f"{key}:state:{state}" if state else key


def _creature_id_for_fighter(fighter, key: str) -> str | None:
    known_ids = set(_CREATURES_BY_ID) | set(CREATURE_PRESENTATION)
    # "dungeon:<criatura>:<n>": vários inimigos, com nomes numerados.
    fighter_id = str(getattr(fighter, "id", ""))
    if fighter_id.startswith("dungeon:"):
        fighter_id = fighter_id.split(":")[1]
    for candidate in (fighter_id, getattr(fighter, "name", ""), key):
        if candidate in known_ids:
            return candidate
        slug = _slug(candidate) if candidate else ""
        if slug in known_ids:
            return slug
        for creature_id, creature in _CREATURES_BY_ID.items():
            if slug and _slug(creature.name) == slug:
                return creature_id
        for creature_id in CREATURE_PRESENTATION:
            if slug and _slug(creature_id.rsplit(".", 1)[-1]) == slug:
                return creature_id
    return None


def creature_result_image_key(
    name: str | None, location: str | None, variant: str | None = None
) -> str | None:
    """Arte da criatura (mapa + estado) para as telas de resultado; ``None`` sem criatura."""
    if not name:
        return None
    creature_id = next(
        (cid for cid, creature in _CREATURES_BY_ID.items() if creature.name == name), None
    )
    if creature_id is None:
        return None
    return creature_image_key(creature_id, location, variant)


def _enemy_for_turn(combat, candidates: list):
    """v1.23: a arte fica travada; só gira entre os oponentes vivos (um por turno).

    Com um único oponente vivo a imagem nunca muda. Com vários, o turno 1 mostra o
    primeiro, o turno 2 o segundo, e assim por diante (volta ao início no fim da lista).
    """
    if not candidates:
        return []
    turn = max(1, int(getattr(combat, "round", 1) or 1))
    shift = (turn - 1) % len(candidates)
    return candidates[shift:] + candidates[:shift]


def _combat_media_seed(screen: Screen, combat) -> str | None:
    """Mesma variante de imagem em todas as telas do mesmo combate."""
    if screen.media_seed:
        return screen.media_seed
    combat_id = getattr(combat, "id", None)
    return f"combat:{combat_id}" if combat_id else None


def with_creature_art(
    screen: Screen,
    combat,
    location: str,
    variant: str | None = None,
) -> Screen:
    """Use the enemy's map and state art on an overland encounter screen."""
    fighters = getattr(combat, "fighters", {})
    living = [
        (fighter, key)
        for key, fighter in fighters.items()
        if (getattr(fighter, "side", "") or ("player" if key == "player" else "enemy")) == "enemy"
        and getattr(fighter, "hp", 0) > 0
    ]
    for fighter, key in _enemy_for_turn(combat, living):
        creature_id = _creature_id_for_fighter(fighter, key)
        if creature_id:
            return replace(
                screen,
                media_seed=_combat_media_seed(screen, combat),
                # Bando da Caçada em Grupo: a arte troca de variante a cada turno.
                media_variant=(
                    int(getattr(combat, "round", 1) or 1)
                    if any(name.startswith("pack_") for name in fighters)
                    else screen.media_variant
                ),
                image_key=creature_image_key(
                    creature_id,
                    location,
                    variant or getattr(combat, "variant", None),
                ),
            )
    return screen


def dungeon_art_stem(family_id: str) -> str | None:
    """File stem used by creature art inside a Masmorra (``cripta``, ``galerias_vigia``...)."""
    if family_id == CAMARA_LAIR_ID:
        return "camara_poente"
    entry = _DUNGEONS.get(family_id)
    return entry[1] if entry else None


def with_dungeon_creature_art(screen: Screen, combat, family_id: str) -> Screen:
    """Top art of a Masmorra combat: the first living enemy at this Masmorra.

    Falls back to the Masmorra's own art (``fallback_image_key``) when the creature has
    no picture there.
    """
    stem = dungeon_art_stem(family_id)
    if stem is None:
        return screen
    fighters = getattr(combat, "fighters", {})
    living = sorted(
        (
            (fighter, key)
            for key, fighter in fighters.items()
            if (getattr(fighter, "side", "") or ("player" if key == "player" else "enemy"))
            == "enemy"
            and getattr(fighter, "hp", 0) > 0
            and not getattr(fighter, "encounter_hidden", False)
        ),
        key=lambda pair: (getattr(pair[0], "id", ""), pair[1]),
    )
    # A arte gira só entre os oponentes que têm imagem; lacaios sem arte (Lápides,
    # Condutores, Marcos...) nunca derrubam a tela para a imagem da masmorra.
    with_art = _creature_ids_with_art(str(assets_root()))
    drawable = [pair for pair in living if _creature_id_for_fighter(pair[0], pair[1]) in with_art]
    for fighter, key in _enemy_for_turn(combat, drawable or living):
        creature_id = _creature_id_for_fighter(fighter, key)
        if creature_id:
            return replace(
                screen,
                media_seed=_combat_media_seed(screen, combat),
                image_key=creature_image_key(creature_id, stem),
                fallback_image_key=family_id,
            )
    return replace(screen, media_seed=_combat_media_seed(screen, combat), image_key=family_id)


@lru_cache(maxsize=4)
def _creature_ids_with_art(root: str) -> frozenset[str]:
    """Criaturas que têm imagem própria (lápides, condutores etc. não têm)."""
    prefix = creature_image_key("")
    images = build_asset_images((), Path(root))
    ids = (key[len(prefix) :] for key in images if key.startswith(prefix))
    return frozenset(creature for creature in ids if ":" not in creature)


def _boss_identity(value: str) -> str:
    stop_words = {"a", "as", "o", "os", "da", "das", "de", "do", "dos", "e"}
    return "".join(word for word in _slug(value).split("_") if word not in stop_words)


def _combat_phase(value: str | None, combat=None) -> str | None:
    phase = _slug(value or "")
    if phase in {"ii", "phase_ii", "2", "phase_2"}:
        return "II"
    if phase in {"iii", "phase_iii", "3", "phase_3"}:
        return "III"
    triggers = tuple(getattr(combat, "phase_triggers", ()))
    triggered_ids = set(getattr(combat, "phase_triggered_ids", ()))
    active = [
        (index, trigger)
        for index, trigger in enumerate(triggers)
        if trigger.trigger_id in triggered_ids
    ]
    if active:
        index, trigger = active[-1]
        trigger_phase = _slug(getattr(trigger, "phase_id", None) or "")
        if trigger_phase in {"ii", "phase_ii", "2", "phase_2"}:
            return "II"
        if trigger_phase in {"iii", "phase_iii", "3", "phase_3"}:
            return "III"
        return "II" if index == 0 else "III"
    return None


@lru_cache(maxsize=4)
def _transformation_groups(root: str) -> dict[str, tuple[str, tuple[str, ...]]]:
    base = Path(root)
    groups: dict[str, tuple[str, set[str]]] = {}
    pattern = re.compile(r"^([^.]+)\.([^.]+)\.v[0-9]{2}\.(?:png|jpe?g)$", re.IGNORECASE)
    for folder in _MONSTER_FOLDERS:
        directory = base / "monsters" / folder / "transformations"
        if not directory.is_dir():
            continue
        for file in directory.iterdir():
            if file.suffix.lower().removeprefix(".") not in _IMAGE_EXTENSIONS:
                continue
            match = pattern.match(file.name)
            if not match:
                continue
            boss, form = match.groups()
            if boss not in groups:
                groups[boss] = (folder, set())
            groups[boss][1].add(form)
    return {boss: (folder, tuple(sorted(forms))) for boss, (folder, forms) in groups.items()}


def _boss_phase_forms(boss: str, forms: tuple[str, ...]) -> tuple[str, str] | None:
    if not forms:
        return None
    explicit = _BOSS_TRANSFORMATION_PHASE_FORMS.get(boss)
    if explicit and all(form in forms for form in explicit):
        return explicit
    if len(forms) == 1:
        return forms[0], forms[0]
    return forms[0], forms[1]


def with_boss_transformation_art(
    screen: Screen,
    combat,
    phase_id: str | None = None,
) -> Screen:
    """Show the active boss form during phases II and III, when art exists."""
    phase = _combat_phase(phase_id or getattr(combat, "phase_id", None), combat)
    if phase is None:
        return screen
    groups = _transformation_groups(str(assets_root()))
    fighters = getattr(combat, "fighters", {})
    for key, fighter in fighters.items():
        side = getattr(fighter, "side", "") or ("player" if key == "player" else "enemy")
        if side != "enemy" or getattr(fighter, "hp", 0) <= 0:
            continue
        identities = {
            _boss_identity(str(value))
            for value in (getattr(fighter, "id", ""), getattr(fighter, "name", ""), key)
            if value
        }
        for boss, (_folder, forms) in groups.items():
            if _boss_identity(boss) not in identities:
                continue
            phase_forms = _boss_phase_forms(boss, forms)
            if phase_forms is None:
                continue
            return replace(
                screen,
                image_key=f"boss-transform:{boss}:phase:{phase}",
            )
    return screen


def with_dungeon_art(screen: Screen, family_id: str) -> Screen:
    if screen.image_key not in {"dungeon", "dungeon_crypt", "dungeon_lobby"}:
        return screen
    return replace(screen, image_key=family_id)


def location_key(location: str) -> str:
    """Image key of a Local screen."""
    return f"local:{location}"


def encounter_key(encounter_id: str) -> str:
    """Arte própria de um Encontro; sem arquivo, a tela usa a do Local."""
    return f"encounter:{encounter_id}"


def with_mission_art(screen: Screen, quest_id: str, combat=None) -> Screen:
    """Swap the generic "missions" key for the quest's own art key."""
    if combat is not None:
        screen = with_boss_transformation_art(screen, combat)
    if screen.image_key != "missions":
        return screen
    return replace(screen, image_key=quest_id.lower())


def _pattern(root: Path, folder: str, stem: str) -> str | None:
    """``file:`` ref for every variant of ``stem``, or None when there is none."""
    base = root / folder
    for extension in _IMAGE_EXTENSIONS:
        if any(base.glob(f"{stem}.v[0-9][0-9].{extension}")):
            return f"file:{folder}/{stem}.v*.{extension}".replace("\\", "/")
    return None


def _numbered_image_stems(folder: Path) -> set[str]:
    return {
        file.name.rsplit(".v", 1)[0]
        for extension in _IMAGE_EXTENSIONS
        for file in folder.glob(f"*.v[0-9][0-9].{extension}")
    }


def _preferred_file(folder: Path, stem: str) -> Path | None:
    for extension in _IMAGE_EXTENSIONS:
        candidate = folder / f"{stem}.{extension}"
        if candidate.is_file():
            return candidate
    return None


def _location_region_folder(location_id: str) -> str | None:
    parts = location_id.split(".")
    region_id = parts[1] if parts and parts[0] == "location" else parts[0]
    if region_id == "confins":
        region_id = "confins_do_veu"
    return _MONSTER_REGION_FOLDER.get(region_id)


def _monster_location_stems() -> dict[str, tuple[str, ...]]:
    stems: dict[str, set[str]] = {folder: set() for folder in _MONSTER_FOLDERS}
    for folder, stem in _MAP_LOCATIONS.values():
        stems[folder].add(stem)
    for location_id in LOCATION_LABELS:
        folder = _location_region_folder(location_id)
        if folder:
            stems[folder].add(_location_art_stem(location_id))
    # Arte da criatura dentro de cada Masmorra: ``criatura.<stem da Masmorra>.vNN``.
    for folder, stem in _DUNGEONS.values():
        stems[folder].add(stem)
    return {folder: tuple(sorted(folder_stems)) for folder, folder_stems in stems.items()}


def _creature_candidates(creature_id: str) -> tuple[str, ...]:
    candidates = [creature_id, creature_id.rsplit(".", 1)[-1]]
    creature = _CREATURES_BY_ID.get(creature_id)
    if creature is not None:
        candidates.append(_slug(creature.name))
    return tuple(dict.fromkeys(candidates))


def _creature_region_folders(creature_id: str) -> tuple[str, ...]:
    presentation = CREATURE_PRESENTATION.get(creature_id)
    if presentation is not None:
        region = _MONSTER_REGION_FOLDER.get(presentation.region_id)
        if region:
            return (region,)
    parts = creature_id.split(".")
    region_ids = [part for part in parts if part in _MONSTER_REGION_FOLDER]
    if "confins" in parts:
        region_ids.append("confins_do_veu")
    if region_ids:
        return (_MONSTER_REGION_FOLDER[region_ids[0]],)
    return _MONSTER_FOLDERS


# Pasta de arte de cada aparência (relativa a ``assets/``). Cada arquivo tem o nome
# ``<prefixo>-<raça>-<g>-<classe>`` ou ``<nome>_<raça>_<g>_<classe>``: o final diz o personagem.
_PASSE = "characters/passe da cronica/cronica 1"
_VISUAL_FOLDERS = {
    "visual.altos.sobrevivente_dos_altos": "characters/regional skins/altos cinereos",
    "visual.confins.viajante_veu": "characters/regional skins/confins do veu",
    "visual.nareth.sobrevivente_de_nareth": "characters/regional skins/planicies de nareth",
    "visual.tdo.errante_das_cinzas": "characters/regional skins/terras do ocaso",
    "visual.vde.sobrevivente_dos_vales": "characters/regional skins/vales dos enforcados",
    "visual.varzeas.sobrevivente": "characters/regional skins/varzeas carmesins",
    "visual.chamado.arauto_de_asterion": "characters/special skins/arauto de asterion",
    "visual.patrono.manto_do_patrono": "characters/special skins/manto do patrono",
    "visual.honra.traje_da_bandeira": "characters/special skins/traje da bandeira",
    "visual.cronica.itinerante_ecos": f"{_PASSE}/itinerante dos ecos",
    "visual.cronica.quem_respondeu": f"{_PASSE}/manto de quem respondeu",
    "visual.cronica.registrador_campo": f"{_PASSE}/registrador de campo",
    "visual.cronica.ultima_leitura": f"{_PASSE}/manto da ultima leitura",
}
# Aparências cuja arte o autor ainda vai gerar: sem o arquivo, sai o retrato normal.
PENDING_VISUALS = frozenset({"visual.honra.traje_da_bandeira"})
_GENDER_BY_LETTER = {gender[0]: gender for gender in GENDERS}
_RACE_BY_CODE = {code: race for race, code in _RACE_CODE.items()}


def _visual_images(base: Path) -> dict[str, str]:
    """Imagens de aparência por personagem: ``visual.x:char.raça.gênero.classe``."""
    found: dict[str, str] = {}
    for visual in VISUALS:
        folder_rel = _VISUAL_FOLDERS.get(visual.visual_id)
        folder = base / folder_rel if folder_rel else None
        if folder is None or not folder.is_dir():
            continue
        for file in sorted(folder.iterdir()):
            if not file.is_file() or file.suffix.lower().removeprefix(".") not in _IMAGE_EXTENSIONS:
                continue
            parts = re.split(r"[-_]", file.stem)
            if len(parts) < 3:
                continue
            race_code, gender_letter, klass = parts[-3], parts[-2], parts[-1]
            race = _RACE_BY_CODE.get(race_code)
            gender = _GENDER_BY_LETTER.get(gender_letter)
            if race is None or gender is None or klass not in CLASSES:
                continue
            key = visual_art_key(visual.visual_id, race, gender, klass)
            # Mesmo personagem em dois formatos: vale o primeiro da ordem de extensões.
            if key not in found:
                found[key] = f"file:{folder_rel}/{file.name}"
    return found


def build_asset_images(brazier_ids: tuple[str, ...], root: Path | None = None) -> dict[str, str]:
    base = (root or assets_root()).resolve()
    images: dict[str, str] = {}
    for key, stem in _CREATION.items():
        ref = _pattern(base, "creation", stem)
        if ref:
            images[key] = ref
    for brazier_id in brazier_ids:
        prefix = next((p for p in _BONFIRE_REGION if brazier_id.startswith(p)), None)
        if prefix is None:
            continue
        stem = _BONFIRE_FILE.get(brazier_id, f"braseiro_{brazier_id.removeprefix(prefix)}")
        ref = _pattern(base, f"bonfire/{_BONFIRE_REGION[prefix]}", stem)
        if ref:
            images[brazier_id] = ref
    for label, (folder, stem) in _MAP_LOCATIONS.items():
        ref = _pattern(base, f"maps/{folder}", stem)
        if ref:
            images[location_key(label)] = ref
    for region_key, (folder, stem) in _MAP_REGIONS.items():
        ref = _pattern(base, f"maps/{folder}", stem)
        if ref:
            images[f"region.{region_key}"] = ref
    for family_id, (folder, stem) in _DUNGEONS.items():
        ref = _pattern(base, f"maps/{folder}", stem)
        if ref:
            images[family_id] = ref
    for extension in _IMAGE_EXTENSIONS:
        for file in sorted((base / "npcs").glob(f"*/*.{extension}")):
            key = npc_key(file.stem.replace("_", " "))
            if key not in images:
                images[key] = f"file:npcs/{file.parent.name}/{file.name}"
    chars = base / "characters"
    for race in RACES:
        for gender in GENDERS:
            prefix = f"{_RACE_CODE[race]}-{gender[0]}"
            default_race = _preferred_file(chars / "default races", prefix)
            if default_race is not None:
                images[character_key(race, gender)] = (
                    f"file:characters/default races/{default_race.name}"
                )
            seen_class_art: dict[str, str] = {}
            for klass in CLASSES:
                default_class = _preferred_file(chars / "default classes", f"{prefix}-{klass}")
                if default_class is None:
                    continue
                # Two classes of one race+gender must never share the same picture:
                # a byte-identical copy means one file holds another class's art, and
                # showing it would present the wrong class. Skip the later copy.
                digest = hashlib.md5(default_class.read_bytes()).hexdigest()
                if digest in seen_class_art:
                    logger.warning(
                        "class art %s duplicates %s; not served for class %s",
                        default_class.name,
                        seen_class_art[digest],
                        klass,
                    )
                    continue
                seen_class_art[digest] = default_class.name
                key = character_key(race, gender, klass)
                images[key] = f"file:characters/default classes/{default_class.name}"
    images.update(_visual_images(base))
    # Provações de Classe: o Eco de cada Classe e etapa; a variante é sorteada por combate.
    for klass in ("sentinela", "errante", "vigia", "tecelao", "oraculo", "luminar"):
        for stage in (1, 2, 3):
            ref = _pattern(base, "events/provacao de classe", f"eco_{klass}_{stage}")
            if ref:
                images[f"class_trial_echo.{klass}.{stage}"] = ref
    # Evento A Ruptura do Véu: criaturas VEU-01..18 (pasta própria, não é região).
    for veu in VEU_CREATURES:
        ref = _pattern(base, "monsters/ruptura do veu", veu.creature_id)
        if ref:
            images[f"creature:{veu.creature_id}"] = ref
    monsters = base / "monsters"
    if monsters.is_dir():
        creature_ids = set(_CREATURES_BY_ID) | set(CREATURE_PRESENTATION)
        location_stems = _monster_location_stems()
        state_stems = tuple(dict.fromkeys(_VARIANT_FILE_STEMS.values()))
        base_art_stems = {
            folder: _numbered_image_stems(monsters / folder) for folder in _MONSTER_FOLDERS
        }
        state_art_stems = {
            folder: _numbered_image_stems(monsters / folder / "variants")
            for folder in _MONSTER_FOLDERS
        }
        for creature_id in sorted(creature_ids):
            candidates = _creature_candidates(creature_id)
            for folder in _creature_region_folders(creature_id):
                available = base_art_stems[folder]
                stem = next(
                    (
                        candidate
                        for candidate in candidates
                        if any(name.startswith(f"{candidate}.") for name in available)
                    ),
                    None,
                )
                if stem is None:
                    continue
                generic_ref = _pattern(base, f"monsters/{folder}", f"{stem}.*")
                if generic_ref is None:
                    continue
                images[creature_image_key(creature_id)] = generic_ref
                for location_stem in location_stems.get(folder, ()):
                    image_stem = f"{stem}.{location_stem}"
                    base_ref = _pattern(base, f"monsters/{folder}", image_stem) or generic_ref
                    location = creature_image_key(creature_id, location_stem)
                    images[location] = base_ref
                    for state in state_stems:
                        state_image_stem = f"{image_stem}.{state}"
                        state_ref = (
                            _pattern(base, f"monsters/{folder}/variants", state_image_stem)
                            if state_image_stem in state_art_stems[folder]
                            else None
                        )
                        images[creature_image_key(creature_id, location_stem, state)] = (
                            state_ref or base_ref
                        )
                break
        for boss, (folder, forms) in _transformation_groups(str(base)).items():
            form_refs = {
                form: _pattern(
                    base,
                    f"monsters/{folder}/transformations",
                    f"{boss}.{form}",
                )
                for form in forms
            }
            for form, ref in form_refs.items():
                if ref:
                    images[f"boss-transform:{boss}:form:{form}"] = ref
            phase_forms = _boss_phase_forms(boss, forms)
            if phase_forms:
                for phase, form in zip(("II", "III"), phase_forms, strict=True):
                    ref = form_refs.get(form)
                    if ref:
                        images[f"boss-transform:{boss}:phase:{phase}"] = ref
    missions = base / "missions"
    if missions.is_dir():
        for region in sorted(p for p in missions.iterdir() if p.is_dir()):
            seen: set[str] = set()
            for file in sorted(region.iterdir()):
                if file.suffix.lower().removeprefix(".") not in _IMAGE_EXTENSIONS:
                    continue
                match = _QUEST_FILE.match(file.name)
                if not match or match.group(1) in seen:
                    continue
                quest = match.group(1)
                seen.add(quest)
                stem = file.name.split(".v")[0]
                ref = _pattern(base, f"missions/{region.name}", stem)
                if ref is None:
                    continue
                for suffix in _QUEST_SUFFIXES:
                    images[quest + suffix] = ref
    lair_art = "missions/terras do ocaso/p6_o_vigia_partido.v02.jpg"
    if (base / lair_art).is_file():
        images[CAMARA_LAIR_ID] = f"file:{lair_art}"
    berco_art = "missions/vales dos enforcados/p12_a_matriarca_das_raizes.v02.jpg"
    if (base / berco_art).is_file():
        images[BERCO_LAIR_ID] = f"file:{berco_art}"
    arconte_art = "missions/planicies de nareth/p18_o_arconte_invertido.v04.jpg"
    if (base / arconte_art).is_file():
        images[ARCONTE_LAIR_ID] = f"file:{arconte_art}"
    matriz_art = "missions/varzeas carmesins/p24_a_matriz_rubra.v04.jpg"
    if (base / matriz_art).is_file():
        images[MATRIZ_LAIR_ID] = f"file:{matriz_art}"
    colosso_art = "missions/altos cinereos/p30_o_colosso_cinereo.v04.jpg"
    if (base / colosso_art).is_file():
        images[COLOSSO_LAIR_ID] = f"file:{colosso_art}"
    regencia_art = "missions/confins do veu/p36_o_regente_fraturado.v02.jpg"
    if (base / regencia_art).is_file():
        images[REGENCIA_LAIR_ID] = f"file:{regencia_art}"
    for act, folder in _STORY_FOLDERS.items():
        # História em 6 atos: cada cena usa um arquivo exato, o que o roteiro escolheu.
        for screen in story.screens(act).values():
            if not (name := screen["image"]):
                continue
            # A pasta do próprio ato primeiro; o epílogo usa artes das outras Regiões.
            for found in (folder, *_STORY_FOLDERS.values()):
                if (base / "missions" / found / name).is_file():
                    images[f"story:{name}"] = f"file:missions/{found}/{name}"
                    break
    for mission in side_missions.catalog().values():
        # Secundárias: artes das antigas missões, na pasta da Região delas.
        for screen in mission["screens"].values():
            name = screen["image"]
            for found in _STORY_FOLDERS.values():
                if (base / "missions" / found / name).is_file():
                    images[f"story:{name}"] = f"file:missions/{found}/{name}"
                    break
    for act in _STORY_FOLDERS:
        # Arte opcional de qualquer tela (ex.: o resultado de cada escolha).
        for screen_id in story.screens(act):
            if ref := _own_story_art(base, act, screen_id):
                images[f"story:{act}:{screen_id}"] = ref
    for (act, screen_id), (name, fallback) in _STORY_NEW_ART.items():
        # Arte própria da tela (a5_t3_5a) vale mais que a arte compartilhada pelo grupo.
        own = _own_story_art(base, act, screen_id)
        if ref := own or _story_art(base, images, act, name, fallback):
            images[story_art_key(act, screen_id)] = ref
    for region in ENCOUNTER_REGIONS:
        # assets/encontros/<regiao>_<tipo>_<numero>.v01.jpg
        for row in encounters_of(region):
            if ref := _pattern(base, "encontros", row["id"].replace(".", "_")):
                images[encounter_key(row["id"])] = ref
    for key, stem in _MENU_ART.items():
        ref = _pattern(base, "menu", stem)
        if ref:
            images[key] = ref
    for flagelo_id in ("varkhenn", "nharvek", "azharel", "hemrath", "korvann", "vaelith"):
        ref = _pattern(base, "flagelos", flagelo_id)
        if ref:
            images[f"flagelo.{flagelo_id}"] = ref
    for route in EXPEDITION_ROUTE_CATALOG:
        # assets/expedicao/rota_<nome> e chefe_<nome>: sem o arquivo, a tela usa a arte reserva.
        slug = route.route_id.removeprefix("expedition.")
        for kind in ("rota", "chefe"):
            ref = _pattern(base, "expedicao", f"{kind}_{slug}")
            if ref:
                images[f"expedition.{kind}.{slug}"] = ref
    for alias, target in _ALIASES.items():
        if target in images:
            images[alias] = images[target]
    for node, (stem, fallback) in _PROLOGUE_ART.items():
        ref = _pattern(base, "maps/terras do ocaso", stem) or images.get(fallback)
        if ref:
            images[f"prologue.{node}"] = ref
    if location_key(road.ROAD) in images:
        # Generic Prologue key (combat/consumable screens before the creature art applies).
        images.setdefault("prologue", images[location_key(road.ROAD)])
    return images
