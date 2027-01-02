"""Gera ``domain/chronicle_scenes.json`` a partir dos textos aprovados da Crônica I.

Uso: ``python scripts/build_chronicle_scenes.py``
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPECS = ROOT / "docs" / "specs"
OUTPUT = ROOT / "src" / "asterion" / "domain" / "chronicle_scenes.json"
FILES = ("CAP1", "CAP2-4", "CAP5-8")

TITLE = re.compile(r"^(\S+) \*\*(.+?)\*\*$")
BUTTONS = re.compile(r"^Bot(?:ão|ões)[^:]*: (.+)$")
NAVIGATION = ("↩️", "🏠")


def chapters() -> dict[int, list[str]]:
    found: dict[int, list[str]] = {}
    for tag in FILES:
        path = SPECS / f"ASTERION_CRONICA_I_{tag}_TEXTOS_2027-01-02.md"
        number = 1 if tag == "CAP1" else None
        for line in path.read_text(encoding="utf-8").splitlines():
            head = re.match(r"^# Capítulo (\d) · ", line)
            if head:
                number = int(head[1])
            if number is not None:
                found.setdefault(number, []).append(line.rstrip())
    return found


def sections(lines: list[str]) -> dict[str, list[str]]:
    keys = (
        ("Aviso na comunidade", "notice"),
        ("Aviso de votação", "vote"),
        ("Chamado", "call"),
        ("Pop-up", "accepted"),
        ("Descoberta", "discovery"),
        ("Resultado", "results"),
        ("Examinar", "readings"),
        ("Luta", "fight"),
        ("Entrega", "delivery"),
        ("Extra", "extra"),
    )
    found: dict[str, list[str]] = {}
    current = None
    for line in lines:
        if line.startswith("## "):
            current = next((key for word, key in keys if word in line), None)
            continue
        if line.startswith("# "):
            current = None
            continue
        if current and line and line != "---":
            found.setdefault(current, []).append(line)
    return found


def variants(lines: list[str]) -> dict[str, list[str]]:
    """Divide em ``base`` (vale para as duas), ``region`` e ``mirror``."""
    found: dict[str, list[str]] = {"base": [], "region": [], "mirror": []}
    current = "base"
    for line in lines:
        if line.startswith("### "):
            current = {"Na Região": "region", "Região": "region", "Espelho": "mirror"}.get(
                line[4:].strip(), "base"
            )
            continue
        found[current].append(line)
    return found


def prose(line: str) -> list[str] | None:
    if line.startswith("— "):
        return ["speech", line]
    if line.startswith("*") and line.endswith("*") and not line.startswith("**"):
        return ["narration", line.strip("*")]
    return None


def body(lines: list[str]) -> list[list[str]]:
    return [item for item in map(prose, lines) if item]


def title(lines: list[str]) -> tuple[str, str]:
    for line in lines:
        match = TITLE.match(line)
        if match:
            return match[1], match[2]
    raise ValueError(f"tela sem título: {lines[:3]}")


def choices(lines: list[str]) -> list[str]:
    for line in lines:
        match = BUTTONS.match(line)
        if match:
            return [
                item for item in match[1].split(" · ") if not item.startswith(NAVIGATION)
            ]
    raise ValueError(f"tela sem botões: {lines[:3]}")


def screen(lines: list[str]) -> dict:
    """Uma tela com título e texto nas versões Região e Espelho."""
    parts = variants(lines)
    emoji, name = title(lines)
    base = body(parts["base"])
    return {
        "emoji": emoji,
        "title": name,
        "region": base + body(parts["region"]),
        "mirror": base + body(parts["mirror"] or parts["region"]),
    }


def notice(lines: list[str]) -> list[str]:
    quoted = [line.lstrip("> ") for line in lines if line.startswith(">")]
    return [line.strip("*") for line in quoted if line.startswith("*") and "**" not in line]


def results(lines: list[str]) -> list[dict]:
    blocks: list[list[str]] = []
    for line in lines:
        if line.startswith("**") and line.endswith("**"):
            blocks.append([])
        elif blocks:
            blocks[-1].append(line)
    return [
        {"emoji": title(block)[0], "title": title(block)[1], "body": body(block)}
        for block in blocks
    ]


def simple_points(lines: list[str]) -> list[dict]:
    found = []
    for index, line in enumerate(lines[:-1]):
        match = TITLE.match(line)
        text = prose(lines[index + 1])
        if match and text:
            found.append({"emoji": match[1], "label": match[2], "text": [text[1]]})
    return found


def witness_points(lines: list[str]) -> list[dict]:
    """Capítulo 7: quatro leituras, cada uma com duas testemunhas."""
    found: list[dict] = []
    target: list[str] = []
    for line in lines:
        head = re.match(r"^### (\S+) (Leitura [A-D])$", line)
        if head:
            found.append({"emoji": head[1], "label": head[2], "region": [], "mirror": [], "second": []})  # noqa: E501
        elif found and line.endswith(":") and not line.startswith("*"):
            point = found[-1]
            if line.startswith("2ª"):
                target = [point["second"]]
            elif line.startswith("Região e Espelho"):
                target = [point["region"], point["mirror"]]
            else:
                target = [point["region" if line.startswith("Região") else "mirror"]]
        elif found and prose(line):
            for bucket in target:
                bucket.append(prose(line)[1])
    return found


def readings(lines: list[str]) -> dict:
    parts = variants(lines)
    intro_end = next(i for i, line in enumerate(lines) if BUTTONS.match(line))
    intro = lines[:intro_end]
    emoji, name = title(intro)
    found = {"emoji": emoji, "title": name, "body": body(intro)}
    if any(line.startswith("### ") and "Leitura" in line for line in lines):
        found["points"] = witness_points(lines)
        return found
    if parts["region"]:
        region, mirror = simple_points(parts["region"]), simple_points(parts["mirror"])
    else:
        region = simple_points(lines[intro_end:])
        mirror = region
    found["points"] = [
        {
            "emoji": here["emoji"],
            "label": here["label"],
            "region": here["text"],
            "mirror_emoji": there["emoji"],
            "mirror_label": there["label"],
            "mirror": there["text"],
        }
        for here, there in zip(region, mirror, strict=True)
    ]
    return found


def fight(lines: list[str]) -> dict:
    defeat = lines.index("Derrota:")
    victory = lines.index("Vitória:")
    emoji, name = title(lines)
    return {
        "emoji": emoji,
        "title": name,
        "body": body(lines[:defeat]),
        "defeat": body(lines[defeat:victory]),
        "victory": body(lines[victory:]),
    }


def delivery(lines: list[str]) -> dict:
    emoji, name = title(lines)
    marks = [i for i, line in enumerate(lines) if line.startswith("- ")]
    replies = [re.sub(r"^- [^:]+: ", "", lines[i]) for i in marks]
    start = next(i for i, line in enumerate(lines) if line.startswith("Conforme a escolha"))
    return {
        "emoji": emoji,
        "title": name,
        "before": body(lines[:start]),
        "replies": replies,
        "after": body(lines[marks[-1] + 1 :]),
    }


def chapter(lines: list[str]) -> dict:
    part = sections(lines)
    accepted = next(line for line in part["accepted"] if line.startswith(">"))
    found = {
        "notice": notice(part["notice"]),
        "call": screen(part["call"]),
        "accepted": accepted.lstrip("> "),
        "discovery": {**screen(part["discovery"]), "choices": choices(part["discovery"])},
        "results": results(part["results"]),
        "fight": fight(part["fight"]),
        "delivery": delivery(part["delivery"]),
    }
    if "readings" in part:
        found["readings"] = readings(part["readings"])
    if "extra" in part:
        found["extra"] = {
            "emoji": title(part["extra"])[0],
            "title": title(part["extra"])[1],
            "body": body(part["extra"]),
        }
    if "vote" in part:
        found["vote"] = {
            "emoji": title(part["vote"])[0],
            "title": title(part["vote"])[1],
            "body": [line for line in part["vote"][1:]],
        }
    return found


def eco() -> dict:
    """Eco do Dia: uma criatura por Região (na ordem do jogo) e as variações do aviso."""
    text = (SPECS / "ASTERION_CRONICA_I_ECO_E_PREMIUM_2027-01-02.md").read_text("utf-8")
    first, rest = text.split("## Aviso diário", 1)
    creatures = []
    for block in re.split(r"(?m)^## ", first)[1:]:
        lines = [line.rstrip() for line in block.splitlines() if line.strip()]
        defeat, victory = lines.index("**Derrota**"), lines.index("**Vitória**")
        emoji, name = title(lines)
        creatures.append(
            {
                "emoji": emoji,
                "title": name,
                "body": body(lines[:victory]),
                "victory": body(lines[victory:defeat]),
                "defeat": body(lines[defeat:]),
            }
        )
    notices = [
        line.lstrip("> ").strip("*")
        for line in rest.split("# Parte 2")[0].splitlines()
        if line.startswith("> *")
    ]
    return {"creatures": creatures, "notices": notices}


def main() -> None:
    catalog = {str(number): chapter(lines) for number, lines in sorted(chapters().items())}
    daily = eco()
    print("eco", len(daily["creatures"]), len(daily["notices"]))
    OUTPUT.write_text(
        json.dumps({"0": daily, **catalog}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"  # noqa: E501
    )
    for number, item in catalog.items():
        print(
            number,
            f"aviso={len(item['notice'])}",
            f"chamado={len(item['call']['region'])}/{len(item['call']['mirror'])}",
            f"desc={len(item['discovery']['region'])}/{len(item['discovery']['mirror'])}",
            f"escolhas={len(item['discovery']['choices'])}/{len(item['results'])}",
            f"res={[len(r['body']) for r in item['results']]}",
            f"pontos={[(len(p.get('region', [])), len(p.get('mirror', [])), len(p.get('second', []))) for p in item.get('readings', {}).get('points', [])]}",  # noqa: E501
            f"luta={len(item['fight']['body'])},{len(item['fight']['defeat'])},{len(item['fight']['victory'])}",  # noqa: E501
            f"entrega={len(item['delivery']['before'])},{len(item['delivery']['replies'])},{len(item['delivery']['after'])}",  # noqa: E501
            f"extra={'extra' in item}",
        )


if __name__ == "__main__":
    main()
