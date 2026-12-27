"""Gera o catálogo de telas de cada ato a partir do documento aprovado.

Uso:
    python scripts/build_story_catalog.py

O documento é a fonte; o JSON é derivado e nunca deve ser editado à mão. Para mudar um
texto da história, mude o documento e rode este script de novo.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    1: ROOT / "docs/specs/ASTERION_HISTORIA_ATO_1_TELAS_PROPOSTA_2026-12-24.md",
    2: ROOT / "docs/specs/ASTERION_HISTORIA_ATO_2_TELAS_PROPOSTA_2026-12-25.md",
    3: ROOT / "docs/specs/ASTERION_HISTORIA_ATO_3_TELAS_PROPOSTA_2026-12-25.md",
    4: ROOT / "docs/specs/ASTERION_HISTORIA_ATO_4_TELAS_PROPOSTA_2026-12-26.md",
    5: ROOT / "docs/specs/ASTERION_HISTORIA_ATO_5_TELAS_PROPOSTA_2026-12-26.md",
    6: ROOT / "docs/specs/ASTERION_HISTORIA_ATO_6_TELAS_PROPOSTA_2026-12-26.md",
}
# Os trechos do Diário do Ato 1 estão nos moldes.
DIARY_SOURCE = ROOT / "docs/MOLDES_HISTORIA_6_ATOS.md"
TARGETS = {act: ROOT / f"src/asterion/domain/story_act{act}.json" for act in SOURCES}

HEADING = re.compile(r"^#{2,3} (\d\.\d[A-Z]?) (.+)$", re.M)
TITLE = re.compile(r"^\*\*(\S+) (.+?)\*\*$")
BUTTON = re.compile(r"^\[ (.+?) \]\\?$")
IMAGE = re.compile(r"^Imagem: `([^`]+)`", re.M)
# Títulos em negrito que abrem blocos montados pelo código (valores, itens).
STOP = "🎁 Recompensas:"


def parse_screen(block: str) -> dict | None:
    lines = [line.strip() for line in block.splitlines()]
    start = next((i for i, line in enumerate(lines) if TITLE.match(line)), None)
    if start is None:
        return None
    emoji, title = TITLE.match(lines[start]).groups()
    body, buttons, open_body = [], [], True
    for line in lines[start + 1:]:
        if not line:
            continue
        if match := BUTTON.match(line):
            buttons.append(match.group(1))
        elif line.startswith("#"):
            break
        elif line.startswith("**") and STOP in line:
            open_body = False
        elif not open_body or buttons:
            continue
        elif line.startswith("_") and line.endswith("_"):
            body.append(["narration", line[1:-1]])
        elif line.startswith("— "):
            body.append(["speech", line])
        elif line.startswith("**") and line.endswith("**"):
            body.append(["strong", line[2:-2]])
    image = IMAGE.search(block)
    return {
        "title": f"{emoji} {title}",
        "image": image.group(1) if image else None,
        "body": body,
        "buttons": buttons,
    }


def build(text: str) -> dict[str, dict]:
    matches = list(HEADING.finditer(text))
    screens = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        screen = parse_screen(text[match.end():end])
        # A tela de escolher item (3.7) é montada pelo código, com os itens sorteados.
        if screen is not None:
            screens[match.group(1)] = screen
    return screens


# Momento do Diário -> título do trecho no documento.
DIARY_MOMENTS = {
    1: {
        "1": "#### 1ª missão",
        "1.report": "### Missão 1, com Ansel salvo",
        "2": "#### 2ª missão",
        "2.report": "### Missão 2, com Joel encontrado",
        "3": "#### 3ª missão, com o chefe de pé",
        "3.report": "#### 3ª missão, com o chefe derrotado",
        "done": "#### Ato concluído",
    },
    2: {
        "before": "### Antes da Vigília",
        "waiting": "### Dara espera",
        "1": "### Missão 1",
        "1.report": "### Missão 1, com Orsk encontrado",
        "2": "### Missão 2",
        "2.report": "### Missão 2, com o acampamento encontrado",
        "3": "### Missão 3, com o chefe de pé",
        "3.report": "### Missão 3, com o chefe derrotado",
        "done": "### Ato concluído",
    },
    3: {
        "before": "### Antes do Posto",
        "waiting": "### Nera espera",
        "1": "### Missão 1",
        "1.report": "### Missão 1, com Brisa encontrada",
        "2": "### Missão 2",
        "2.report": "### Missão 2, com a sala encontrada",
        "3": "### Missão 3, com o chefe de pé",
        "3.report": "### Missão 3, com o chefe derrotado",
        "done": "### Ato concluído",
    },
    4: {
        "before": "### Antes do Porto",
        "waiting": "### Sera espera",
        "1": "### Missão 1",
        "1.report": "### Missão 1, com Edda encontrada",
        "2": "### Missão 2",
        "2.report": "### Missão 2, com as fichas encontradas",
        "3": "### Missão 3, com o chefe de pé",
        "3.report": "### Missão 3, com o chefe derrotado",
        "done": "### Ato concluído",
    },
    5: {
        "before": "### Antes do Abrigo",
        "waiting": "### Maro espera",
        "1": "### Missão 1",
        "1.report": "### Missão 1, com o cabo segurado",
        "2": "### Missão 2",
        "2.report": "### Missão 2, com as folhas encontradas",
        "3": "### Missão 3, com o chefe de pé",
        "3.report": "### Missão 3, com o chefe derrotado",
        "done": "### Ato concluído",
    },
    6: {
        "before": "### Antes do Refúgio",
        "waiting": "### Sera espera",
        "1": "### Missão 1",
        "1.report": "### Missão 1, com a porta encontrada",
        "2": "### Missão 2",
        "2.report": "### Missão 2, com o acampamento encontrado",
        "3": "### Missão 3, com o chefe de pé",
        "3.report": "### Missão 3, com o chefe derrotado",
        "3.epilogue": "### Epílogo aberto",
        "done": "### Ato concluído",
        # Capa do Diário para quem viu a última tela.
        "intro_done": "### Abertura do Diário depois do fim",
    },
}


def build_diary(text: str, act: int = 1) -> dict[str, dict]:
    """Cada momento tem ``act`` (narração do ato) e/ou ``mission`` (o que fazer agora)."""
    lines = text.splitlines()
    diary = {}
    for moment, heading in DIARY_MOMENTS[act].items():
        found, slot = {}, "act"
        for line in lines[lines.index(heading) + 1:]:
            if line.startswith("#"):
                break
            if line.startswith("📕"):
                slot = "mission"
            elif line.startswith("_") and line.endswith("_"):
                found[slot] = line[1:-1]
        diary[moment] = found
    if act == 1:  # a abertura do Diário é uma só, a dos moldes
        intro = lines[lines.index("**📖 Diário de Missões**") + 1:]
        diary["intro"] = next(line[1:-1] for line in intro if line.startswith("_"))
    return diary


def build_all(act: int = 1) -> dict:
    text = SOURCES[act].read_text(encoding="utf-8")
    diary = DIARY_SOURCE.read_text(encoding="utf-8") + "\n" + text if act == 1 else text
    return {"screens": build(text), "diary": build_diary(diary, act)}


def main() -> None:
    for act, target in TARGETS.items():
        catalog = build_all(act)
        target.write_text(
            json.dumps(catalog, ensure_ascii=False, indent=1) + "\n",
            encoding="utf-8",
        )
        print(f"{len(catalog['screens'])} telas em {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
