"""Data-access layer for the serve API.

Loads the three Parquet stores once (cached per directory) and provides team + date-range +
role/champion/side/time-window filters. The API hands the browser only the filtered subset for
the current view -- the full dataset never crosses the wire (CLAUDE.md "constraints & gotchas").

The data directory defaults to <repo>/data/processed but can be overridden with the
LCK_DATA_DIR environment variable (used by tests).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import pandas as pd

from store.parquet_writer import read_events_frame

_REPO_ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_DIR = _REPO_ROOT / "data" / "processed"


@dataclass
class Frames:
    """The three loaded stores plus a game_id -> (date, patch) lookup."""

    positions: pd.DataFrame
    games: pd.DataFrame
    drafts: pd.DataFrame
    game_date: dict[str, str]
    game_patch: dict[str, str]


def data_dir() -> Path:
    """Resolve the active data directory (env override or default)."""
    return Path(os.environ.get("LCK_DATA_DIR", str(_DEFAULT_DIR)))


@lru_cache(maxsize=4)
def _load(dir_str: str) -> Frames:
    base = Path(dir_str)
    games = read_events_frame(base / "games.parquet")
    return Frames(
        positions=read_events_frame(base / "positions.parquet"),
        games=games,
        drafts=read_events_frame(base / "drafts.parquet"),
        game_date=dict(zip(games["game_id"], games["date"], strict=True)),
        game_patch=dict(zip(games["game_id"], games["patch"], strict=True)),
    )


def get_frames() -> Frames:
    """Return the cached frames for the active data directory."""
    return _load(str(data_dir()))


def reset_cache() -> None:
    """Clear the load cache (tests call this after writing fresh fixtures)."""
    _load.cache_clear()


# --- query helpers --------------------------------------------------------------------------


def list_teams() -> list[dict[str, object]]:
    """All organizations with their game count and date span."""
    f = get_frames()
    g = f.games
    teams: dict[str, list[str]] = {}
    for _, row in g.iterrows():
        for org in (row["team_blue"], row["team_red"]):
            teams.setdefault(org, []).append(row["date"])
    out = []
    for name in sorted(teams):
        dates = sorted(teams[name])
        out.append(
            {"name": name, "games": len(dates), "firstDate": dates[0], "lastDate": dates[-1]}
        )
    return out


def games_for(
    team: str | None = None, start: str | None = None, end: str | None = None
) -> pd.DataFrame:
    """GameMeta rows filtered by org participation and inclusive ISO date range."""
    g = get_frames().games.copy()
    if team:
        g = g[(g["team_blue"] == team) | (g["team_red"] == team)]
    if start:
        g = g[g["date"] >= start]
    if end:
        g = g[g["date"] <= end]
    return g.sort_values(["date", "game_id"])


def _eligible_game_ids(start: str | None, end: str | None) -> set[str]:
    g = get_frames().games
    mask = pd.Series(True, index=g.index)
    if start:
        mask &= g["date"] >= start
    if end:
        mask &= g["date"] <= end
    return set(g.loc[mask, "game_id"])


def positions_for(
    team: str,
    start: str | None = None,
    end: str | None = None,
    role: str | None = None,
    champion: str | None = None,
    side: str | None = None,
    t_start: float | None = None,
    t_end: float | None = None,
) -> pd.DataFrame:
    """Position rows for one org, scoped by date range + optional role/champion/side/time window.

    Always filtered to `team` (the org we scout) and to games within the date range -- so the
    response is a small subset, never the whole store.
    """
    p = get_frames().positions
    eligible = _eligible_game_ids(start, end)
    mask = (p["team"] == team) & (p["game_id"].isin(eligible))
    if role:
        mask &= p["role"] == role
    if champion:
        mask &= p["champion"] == champion
    if side:
        mask &= p["side"] == side
    if t_start is not None:
        mask &= p["timestamp"] >= t_start
    if t_end is not None:
        mask &= p["timestamp"] <= t_end
    return p.loc[mask]
