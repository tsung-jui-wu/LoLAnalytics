"""Hard Fearless draft generation.

For each Bo3/Bo5 series, a champion picked in any earlier game is locked out for *both* teams
for the rest of the series (LCK 2026 Hard Fearless). Picks are drawn from each team's per-role
comfort pool, in a standard snake pick order seeded by `first_pick` (2026 First Selection --
pick order follows first pick, not side).

Emits `DraftPick` records and a per-game `(side, role) -> champion` map the motion generator
uses to know who is playing each slot.
"""

from __future__ import annotations

from itertools import groupby

from ingest.teams import TEAMS_BY_NAME, Team
from knowledge.archetypes import CHAMPION_ARCHETYPES
from transform.models import ROLES, DraftPick, GameMeta

# Standard competitive pick order as a team sequence (F = first pick, S = second).
# Mirrors blue/red snake: B,R,R,B,B,R,R,B,B,R.
_SNAKE: tuple[str, ...] = ("F", "S", "S", "F", "F", "S", "S", "F", "F", "S")

# Per-game champion assignment: game_id -> {(side, role): champion}.
GameRoster = dict[str, dict[tuple[str, str], str]]


def _pick_champion(team: Team, role: str, used: set[str], taken_this_game: set[str]) -> str:
    """First comfort-pool champion for `role` not locked by fearless or already taken this game.

    Falls back to any unused champion (a "flex"/forced pick) if the role pool is exhausted --
    a safety net that, with the 10-per-role pool, only triggers in deep series.
    """
    for champ in team.pool[role]:
        if champ not in used and champ not in taken_this_game:
            return champ
    for champ in CHAMPION_ARCHETYPES:  # forced flex
        if champ not in used and champ not in taken_this_game:
            return champ
    raise RuntimeError(f"draft pool exhausted for {team.name} {role}")


_Roster = dict[tuple[str, str], str]


def _draft_game(meta: GameMeta, used: set[str]) -> tuple[list[DraftPick], _Roster]:
    """Draft one game, mutating the series-level `used` set for Hard Fearless."""
    first = TEAMS_BY_NAME[meta.first_pick]
    second_name = meta.team_red if meta.first_pick == meta.team_blue else meta.team_blue
    second = TEAMS_BY_NAME[second_name]

    def side_of(team: Team) -> str:
        return "blue" if team.name == meta.team_blue else "red"

    taken_this_game: set[str] = set()
    picks: list[DraftPick] = []
    roster: dict[tuple[str, str], str] = {}
    counts = {"F": 0, "S": 0}

    for pos, slot in enumerate(_SNAKE, start=1):
        team = first if slot == "F" else second
        role = ROLES[counts[slot]]
        counts[slot] += 1

        champ = _pick_champion(team, role, used, taken_this_game)
        used.add(champ)
        taken_this_game.add(champ)

        side = side_of(team)
        roster[(side, role)] = champ
        picks.append(
            DraftPick(
                game_id=meta.game_id,
                team=team.name,
                side=side,
                role=role,
                champion=champ,
                pick_order=pos,
            )
        )
    return picks, roster


def build_drafts(metas: list[GameMeta]) -> tuple[list[DraftPick], GameRoster]:
    """Generate fearless-respecting drafts for the whole season.

    Returns all `DraftPick` records (ordered by game) and a `game_id -> {(side, role): champion}`
    roster map for the motion generator.
    """
    all_picks: list[DraftPick] = []
    rosters: GameRoster = {}

    # Group by series; reset the fearless lockout at each series boundary.
    for _, series_metas in groupby(metas, key=lambda m: m.series_id):
        used: set[str] = set()
        for meta in sorted(series_metas, key=lambda m: m.game_in_series):
            picks, roster = _draft_game(meta, used)
            all_picks.extend(picks)
            rosters[meta.game_id] = roster
    return all_picks, rosters
