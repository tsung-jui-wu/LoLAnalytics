"""Synthetic PositionEvent generator (Phase 0 stand-in for the CV ingestion stage).

Emits a deterministic, realistic-looking position stream for one fake game so the
visualization and analysis stack can be built before the detector exists. Coordinates are in
normalized minimap space: (0,0) = blue base (bottom-left), (1,1) = red base (top-right),
y grows upward. Sampling is 1 detection/second.

The motion model is intentionally simple: each champion moves toward a time-varying *target*
point with a capped speed, plus mild Gaussian jitter. Tactical structure (jungle pathing, mid
roams, recalls, a late teamfight) is expressed as scripted target segments.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from transform.models import PositionEvent

# --- Map landmarks (normalized minimap space) ---------------------------------------------
BLUE_FOUNTAIN = (0.06, 0.06)
RED_FOUNTAIN = (0.94, 0.94)
DRAGON_PIT = (0.70, 0.28)  # bottom-right river
BARON_PIT = (0.30, 0.72)  # top-left river

# Where each (team, role) farms during the laning phase.
LANE_HOME: dict[tuple[str, str], tuple[float, float]] = {
    ("blue", "top"): (0.12, 0.46),
    ("blue", "jungle"): (0.30, 0.30),
    ("blue", "mid"): (0.42, 0.42),
    ("blue", "adc"): (0.46, 0.12),
    ("blue", "support"): (0.40, 0.14),
    ("red", "top"): (0.46, 0.88),
    ("red", "jungle"): (0.70, 0.70),
    ("red", "mid"): (0.58, 0.58),
    ("red", "adc"): (0.88, 0.46),
    ("red", "support"): (0.86, 0.52),
}

# Champion assigned to each (team, role) -- a plausible recent LCK-style pool.
CHAMPIONS: dict[tuple[str, str], str] = {
    ("blue", "top"): "K'Sante",
    ("blue", "jungle"): "Vi",
    ("blue", "mid"): "Azir",
    ("blue", "adc"): "Varus",
    ("blue", "support"): "Rakan",
    ("red", "top"): "Gnar",
    ("red", "jungle"): "Lee Sin",
    ("red", "mid"): "Ahri",
    ("red", "adc"): "Aphelios",
    ("red", "support"): "Nautilus",
}

# Blue-side jungle clear route (first ~3 min): bot-side buff -> camps -> first gank.
BLUE_JUNGLE_PATH = [
    (0.20, 0.16),  # bottom-side buff
    (0.30, 0.24),  # gromp / wolves
    (0.24, 0.36),  # raptors
    (0.16, 0.50),  # top-side buff
    (0.22, 0.58),  # krugs / scuttle area
    (0.20, 0.62),  # gank top
]
# Red-side jungle clear route (mirrored), heading to a bot gank.
RED_JUNGLE_PATH = [
    (0.80, 0.84),
    (0.70, 0.76),
    (0.76, 0.64),
    (0.84, 0.50),
    (0.78, 0.42),
    (0.80, 0.38),  # gank bot
]

MOVE_SPEED = 0.022  # max normalized distance covered per second
JITTER_STD = 0.006  # Gaussian position noise


@dataclass
class _Segment:
    """A scripted target the champion moves toward during [t0, t1)."""

    t0: int
    t1: int
    target: tuple[float, float]


def _recall(home: tuple[float, float], fountain: tuple[float, float], t: int) -> list[_Segment]:
    """A recall: ~10s sitting in fountain at time t, then the mover drifts back home."""
    return [_Segment(t, t + 10, fountain), _Segment(t + 10, t + 11, home)]


def _path_segments(path: list[tuple[float, float]], t0: int, per_leg: int) -> list[_Segment]:
    """Turn a waypoint list into consecutive timed segments starting at t0."""
    segs: list[_Segment] = []
    t = t0
    for pt in path:
        segs.append(_Segment(t, t + per_leg, pt))
        t += per_leg
    return segs


def _build_scripts(
    team: str, role: str, home: tuple[float, float], duration: int
) -> list[_Segment]:
    """Per-champion scripted target overrides on top of the default (stay home)."""
    fountain = BLUE_FOUNTAIN if team == "blue" else RED_FOUNTAIN
    segs: list[_Segment] = []

    if role == "jungle":
        path = BLUE_JUNGLE_PATH if team == "blue" else RED_JUNGLE_PATH
        segs += _path_segments(path, t0=5, per_leg=30)  # ~3 min clear into a gank

    if role == "mid":
        # Two roams: one toward bot-ish, one toward top-ish, then back to lane each time.
        roam_a = (0.30, 0.22) if team == "blue" else (0.70, 0.78)
        roam_b = (0.24, 0.62) if team == "blue" else (0.76, 0.38)
        segs += [_Segment(360, 395, roam_a), _Segment(600, 640, roam_b)]

    # Everyone recalls once mid-game (staggered so they don't all recall together).
    recall_t = 300 + (hash((team, role)) % 120)
    segs += _recall(home, fountain, recall_t)

    # Late-game teamfight: all 10 converge on an objective pit, then it ends.
    pit = DRAGON_PIT if duration >= 1000 else BARON_PIT
    fight_start = duration - 150
    segs.append(_Segment(fight_start, duration + 1, pit))

    return segs


def _target_at(t: int, home: tuple[float, float], scripts: list[_Segment]) -> tuple[float, float]:
    """The active target at second t -- the last matching script segment, else lane home."""
    target = home
    for seg in scripts:
        if seg.t0 <= t < seg.t1:
            target = seg.target
    return target


def _simulate_champion(
    rng: np.random.Generator,
    game_id: str,
    team: str,
    role: str,
    duration: int,
) -> list[PositionEvent]:
    """Move one champion second-by-second toward its scripted targets with jitter."""
    home = LANE_HOME[(team, role)]
    champion = CHAMPIONS[(team, role)]
    scripts = _build_scripts(team, role, home, duration)

    events: list[PositionEvent] = []
    pos = np.array(home, dtype=float)

    for t in range(duration + 1):
        target = np.array(_target_at(t, home, scripts), dtype=float)
        delta = target - pos
        dist = float(np.linalg.norm(delta))
        if dist > MOVE_SPEED:
            pos = pos + (delta / dist) * MOVE_SPEED
        else:
            pos = target.copy()

        jittered = pos + rng.normal(0.0, JITTER_STD, size=2)
        x, y = float(np.clip(jittered[0], 0.0, 1.0)), float(np.clip(jittered[1], 0.0, 1.0))
        confidence = float(rng.uniform(0.80, 0.99))

        events.append(
            PositionEvent(
                game_id=game_id,
                timestamp=float(t),
                champion=champion,
                team=team,
                role=role,
                x=x,
                y=y,
                confidence=confidence,
            )
        )
    return events


def generate_game(
    game_id: str = "synthetic",
    duration: int = 1200,
    seed: int = 0,
) -> list[PositionEvent]:
    """Generate a full synthetic game as a list of PositionEvent records.

    Args:
        game_id: Identifier stamped on every event.
        duration: Game length in seconds (events sampled at 1/second, inclusive of t=0..duration).
        seed: RNG seed for reproducibility.

    Returns:
        Events for all 10 champions, sorted by (timestamp, team, role).
    """
    rng = np.random.default_rng(seed)
    events: list[PositionEvent] = []
    for (team, role) in CHAMPIONS:
        events += _simulate_champion(rng, game_id, team, role, duration)

    events.sort(key=lambda e: (e.timestamp, e.team, e.role))
    return events
