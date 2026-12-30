"""Molduras (v1.72): a arte da moldura é desenhada por cima da imagem do personagem.

A moldura é só apresentação: não mexe em regra de jogo. O resultado vai para uma pasta
de cache fora de ``assets/``, porque em produção ``assets/`` é montada somente leitura.
A pasta vem de ``ASTERION_FRAMED_DIR`` ou, por padrão, da pasta temporária do sistema.
Se a pasta não puder ser escrita, a imagem sai sem moldura, sem derrubar a tela.
"""

from __future__ import annotations

import hashlib
import logging
import os
import tempfile
from pathlib import Path

from PIL import Image

logger = logging.getLogger(__name__)

# Caminho (relativo a ``assets/``) da moldura de cada cosmético de moldura.
# (cosmético, pasta dentro de ``assets/overlays``, nome do arquivo sem ``moldura_`` e ``.png``).
FRAME_FILES: tuple[tuple[str, str, str], ...] = (
    ("cosmetic.frame.altos.altos_cinereos", "molduras regionais/altos cinereos", "altos_cinereos"),
    (
        "cosmetic.frame.altos.contrapeso_partido",
        "molduras regionais/altos cinereos",
        "contrapeso_partido",
    ),
    (
        "cosmetic.frame.altos.ponte_de_fuligem",
        "molduras regionais/altos cinereos",
        "ponte_de_fuligem",
    ),
    ("cosmetic.frame.confins.arquivo_duplo", "molduras regionais/confins do veu", "arquivo_duplo"),
    (
        "cosmetic.frame.confins.marcos_do_veu",
        "molduras regionais/confins do veu",
        "marcos_do_veu",
    ),
    (
        "cosmetic.frame.confins.ultima_referencia",
        "molduras regionais/confins do veu",
        "ultima_referencia",
    ),
    (
        "cosmetic.frame.nareth.eixo_fraturado",
        "molduras regionais/planicies de nareth",
        "eixo_fraturado",
    ),
    (
        "cosmetic.frame.nareth.meridiano_antigo",
        "molduras regionais/planicies de nareth",
        "meridiano_antigo",
    ),
    (
        "cosmetic.frame.nareth.planicies_de_nareth",
        "molduras regionais/planicies de nareth",
        "planicies_de_nareth",
    ),
    ("cosmetic.frame.tdo.ocaso", "molduras regionais/terras do ocaso", "ocaso"),
    ("cosmetic.frame.tdo.pedra_fraturada", "molduras regionais/terras do ocaso", "pedra_fraturada"),
    ("cosmetic.frame.tdo.vigilia_antiga", "molduras regionais/terras do ocaso", "vigilia_antiga"),
    (
        "cosmetic.frame.vde.pedra_enlacada",
        "molduras regionais/vale dos enforcados",
        "pedra_enlacada",
    ),
    (
        "cosmetic.frame.vde.raiz_fraturada",
        "molduras regionais/vale dos enforcados",
        "raiz_fraturada",
    ),
    (
        "cosmetic.frame.vde.vales_dos_enforcados",
        "molduras regionais/vale dos enforcados",
        "vales_dos_enforcados",
    ),
    ("cosmetic.frame.varzeas.ferruginosa", "molduras regionais/varzea carmesins", "ferruginosa"),
    (
        "cosmetic.frame.varzeas.vidro_escurecido",
        "molduras regionais/varzea carmesins",
        "vidro_escurecido",
    ),
    ("cos_cr01_moldura_do_pulso", "cronicas/cronica 1", "do_pulso"),
    ("cos_cr01_moldura_leituras_cruzadas", "cronicas/cronica 1", "das_leituras_cruzadas"),
    ("cos_cr01_moldura_marco_gasto", "cronicas/cronica 1", "do_marco_gasto"),
    ("cos_cr01_moldura_seis_estradas", "cronicas/cronica 1", "das_seis_estradas"),
    ("cos_cr01_moldura_sequencia_interrompida", "cronicas/cronica 1", "da_sequencia_interrompida"),
    ("cosmetic.frame.patrono.chama_perene", "patrono", "chama_perene"),
    ("cosmetic.frame.patrono.luz_do_refugio", "patrono", "luz_do_refugio"),
    ("cosmetic.frame.patrono.vigilia_do_patrono", "patrono", "vigilia_do_patrono"),
    ("cosmetic.frame.chamado.circulo_dos_caminhantes", "recrutamento", "circulo_dos_caminhantes"),
    ("cosmetic.frame.chamado.laco_das_cinzas", "recrutamento", "laco_das_cinzas"),
    ("cosmetic.frame.gvg.estandarte_invicto", "guilda", "estandarte_invicto"),
    ("cosmetic.frame.gvg.frente_firme", "guilda", "frente_firme"),
    # Honra da Guilda: artes a caminho; sem o arquivo, o retrato sai sem moldura.
    ("cosmetic.frame.honra.juramento_de_ferro", "guilda", "juramento_de_ferro"),
    ("cosmetic.frame.honra.coroa_das_cinzas", "guilda", "coroa_das_cinzas"),
)

# Caminho (relativo a ``assets/``) da moldura de cada cosmético de moldura.
FRAME_ART: dict[str, str] = {
    cosmetic_id: f"overlays/{folder}/moldura_{stem}.png"
    for cosmetic_id, folder, stem in FRAME_FILES
}


# Molduras já cadastradas cujo arquivo o autor ainda vai gerar.
PENDING_ART = frozenset(
    {"cosmetic.frame.honra.juramento_de_ferro", "cosmetic.frame.honra.coroa_das_cinzas"}
)


def framed_cache_dir() -> Path:
    """Pasta gravável onde ficam as imagens já com moldura."""
    configured = os.environ.get("ASTERION_FRAMED_DIR")
    if configured:
        return Path(configured).resolve()
    return Path(tempfile.gettempdir()) / "asterion-framed"


def framed_portrait(
    base: Path, frame_id: str, root: Path, cache_dir: Path | None = None
) -> Path | None:
    """Return ``base`` with the frame ``frame_id`` drawn over it (cached), or None."""
    frame_rel = FRAME_ART.get(frame_id)
    if frame_rel is None:
        return None
    frame = (root / frame_rel).resolve()
    try:
        frame.relative_to(root)
    except ValueError:
        return None
    if not frame.is_file() or not base.is_file():
        return None
    folder = (cache_dir or framed_cache_dir()) / frame_id.replace(".", "_")
    # O hash do caminho evita que duas artes com o mesmo nome de arquivo se misturem.
    origin = hashlib.sha1(str(base).encode("utf-8")).hexdigest()[:12]
    out = folder / f"{base.stem}_{origin}.jpg"
    try:
        newest_input = max(base.stat().st_mtime, frame.stat().st_mtime)
        if out.is_file() and out.stat().st_mtime >= newest_input:
            return out
        folder.mkdir(parents=True, exist_ok=True)
        with Image.open(base) as portrait, Image.open(frame) as overlay:
            canvas = portrait.convert("RGBA")
            layer = overlay.convert("RGBA")
            if layer.size != canvas.size:
                layer = layer.resize(canvas.size, Image.Resampling.LANCZOS)
            canvas.alpha_composite(layer)
            tmp = out.with_suffix(".tmp")
            canvas.convert("RGB").save(tmp, "JPEG", quality=90, optimize=True)
            os.replace(tmp, out)
        return out
    except OSError as error:
        logger.warning("frame %s not drawn over %s: %s", frame_id, base.name, error)
        return None
