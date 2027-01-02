"""Quanto falta de um Elixir: ``48 min``, ``1 h`` ou ``1 h 48 min``."""

from __future__ import annotations

from datetime import UTC, datetime
from math import ceil


def time_left(moment: datetime, now: datetime | None = None) -> str:
    seconds = (moment - (now or datetime.now(UTC))).total_seconds()
    hours, minutes = divmod(max(1, ceil(seconds / 60)), 60)
    if not hours:
        return f"{minutes} min"
    return f"{hours} h {minutes} min" if minutes else f"{hours} h"
