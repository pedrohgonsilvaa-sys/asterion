"""Confere os Encontros do Desbravar contra o formato de ``BRIEFING_AUTORES.md``.

Uso: python scripts/check_encounters.py [regiao ...]
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGIONS = ("tdo", "vde", "nareth", "varzeas", "altos", "confins")
PLAN = {"viajante": 6, "tesouro": 4, "perigo": 3, "memoria": 3, "mercador": 2, "raro": 2}
TYPES = {
    "calm", "small", "medium", "great", "fight", "toll", "hurt",
    "codex", "buy_potion", "buy_materials", "buy_mystery",
}  # fmt: skip
MYSTERY = {"small", "medium", "great", "hurt", "calm"}


CLUE = "{pista}"
LOSS = {"hurt": "{hp} de HP", "toll": "{coroas} Coroas"}


def length(body) -> int:
    return sum(len(text) for _, text in body)


def body_errors(body, low: int, high: int) -> list[str]:
    """Tamanho, marcas e ritmo: narração abre e fecha, e fala nunca vem colada em fala."""
    errors = []
    tags = [tag for tag, _ in body]
    if not low <= length(body) <= high:
        errors.append(f"tem {length(body)} letras ({low} a {high})")
    if set(tags) - {"narration", "speech"}:
        errors.append("marca de texto desconhecida")
    if tags[0] != "narration" or tags[-1] != "narration":
        errors.append("precisa abrir e fechar com narração")
    if any(pair == ("speech", "speech") for pair in zip(tags, tags[1:], strict=False)):
        errors.append("fala seguida de fala")
    if len(body) < 2:
        errors.append("precisa de 2 parágrafos ou mais")
    for tag, text in body:
        if (tag == "speech") != text.startswith("— "):
            errors.append("fala começa com travessão; narração, não")
        if "🔎" in text or len(text) > 420:
            errors.append("parágrafo com lupa ou com mais de 420 letras")
    return errors


def check(region: str) -> list[str]:
    path = ROOT / f"src/asterion/domain/encounters/{region}.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    codex = json.loads(
        (ROOT / f"docs/specs/encontros/codex_{region}.json").read_text(encoding="utf-8")
    )
    errors: list[str] = []
    expected = [f"{region}.{kind}.{n}" for kind, total in PLAN.items() for n in range(1, total + 1)]
    if [row["id"] for row in rows] != expected:
        errors.append("ids fora da ordem ou faltando")
    for field in ("emoji", "name"):
        repeated = [k for k, n in Counter(row[field] for row in rows).items() if n > 1]
        if repeated:
            errors.append(f"{field} repetido: {repeated}")
    marks, fragments, totals = set(), [], Counter()
    for row in rows:
        key, kind = row["id"], row["kind"]
        number = int(key.rsplit(".", 1)[1])

        def bad(message, key=key):
            errors.append(f"{key}: {message}")

        single = kind in {"memoria", "raro"} or (kind == "viajante" and number == 6)
        if len(row["truths"]) != (1 if single else 2):
            bad("quantidade de verdades")
        if len(row["options"]) != 3 or len(set(row["options"])) != 3:
            bad("precisa de 3 opções diferentes")
        for label in row["options"]:
            if len(label.partition(" ")[2]) > 24:
                bad(f"rótulo longo: {label}")
        hosts = [text for _, text in row["intro"] if CLUE in text]
        if len(hosts) != 1 or hosts[0].count(CLUE) != 1:
            bad("a abertura precisa de um {pista}")
        elif not all(len(side.strip()) >= 30 for side in hosts[0].split(CLUE)):
            bad("{pista} precisa ficar no meio do parágrafo")
        if (kind == "mercador") != ("closed" in row) or len(row.get("closed", "")) > 24:
            bad("closed é o nome da mercadoria fechada, só no mercador")
        if kind == "viajante" and number == 6:
            if not row.get("requires") or not set(row["requires"]) <= marks:
                bad("requires sem marca gravada antes")
        elif "requires" in row:
            bad("requires fora do reencontro")
        for truth in row["truths"]:
            if not 60 <= len(truth["clue"]) <= 200:
                bad(f"pista com {len(truth['clue'])}")
            scene = [(tag, text.replace(CLUE, truth["clue"])) for tag, text in row["intro"]]
            limits = (400, 600) if kind == "mercador" else (520, 820)
            for error in body_errors(scene, *limits):
                bad(f"abertura: {error}")
            if len(truth["results"]) != 3:
                bad("precisa de 3 resultados")
            kinds = [result["type"] for result in truth["results"]]
            totals.update(kinds)
            if kind == "mercador" and (
                kinds[0] not in {"buy_potion", "buy_materials"}
                or kinds[1:] != ["buy_mystery", "calm"]
            ):
                bad("ordem do mercador")
            if kind != "mercador" and any(item.startswith("buy_") for item in kinds):
                bad("compra fora do mercador")
            if (kinds.count("codex") != 1) if kind == "memoria" else ("codex" in kinds):
                bad("codex no lugar errado")
            if kind == "raro" and "great" not in kinds:
                bad("raro sem great")
            if "great" in kinds and kind not in {"raro", "tesouro"}:
                bad("great fora de raro ou tesouro")
            for result in truth["results"]:
                if result["type"] not in TYPES:
                    bad(f"tipo desconhecido: {result['type']}")
                for error in body_errors(result["text"], 280, 560):
                    bad(f"resultado {result['type']}: {error}")
                effect = result.get("mystery", result["type"])
                body = " ".join(text for _, text in result["text"])
                for loss, words in LOSS.items():
                    ending = f"Você perdeu {words}."
                    if effect == loss and not result["text"][-1][1].endswith(" " + ending):
                        bad(f"{loss} precisa terminar com: {ending}")
                    if effect != loss and words.split()[0] in body:
                        bad(f"{words.split()[0]} fora de {loss}")
                if result["type"] == "buy_mystery" and result.get("mystery") not in MYSTERY:
                    bad("mystery inválido")
                if result["type"] == "codex":
                    fragments.append(result["fragment"])
                    if result["fragment"] not in codex:
                        bad(f"fragmento fora da lista: {result['fragment']}")
                if "mark" in result:
                    if len(result["mark"]) > 40:
                        bad("marca longa")
                    marks.add(result["mark"])
    if len(set(fragments)) != len(fragments):
        errors.append("fragmento repetido")
    if not 12 <= totals["fight"] <= 18:
        errors.append(f"fight = {totals['fight']} (12 a 18)")
    if not 6 <= totals["toll"] + totals["hurt"] <= 12:
        errors.append(f"toll + hurt = {totals['toll'] + totals['hurt']} (6 a 12)")
    if sum("great" in str([r["type"] for t in row["truths"] for r in t["results"]])
           for row in rows if row["kind"] == "tesouro") > 2:
        errors.append("great em mais de 2 tesouros")
    return errors


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    failed = False
    for region in sys.argv[1:] or REGIONS:
        errors = check(region)
        failed |= bool(errors)
        print(f"{region}: {'OK' if not errors else ''}")
        for error in errors:
            print(f"  - {error}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
