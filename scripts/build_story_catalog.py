"""Gera o catálogo de telas do Ato 1 a partir do documento aprovado.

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
SOURCE = ROOT / "docs/specs/ASTERION_HISTORIA_ATO_1_TELAS_PROPOSTA_2026-12-24.md"
TARGET = ROOT / "src/asterion/domain/story_act1.json"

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


def main() -> None:
    screens = build(SOURCE.read_text(encoding="utf-8"))
    TARGET.write_text(
        json.dumps(screens, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    print(f"{len(screens)} telas em {TARGET.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
