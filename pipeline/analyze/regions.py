"""Map-region classification in normalized minimap space.

Splits the Rift into interpretable zones -- the three lanes, the river, four jungle quadrants,
and the two bases -- so analysis can report "time in region" breakdowns (jungle pathing, lane
presence, river control). Reused by the serve layer now and the Phase 4 tactic detectors later.

Normalized convention (see CLAUDE.md / models.py): (0,0) = blue base (bottom-left), (1,1) = red
base (top-right), y grows upward. The river runs along the anti-diagonal x + y = 1 (top-left
Baron side -> bottom-right Dragon side); mid lane runs along the main diagonal x = y.
"""

from __future__ import annotations

from collections.abc import Iterable

# Canonical region vocabulary (stable ordering for charts/legends).
REGIONS: tuple[str, ...] = (
    "base_blue",
    "base_red",
    "top_lane",
    "mid_lane",
    "bot_lane",
    "river",
    "jng_blue_top",
    "jng_blue_bot",
    "jng_red_top",
    "jng_red_bot",
)

_LANE_HALF_WIDTH = 0.085  # distance from a lane centerline still counted as "in lane"
_RIVER_HALF_WIDTH = 0.085  # distance from the anti-diagonal still counted as "in river"
_BASE_RADIUS = 0.13  # radius around a fountain counted as "in base"

_BLUE_FOUNTAIN = (0.06, 0.06)
_RED_FOUNTAIN = (0.94, 0.94)

# Lane centerlines as polylines (normalized, y-up). Top hugs the left+top edges, bot the
# bottom+right edges, mid the main diagonal.
_TOP_LANE = ((0.09, 0.09), (0.09, 0.91), (0.91, 0.91))
_BOT_LANE = ((0.09, 0.09), (0.91, 0.09), (0.91, 0.91))
_MID_LANE = ((0.13, 0.13), (0.87, 0.87))


def _dist(ax: float, ay: float, bx: float, by: float) -> float:
    return ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5


def _point_to_segment(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    """Shortest distance from point (px,py) to segment (ax,ay)-(bx,by)."""
    dx, dy = bx - ax, by - ay
    seg_len_sq = dx * dx + dy * dy
    if seg_len_sq == 0.0:
        return _dist(px, py, ax, ay)
    t = ((px - ax) * dx + (py - ay) * dy) / seg_len_sq
    t = max(0.0, min(1.0, t))
    return _dist(px, py, ax + t * dx, ay + t * dy)


def _dist_to_polyline(px: float, py: float, pts: tuple[tuple[float, float], ...]) -> float:
    return min(
        _point_to_segment(px, py, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
        for i in range(len(pts) - 1)
    )


def classify(x: float, y: float) -> str:
    """Classify a normalized minimap point into exactly one region in REGIONS.

    Priority: bases first (recalls), then lanes, then river, then jungle quadrant fallback.
    """
    if _dist(x, y, *_BLUE_FOUNTAIN) <= _BASE_RADIUS:
        return "base_blue"
    if _dist(x, y, *_RED_FOUNTAIN) <= _BASE_RADIUS:
        return "base_red"

    lane_dists = {
        "top_lane": _dist_to_polyline(x, y, _TOP_LANE),
        "mid_lane": _dist_to_polyline(x, y, _MID_LANE),
        "bot_lane": _dist_to_polyline(x, y, _BOT_LANE),
    }
    nearest_lane, nearest_d = min(lane_dists.items(), key=lambda kv: kv[1])
    if nearest_d <= _LANE_HALF_WIDTH:
        return nearest_lane

    if abs(x + y - 1.0) <= _RIVER_HALF_WIDTH:
        return "river"

    # Jungle quadrant: anti-diagonal (x+y=1) splits blue (<1) from red (>1) territory;
    # main diagonal (x=y) splits top-side (y>x) from bot-side (x>y).
    blue_side = (x + y) < 1.0
    top_side = y > x
    if blue_side:
        return "jng_blue_top" if top_side else "jng_blue_bot"
    return "jng_red_top" if top_side else "jng_red_bot"


def region_breakdown(points: Iterable[tuple[float, float]]) -> dict[str, float]:
    """Fraction of points falling in each region. Returns all REGIONS keys (0.0 if empty)."""
    counts = dict.fromkeys(REGIONS, 0)
    total = 0
    for x, y in points:
        counts[classify(x, y)] += 1
        total += 1
    if total == 0:
        return dict.fromkeys(REGIONS, 0.0)
    return {region: counts[region] / total for region in REGIONS}
