"""JSON sidecar exporter for the Phase 0 frontend.

Writes the same events as the Parquet store into a compact JSON the Next.js app fetches
client-side from `web/public/data/`. Field names are camelCase / short to mirror the TS
`PositionEvent` + `GameData` types -- keep this in sync with `web/types/position-event.ts`.
"""

from __future__ import annotations

import json
from pathlib import Path

from transform.models import PositionEvent


def build_game_data(events: list[PositionEvent], game_id: str) -> dict[str, object]:
    """Shape events into the `GameData` object the frontend expects.

    Structure:
        {
          "gameId": str,
          "durationSec": float,           # max timestamp
          "champions": [{champion, team, role}, ...],   # unique roster, stable order
          "events": [{t, champion, team, role, x, y, confidence}, ...]  # sorted by t
        }
    """
    events_sorted = sorted(events, key=lambda e: (e.timestamp, e.team, e.role))
    duration = max((e.timestamp for e in events), default=0.0)

    roster: list[dict[str, str]] = []
    seen: set[tuple[str, str, str]] = set()
    for e in events_sorted:
        key = (e.champion, e.team, e.role)
        if key not in seen:
            seen.add(key)
            roster.append({"champion": e.champion, "team": e.team, "role": e.role})

    return {
        "gameId": game_id,
        "durationSec": duration,
        "champions": roster,
        "events": [
            {
                "t": e.timestamp,
                "champion": e.champion,
                "team": e.team,
                "role": e.role,
                "x": round(e.x, 5),
                "y": round(e.y, 5),
                "confidence": round(e.confidence, 4),
            }
            for e in events_sorted
        ],
    }


def write_web_json(events: list[PositionEvent], game_id: str, path: str | Path) -> Path:
    """Write the GameData JSON sidecar, creating parent directories as needed.

    Returns the resolved output path.
    """
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(build_game_data(events, game_id), separators=(",", ":")), "utf-8")
    return out
