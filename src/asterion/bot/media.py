"""Safe resolution of configured image references (Telegram file_id or file:)."""

from __future__ import annotations

import os
import random
from pathlib import Path

from asterion.domain.visuals import VISUAL_BY_COSMETIC, image_key, visual_art_key


def assets_root() -> Path:
    return Path(os.environ.get("ASTERION_ASSETS_DIR", "assets")).resolve()


def resolve_asset_file(
    ref: str,
    root: Path | None = None,
    *,
    selection_key: str | None = None,
    variant: int | None = None,
) -> Path | None:
    """Return the file for a ``file:`` ref only if it stays inside the assets root.

    Absolute paths, ``..`` escapes and symlinks leaving the root are refused.
    Both ``file:assets/x.png`` and ``file:x.png`` (relative to the root) work.
    With a wildcard, ``selection_key`` picks the same variant every time for
    that key; without it the variant is random. ``variant`` picks by position (it wraps
    around), so consecutive numbers show different variants.
    """
    base = (root or assets_root()).resolve()
    raw = ref.removeprefix("file:").strip()
    if not raw or "\0" in raw:
        return None
    candidate = Path(raw)
    if candidate.is_absolute() or candidate.drive:
        return None
    options = [Path.cwd() / candidate, base / candidate]
    for option in options:
        if "*" in option.name:
            # Wildcard in the file name: draw one of the matching variants.
            safe = _inside(option.parent, base, option.name)
            if safe:
                if variant is not None:
                    ordered = sorted(safe)
                    return ordered[variant % len(ordered)]
                if selection_key:
                    ordered = sorted(safe)
                    return random.Random(selection_key).choice(ordered)
                return random.choice(safe)
            continue
        try:
            resolved = option.resolve()
            resolved.relative_to(base)
        except (OSError, ValueError):
            continue
        if resolved.is_file():
            return resolved
    return None


def _inside(folder: Path, base: Path, pattern: str) -> list[Path]:
    """Files of ``folder`` matching ``pattern`` that stay inside ``base``."""
    found: list[Path] = []
    try:
        if "*" in str(folder) or "?" in str(folder):
            return found
        for item in folder.glob(pattern):
            resolved = item.resolve()
            resolved.relative_to(base)
            if resolved.is_file():
                found.append(resolved)
    except (OSError, ValueError):
        return []
    return found


def visual_image_key(
    images: dict[str, str],
    *,
    cosmetic_id: str,
    character: tuple[str, str, str] | None = None,
) -> str | None:
    """Image key of the visual bound to a cosmetic, only if art is configured.

    With ``character`` (race, gender, class) the art is the one drawn for that character.
    """
    visual = VISUAL_BY_COSMETIC.get(cosmetic_id)
    if visual is None:
        return None
    if character is None:
        key = image_key(visual.visual_id)
    else:
        key = visual_art_key(visual.visual_id, *character)
    return key if images.get(key) else None
