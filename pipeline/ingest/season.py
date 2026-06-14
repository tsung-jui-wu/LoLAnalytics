"""Season orchestrator: build the whole synthetic dataset (events + meta + drafts).

Ties the pieces together: schedule -> fearless drafts -> per-game motion. Everything is
deterministic given a base seed. This is the entry point the `generate` CLI and the tests use.
"""

from __future__ import annotations

from dataclasses import dataclass

from ingest.draft import build_drafts
from ingest.schedule import build_schedule, season_fraction
from ingest.synthetic import generate_game
from ingest.teams import TEAMS_BY_NAME
from transform.models import DraftPick, GameMeta, PositionEvent


@dataclass
class Season:
    """The complete synthetic season: position events, game metadata, and draft picks."""

    events: list[PositionEvent]
    games: list[GameMeta]
    drafts: list[DraftPick]


def generate_season(seed: int = 0, num_weeks: int = 6) -> Season:
    """Generate the full synthetic season as (events, games, drafts).

    `num_weeks` controls how many round-robin rounds are played (the full app uses 6; tests pass
    a smaller value for speed -- the baked drift still spans the whole window).
    """
    metas = build_schedule(seed=seed, num_weeks=num_weeks)
    drafts, rosters = build_drafts(metas)

    events: list[PositionEvent] = []
    for i, meta in enumerate(metas):
        team_for_side = {
            "blue": TEAMS_BY_NAME[meta.team_blue],
            "red": TEAMS_BY_NAME[meta.team_red],
        }
        frac = season_fraction(metas, meta.date)
        # Per-game seed keeps each game independent yet reproducible.
        events += generate_game(
            meta=meta,
            roster=rosters[meta.game_id],
            team_for_side=team_for_side,
            season_frac=frac,
            seed=seed * 1000 + i,
        )

    return Season(events=events, games=metas, drafts=drafts)
