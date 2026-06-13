"""Canonical PositionEvent store: Parquet via pandas/pyarrow.

This is the durable contract output every downstream stage (Phase 1 viz, Phase 4 analysis)
reads. A DynamoDB adapter will be added in Phase 5 without changing this interface.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from transform.models import PositionEvent

# Column order for the on-disk schema (matches PositionEvent field order).
COLUMNS: list[str] = [
    "game_id",
    "timestamp",
    "champion",
    "team",
    "role",
    "x",
    "y",
    "confidence",
]


def events_to_frame(events: list[PositionEvent]) -> pd.DataFrame:
    """Convert PositionEvent records into a typed DataFrame with the canonical schema."""
    frame = pd.DataFrame([e.to_dict() for e in events], columns=COLUMNS)
    return frame.astype(
        {
            "game_id": "string",
            "timestamp": "float64",
            "champion": "string",
            "team": "string",
            "role": "string",
            "x": "float64",
            "y": "float64",
            "confidence": "float64",
        }
    )


def write_events(events: list[PositionEvent], path: str | Path) -> Path:
    """Write events to a Parquet file, creating parent directories as needed.

    Returns the resolved output path.
    """
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    events_to_frame(events).to_parquet(out, engine="pyarrow", index=False)
    return out


def read_events_frame(path: str | Path) -> pd.DataFrame:
    """Read a PositionEvent Parquet file back into a DataFrame (used by tests/analysis)."""
    return pd.read_parquet(path, engine="pyarrow")
