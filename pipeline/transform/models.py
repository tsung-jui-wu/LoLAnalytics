"""Canonical data model shared by every pipeline stage.

`PositionEvent` is THE contract between ingest, transform, store, analyze, and serve.
It is defined once here and imported everywhere. Coordinates are always normalized to
0.0-1.0 in minimap space -- raw pixel coordinates must never leak past the pipeline.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

# Canonical role / team vocabularies. Kept here so every stage agrees on the strings.
TEAMS: tuple[str, ...] = ("blue", "red")
ROLES: tuple[str, ...] = ("top", "jungle", "mid", "adc", "support")


@dataclass
class PositionEvent:
    """A single (timestamp, champion, position) detection in normalized minimap space.

    Attributes:
        game_id: Unique match identifier.
        timestamp: Seconds since game start.
        champion: Champion name, e.g. "Lee Sin".
        team: "blue" or "red".
        role: One of ROLES (top/jungle/mid/adc/support).
        x: Normalized x in [0.0, 1.0], minimap space (0 = left/blue base side).
        y: Normalized y in [0.0, 1.0], minimap space (0 = bottom/blue base side).
        confidence: Detector confidence in [0.0, 1.0].
    """

    game_id: str
    timestamp: float
    champion: str
    team: str
    role: str
    x: float
    y: float
    confidence: float

    def to_dict(self) -> dict[str, object]:
        """Return a plain dict (used by Parquet and JSON writers)."""
        return asdict(self)
