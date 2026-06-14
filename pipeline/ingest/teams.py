"""Scouting subjects: the 10 LCK organizations, with comfort pools and habitual tendencies.

Each team has a per-role comfort pool (ordered preference, drawn from the archetype set) that
drives drafting, and a `TeamTendency` describing its habitual movement style across several
dimensions. One tendency -- the jungler's early top-side presence -- carries a deliberate
*drift* across the season window so the analysis layer has a real temporal trend to surface.

The tendency numbers are illustrative synthetic personalities, NOT claims about how these real
orgs actually play. Tendencies are UNCONDITIONAL habits (no game-state conditioning yet); the
frontend labels them as such. See CLAUDE.md "Modeling approach: habit vs. reaction".
"""

from __future__ import annotations

from dataclasses import dataclass

from knowledge.archetypes import CHAMPIONS_BY_ROLE
from transform.models import ROLES


@dataclass(frozen=True)
class TeamTendency:
    """Habitual movement style for one team (all knobs in [0, 1]).

    Attributes:
        jungle_topside_start: Early-game (first ~3 min) top-side jungle lean at the window's
            start (1 = always invades/clears top-side). The headline drifting signal.
        jungle_topside_end: The same lean at the window's end -- the baked trend to detect.
        invade: Early jungle aggression/depth -- higher pushes the clear toward the river and
            into enemy territory, so the early-jungle heatmap reaches across the map.
        mid_roam_rate: How often mid leaves lane to roam.
        group_timing: How early the team groups as 5 (1 = groups early).
        map_focus: Where mid/support pressure concentrates: 0 = bot-focused, 1 = top-focused.
    """

    jungle_topside_start: float
    jungle_topside_end: float
    invade: float
    mid_roam_rate: float
    group_timing: float
    map_focus: float

    def jungle_topside_at(self, season_frac: float) -> float:
        """Linearly interpolate the jungle top-side lean at a point in the season [0, 1]."""
        f = max(0.0, min(1.0, season_frac))
        return self.jungle_topside_start + (self.jungle_topside_end - self.jungle_topside_start) * f


@dataclass(frozen=True)
class Team:
    """A scouting subject: an org name, per-role comfort pool, and habitual tendency."""

    name: str
    pool: dict[str, list[str]]  # role -> ordered comfort champions
    tendency: TeamTendency


def _pool(offset: int) -> dict[str, list[str]]:
    """Build a per-role comfort pool by rotating each role's champion list by `offset`.

    Rotation gives every team a distinct comfort order while keeping pools overlapping, so
    Hard Fearless actually forces later-game variety within a series.
    """
    pool: dict[str, list[str]] = {}
    for role in ROLES:
        champs = CHAMPIONS_BY_ROLE[role]
        k = offset % len(champs)
        pool[role] = champs[k:] + champs[:k]
    return pool


# The 10 LCK orgs, each with a distinct synthetic personality. Tuples below feed TeamTendency:
# (jungle_topside_start, jungle_topside_end, invade, mid_roam_rate, group_timing, map_focus).
_TEAM_DEFS: tuple[tuple[str, tuple[float, float, float, float, float, float]], ...] = (
    ("T1",                    (0.82, 0.45, 0.70, 0.80, 0.70, 0.60)),  # aggro, roam-heavy
    ("Gen.G",                 (0.40, 0.48, 0.30, 0.35, 0.30, 0.30)),  # methodical, scaling, bot
    ("Dplus KIA",             (0.70, 0.78, 0.50, 0.40, 0.45, 0.80)),  # top-focused splitpush
    ("Hanwha Life Esports",   (0.50, 0.72, 0.85, 0.70, 0.75, 0.55)),  # deep invades, drift up
    ("KT Rolster",            (0.58, 0.42, 0.45, 0.50, 0.50, 0.40)),  # balanced, slight bot
    ("Kwangdong Freecs",      (0.35, 0.58, 0.70, 0.65, 0.65, 0.25)),  # early bot dives
    ("Nongshim RedForce",     (0.46, 0.52, 0.25, 0.30, 0.35, 0.50)),  # passive, scaling
    ("DRX",                   (0.78, 0.30, 0.60, 0.85, 0.60, 0.65)),  # roam mid, strong drift down
    ("BNK FearX",             (0.60, 0.46, 0.82, 0.75, 0.80, 0.45)),  # chaotic, aggressive
    ("OKSavingsBank BRION",   (0.42, 0.50, 0.35, 0.40, 0.40, 0.20)),  # bot-focused scaling
)

TEAMS: tuple[Team, ...] = tuple(
    Team(name=name, pool=_pool(i), tendency=TeamTendency(*vals))
    for i, (name, vals) in enumerate(_TEAM_DEFS)
)

TEAMS_BY_NAME: dict[str, Team] = {t.name: t for t in TEAMS}
