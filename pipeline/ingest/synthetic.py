"""Synthetic PositionEvent generator (Phase 0/1 stand-in for the CV ingestion stage).

Emits a deterministic, realistic-looking position stream per game so the visualization and
analysis stack can be built before the detector exists. Coordinates are normalized minimap
space: (0,0) = blue base (bottom-left), (1,1) = red base (top-right), y grows upward. Sampling
is 1 detection/second.

Motion is a simple target-seeking model (move toward a time-varying target at capped speed plus
jitter) whose scripted targets are modulated by two knowledge sources so the data is *learnable*:

* champion archetype  -- high `scaling` farms longer and groups later; high `aggression` roams
  earlier; (knowledge/archetypes.py)
* team tendency       -- the jungler's early top-side lean (with season drift) and mid roam rate.
  (ingest/teams.py)

The jungle clear is a continuous blend between a top-side and a bot-side route weighted by the
team's (date-dependent) top-side lean, so a team's drifting habit shows up as a smooth trend in
early top-side jungle presence.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ingest.teams import Team, TeamTendency
from knowledge.archetypes import ChampionArchetype, archetype
from transform.models import ROLES, GameMeta, PositionEvent

# --- Map landmarks (normalized minimap space) ---------------------------------------------
BLUE_FOUNTAIN = (0.06, 0.06)
RED_FOUNTAIN = (0.94, 0.94)
DRAGON_PIT = (0.70, 0.28)  # bottom-right river
BARON_PIT = (0.30, 0.72)  # top-left river

# Where each (side, role) farms during the laning phase.
LANE_HOME: dict[tuple[str, str], tuple[float, float]] = {
    ("blue", "top"): (0.12, 0.46),
    # Jungle rest point sits inside the jungle (off the mid diagonal) so region stats read right.
    ("blue", "jungle"): (0.22, 0.36),
    ("blue", "mid"): (0.42, 0.42),
    ("blue", "adc"): (0.46, 0.12),
    ("blue", "support"): (0.40, 0.14),
    ("red", "top"): (0.46, 0.88),
    ("red", "jungle"): (0.78, 0.64),
    ("red", "mid"): (0.58, 0.58),
    ("red", "adc"): (0.88, 0.46),
    ("red", "support"): (0.86, 0.52),
}

# Jungle clear routes (first ~3 min), per side, as top-side vs bot-side variants. The generator
# blends between them by the team's top-side lean. Top-side legs stay in y>x; bot-side in x>y.
JUNGLE_PATHS: dict[tuple[str, str], list[tuple[float, float]]] = {
    ("blue", "top"): [
        (0.20, 0.16), (0.26, 0.30), (0.20, 0.42), (0.16, 0.50), (0.20, 0.58), (0.20, 0.62),
    ],
    ("blue", "bot"): [
        (0.20, 0.16), (0.30, 0.22), (0.40, 0.26), (0.50, 0.22), (0.56, 0.18), (0.58, 0.16),
    ],
    ("red", "top"): [
        (0.80, 0.84), (0.70, 0.78), (0.60, 0.74), (0.50, 0.78), (0.46, 0.82), (0.44, 0.86),
    ],
    ("red", "bot"): [
        (0.80, 0.84), (0.70, 0.78), (0.60, 0.74), (0.50, 0.78), (0.78, 0.42), (0.80, 0.38),
    ],
}

MOVE_SPEED = 0.022  # max normalized distance covered per second
JITTER_STD = 0.006  # Gaussian position noise
JUNGLE_LEG_SECONDS = 30  # ~3 min clear across 6 legs

# Deterministic per-role recall stagger (avoids process-salted hash()).
ROLE_STAGGER: dict[str, int] = {"top": 0, "jungle": 20, "mid": 40, "adc": 60, "support": 80}


@dataclass
class _Segment:
    """A scripted target the champion moves toward during [t0, t1)."""

    t0: int
    t1: int
    target: tuple[float, float]


def _lerp(a: tuple[float, float], b: tuple[float, float], w: float) -> tuple[float, float]:
    return (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w)


def _recall(home: tuple[float, float], fountain: tuple[float, float], t: int) -> list[_Segment]:
    """A recall: ~10s sitting in fountain at time t, then the mover drifts back home."""
    return [_Segment(t, t + 10, fountain), _Segment(t + 10, t + 11, home)]


def _invade_offset(side: str, invade: float) -> tuple[float, float]:
    """Push a blue/red jungle point toward the river+enemy along the anti-diagonal.

    Moving by equal (dx, dy) shifts toward enemy territory without changing the top-side balance
    (y - x stays constant), so `invade` is orthogonal to the jungle_topside trend.
    """
    k = 0.12 * invade
    return (k, k) if side == "blue" else (-k, -k)


def _blended_jungle_path(side: str, topside_weight: float, invade: float) -> list[_Segment]:
    """Jungle clear as a per-leg blend of bot-side/top-side routes, pushed by invade depth."""
    bot = JUNGLE_PATHS[(side, "bot")]
    top = JUNGLE_PATHS[(side, "top")]
    ox, oy = _invade_offset(side, invade)
    segs: list[_Segment] = []
    t = 5  # leave fountain a few seconds in
    for bot_pt, top_pt in zip(bot, top, strict=True):
        bx, by = _lerp(bot_pt, top_pt, topside_weight)
        # Invade ramps in over the clear (deeper toward the gank), capped on-map.
        leg = (t - 5) / (JUNGLE_LEG_SECONDS * len(bot))
        target = (
            min(0.97, max(0.03, bx + ox * leg)),
            min(0.97, max(0.03, by + oy * leg)),
        )
        segs.append(_Segment(t, t + JUNGLE_LEG_SECONDS, target))
        t += JUNGLE_LEG_SECONDS
    return segs


def _mid_roam_segments(
    side: str, tendency: TeamTendency, arch: ChampionArchetype
) -> list[_Segment]:
    """Mid roams whose count/earliness scale with roam rate + aggression; side by map_focus."""
    intensity = 0.5 * tendency.mid_roam_rate + 0.5 * arch.aggression
    toward_bot = (0.30, 0.22) if side == "blue" else (0.70, 0.78)
    toward_top = (0.24, 0.62) if side == "blue" else (0.76, 0.38)
    # Favored roam follows the team's map focus (0 = bot, 1 = top); the other is the second roam.
    primary, secondary = (
        (toward_top, toward_bot) if tendency.map_focus >= 0.5 else (toward_bot, toward_top)
    )
    segs: list[_Segment] = []
    first_start = int(420 - 120 * intensity)
    segs.append(_Segment(first_start, first_start + int(25 + 20 * intensity), primary))
    if intensity >= 0.55:
        segs.append(_Segment(640, 640 + int(25 + 20 * intensity), secondary))
    return segs


def _support_roam_segments(side: str, tendency: TeamTendency) -> list[_Segment]:
    """Support excursions from the bot lane toward the team's focus side (vision/objectives).

    Gives supports a livelier footprint than sitting in lane, and makes bot- vs top-focused teams
    look different on the map.
    """
    # Targets near the objective on each side of the river.
    to_dragon = (0.62, 0.30) if side == "blue" else (0.74, 0.46)
    to_baron = (0.30, 0.58) if side == "blue" else (0.46, 0.72)
    target = to_baron if tendency.map_focus >= 0.5 else to_dragon
    # Longer excursions for strongly side-focused teams, shorter for balanced ones.
    dur = int(25 + 25 * max(tendency.map_focus, 1.0 - tendency.map_focus))
    return [
        _Segment(500, 500 + dur, target),
        _Segment(820, 820 + dur, target),
    ]


def _build_scripts(
    side: str,
    role: str,
    arch: ChampionArchetype,
    tendency: TeamTendency,
    season_frac: float,
    side_scaling: float,
    duration: int,
) -> list[_Segment]:
    """Per-champion scripted target overrides on top of the default (stay at lane home)."""
    home = LANE_HOME[(side, role)]
    fountain = BLUE_FOUNTAIN if side == "blue" else RED_FOUNTAIN
    segs: list[_Segment] = []

    if role == "jungle":
        topside_weight = tendency.jungle_topside_at(season_frac)
        segs += _blended_jungle_path(side, topside_weight, tendency.invade)

    if role == "mid":
        segs += _mid_roam_segments(side, tendency, arch)

    if role == "support":
        segs += _support_roam_segments(side, tendency)

    # Recall once mid-game; high-scaling champions farm longer before backing (staggered by role).
    recall_t = 300 + ROLE_STAGGER[role] + int(120 * arch.scaling)
    segs += _recall(home, fountain, recall_t)

    # Late teamfight: all 10 converge on an objective pit. Scaling/passive comps group later;
    # aggressive, early-grouping comps converge sooner.
    group_offset = 150 + int(250 * tendency.group_timing) + int(250 * (1.0 - side_scaling))
    fight_start = max(duration - group_offset, 240)
    pit = DRAGON_PIT if duration % 2 == 0 else BARON_PIT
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
    meta: GameMeta,
    team: Team,
    side: str,
    role: str,
    champion: str,
    season_frac: float,
    side_scaling: float,
) -> list[PositionEvent]:
    """Move one champion second-by-second toward its scripted targets with jitter."""
    home = LANE_HOME[(side, role)]
    arch = archetype(champion)
    scripts = _build_scripts(
        side, role, arch, team.tendency, season_frac, side_scaling, meta.duration
    )

    events: list[PositionEvent] = []
    pos = np.array(home, dtype=float)

    for t in range(meta.duration + 1):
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
                game_id=meta.game_id,
                timestamp=float(t),
                champion=champion,
                team=team.name,
                side=side,
                role=role,
                x=x,
                y=y,
                confidence=confidence,
            )
        )
    return events


def generate_game(
    meta: GameMeta,
    roster: dict[tuple[str, str], str],
    team_for_side: dict[str, Team],
    season_frac: float,
    seed: int = 0,
) -> list[PositionEvent]:
    """Generate one synthetic game as PositionEvent records.

    Args:
        meta: GameMeta for this game (duration, participants, date-derived context).
        roster: {(side, role): champion} from the draft.
        team_for_side: {"blue": Team, "red": Team} -- org + tendency per side this game.
        season_frac: Position of this game in the season window [0, 1], for drifting tendencies.
        seed: RNG seed for reproducibility.

    Returns:
        Events for all 10 champions, sorted by (timestamp, side, role).
    """
    rng = np.random.default_rng(seed)

    # Comp-level scaling per side drives late-grouping timing (scaling comps farm/group later).
    side_scaling = {
        s: float(np.mean([archetype(roster[(s, r)]).scaling for r in ROLES]))
        for s in ("blue", "red")
    }

    events: list[PositionEvent] = []
    for (side, role) in sorted(roster):
        champion = roster[(side, role)]
        team = team_for_side[side]
        events += _simulate_champion(
            rng, meta, team, side, role, champion, season_frac, side_scaling[side]
        )

    events.sort(key=lambda e: (e.timestamp, e.side, e.role))
    return events
