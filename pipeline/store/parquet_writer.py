"""Canonical Parquet store for the three record types: positions, games, drafts.

These are the durable contract every downstream stage (Phase 1 serve/viz, Phase 4 analysis)
reads. A DynamoDB adapter will be added in Phase 5 without changing this interface.

The season writes three files under data/processed/:
    positions.parquet  -- all PositionEvent rows for every game (game_id column)
    games.parquet      -- one GameMeta row per game
    drafts.parquet     -- one DraftPick row per pick
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from transform.models import DraftPick, GameMeta, PositionEvent

# Column order / dtypes for each on-disk schema (matches the dataclass field order).
POSITION_COLUMNS: list[str] = [
    "game_id", "timestamp", "champion", "team", "side", "role", "x", "y", "confidence",
]
_POSITION_DTYPES = {
    "game_id": "string", "timestamp": "float64", "champion": "string", "team": "string",
    "side": "string", "role": "string", "x": "float64", "y": "float64", "confidence": "float64",
}

GAME_COLUMNS: list[str] = [
    "game_id", "series_id", "game_in_series", "best_of", "date", "patch", "split",
    "team_blue", "team_red", "first_pick", "winner", "duration",
]
_GAME_DTYPES = {
    "game_id": "string", "series_id": "string", "game_in_series": "int64", "best_of": "int64",
    "date": "string", "patch": "string", "split": "string", "team_blue": "string",
    "team_red": "string", "first_pick": "string", "winner": "string", "duration": "int64",
}

DRAFT_COLUMNS: list[str] = ["game_id", "team", "side", "role", "champion", "pick_order"]
_DRAFT_DTYPES = {
    "game_id": "string", "team": "string", "side": "string", "role": "string",
    "champion": "string", "pick_order": "int64",
}

# Back-compat alias (older imports referenced COLUMNS = the positions schema).
COLUMNS = POSITION_COLUMNS


def _to_frame(rows: list[object], columns: list[str], dtypes: dict[str, str]) -> pd.DataFrame:
    frame = pd.DataFrame([r.to_dict() for r in rows], columns=columns)
    return frame.astype(dtypes)


def events_to_frame(events: list[PositionEvent]) -> pd.DataFrame:
    """Convert PositionEvent records into a typed DataFrame with the canonical schema."""
    return _to_frame(events, POSITION_COLUMNS, _POSITION_DTYPES)


def games_to_frame(games: list[GameMeta]) -> pd.DataFrame:
    """Convert GameMeta records into a typed DataFrame."""
    return _to_frame(games, GAME_COLUMNS, _GAME_DTYPES)


def drafts_to_frame(drafts: list[DraftPick]) -> pd.DataFrame:
    """Convert DraftPick records into a typed DataFrame."""
    return _to_frame(drafts, DRAFT_COLUMNS, _DRAFT_DTYPES)


def _write(frame: pd.DataFrame, path: str | Path) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(out, engine="pyarrow", index=False)
    return out


def write_events(events: list[PositionEvent], path: str | Path) -> Path:
    """Write PositionEvent rows to Parquet. Returns the resolved output path."""
    return _write(events_to_frame(events), path)


def write_games(games: list[GameMeta], path: str | Path) -> Path:
    """Write GameMeta rows to Parquet. Returns the resolved output path."""
    return _write(games_to_frame(games), path)


def write_drafts(drafts: list[DraftPick], path: str | Path) -> Path:
    """Write DraftPick rows to Parquet. Returns the resolved output path."""
    return _write(drafts_to_frame(drafts), path)


def read_events_frame(path: str | Path) -> pd.DataFrame:
    """Read a Parquet file back into a DataFrame (used by tests/analysis/serve)."""
    return pd.read_parquet(path, engine="pyarrow")
