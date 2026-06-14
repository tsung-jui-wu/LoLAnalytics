"""Canonical data model shared by every pipeline stage.

`PositionEvent` is THE contract between ingest, transform, store, analyze, and serve.
It is defined once here and imported everywhere. Coordinates are always normalized to
0.0-1.0 in minimap space -- raw pixel coordinates must never leak past the pipeline.

Phase 1 introduces team-scouting: `team` now identifies the **organization** we scout
(e.g. "Seoul Sentinels"), and `side` ("blue"/"red") is a separate field for which half of
the map that org played that game. `GameMeta` and `DraftPick` describe each game's context
(series, draft, fearless constraints) so analysis can aggregate by team and date range.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

# Canonical side / role vocabularies. Kept here so every stage agrees on the strings.
SIDES: tuple[str, ...] = ("blue", "red")
ROLES: tuple[str, ...] = ("top", "jungle", "mid", "adc", "support")


@dataclass
class PositionEvent:
    """A single (timestamp, champion, position) detection in normalized minimap space.

    Attributes:
        game_id: Unique match identifier.
        timestamp: Seconds since game start.
        champion: Champion name, e.g. "Lee Sin".
        team: Organization that controls this champion (e.g. "Seoul Sentinels") -- who we scout.
        side: "blue" or "red" -- which half of the map this org played this game.
        role: One of ROLES (top/jungle/mid/adc/support).
        x: Normalized x in [0.0, 1.0], minimap space (0 = left/blue base side).
        y: Normalized y in [0.0, 1.0], minimap space (0 = bottom/blue base side).
        confidence: Detector confidence in [0.0, 1.0].
    """

    game_id: str
    timestamp: float
    champion: str
    team: str
    side: str
    role: str
    x: float
    y: float
    confidence: float

    def to_dict(self) -> dict[str, object]:
        """Return a plain dict (used by Parquet and JSON writers)."""
        return asdict(self)


@dataclass
class GameMeta:
    """Per-game context: series membership, participants, draft order, outcome.

    `team_blue` / `team_red` are organizations (the `team` values in PositionEvent). `first_pick`
    is the org that picked first in draft (2026 First Selection -- use this, NOT side, for
    pick-order reasoning). `series_id` + `game_in_series` + `best_of` group games into Bo3/Bo5
    series, which is what makes Hard Fearless meaningful.

    Attributes:
        game_id: Unique match identifier (matches PositionEvent.game_id).
        series_id: Identifier shared by all games in one Bo3/Bo5 series.
        game_in_series: 1-based index of this game within its series.
        best_of: Series length (3 or 5).
        date: ISO calendar date "YYYY-MM-DD" the game was played.
        patch: Game patch string, e.g. "26.11".
        split: Competitive split, e.g. "Spring".
        team_blue: Organization on blue side.
        team_red: Organization on red side.
        first_pick: Organization with first pick in draft.
        winner: Organization that won.
        duration: Game length in seconds.
    """

    game_id: str
    series_id: str
    game_in_series: int
    best_of: int
    date: str
    patch: str
    split: str
    team_blue: str
    team_red: str
    first_pick: str
    winner: str
    duration: int

    def to_dict(self) -> dict[str, object]:
        """Return a plain dict (used by Parquet and JSON writers)."""
        return asdict(self)


@dataclass
class DraftPick:
    """One champion pick in a game's draft.

    Reserved for the Phase 4C draft-analysis page; emitted now so fearless-draft data is ready.
    `pick_order` is the global 1..10 selection order derived from `first_pick` and standard
    competitive alternation (see ingest/draft.py).

    Attributes:
        game_id: Unique match identifier.
        team: Organization making the pick.
        side: "blue" or "red" -- this team's side that game.
        role: Role the champion was drafted to play.
        champion: Champion name.
        pick_order: Global pick order within the draft (1..10).
    """

    game_id: str
    team: str
    side: str
    role: str
    champion: str
    pick_order: int

    def to_dict(self) -> dict[str, object]:
        """Return a plain dict (used by Parquet and JSON writers)."""
        return asdict(self)
