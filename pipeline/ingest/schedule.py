"""Season schedule: a round-robin of the 10 LCK teams over a ~6-week window.

Uses the circle method so every team plays exactly one Bo3/Bo5 series each week against a
distinct opponent, giving each team games spread across the whole window (good for trends) and
~70 games total (within the project's ~100-game scale). Dates span six weeks ending just before
the project's "today". Everything is deterministic given a seed.
"""

from __future__ import annotations

from datetime import date, timedelta

import numpy as np

from ingest.teams import TEAMS
from transform.models import GameMeta

# Six-week window. Monday starts; final games land a few days before 2026-06-13 ("today").
SEASON_START = date(2026, 5, 4)
SPLIT = "Summer"
NUM_WEEKS = 6


def _round_robin_pairings(n: int, num_rounds: int) -> list[list[tuple[int, int]]]:
    """Circle-method round robin: each round pairs all `n` teams into n/2 distinct matches."""
    arr = list(range(n))
    rounds: list[list[tuple[int, int]]] = []
    for _ in range(num_rounds):
        rounds.append([(arr[i], arr[n - 1 - i]) for i in range(n // 2)])
        arr = [arr[0], arr[-1], *arr[1:-1]]  # fix first, rotate the rest
    return rounds


def _patch_for_week(week: int) -> str:
    """One patch every two weeks: 26.12 (wk0-1), 26.13 (wk2-3), 26.14 (wk4-5)."""
    return f"26.{12 + week // 2}"


def _distribute_wins(
    winner: str, loser: str, games_played: int, rng: np.random.Generator
) -> list[str]:
    """Per-game winners: `winner` clinches on the final game; losses fill earlier games."""
    needed = games_played // 2 + 1  # majority that ends the series
    loser_wins = games_played - needed
    early = [winner] * (needed - 1) + [loser] * loser_wins
    rng.shuffle(early)
    return [*early, winner]


def build_schedule(seed: int = 0, num_weeks: int = NUM_WEEKS) -> list[GameMeta]:
    """Realize the round robin into a flat, ordered list of GameMeta."""
    rng = np.random.default_rng(seed)
    rounds = _round_robin_pairings(len(TEAMS), num_weeks)

    metas: list[GameMeta] = []
    series_no = 0
    for week, pairings in enumerate(rounds):
        patch = _patch_for_week(week)
        for day, (a_idx, b_idx) in enumerate(pairings):
            series_no += 1
            series_id = f"S{series_no:02d}"
            team_a, team_b = TEAMS[a_idx].name, TEAMS[b_idx].name
            # Mostly Bo3; ~1 in 4 series is a Bo5.
            best_of = 5 if rng.random() < 0.25 else 3
            games_played = (
                int(rng.integers(3, 5)) if best_of == 5 else int(rng.integers(2, 4))
            )
            base_day = SEASON_START + timedelta(days=week * 7 + day)

            series_winner = team_a if rng.random() < 0.5 else team_b
            series_loser = team_b if series_winner == team_a else team_a
            winners = _distribute_wins(series_winner, series_loser, games_played, rng)

            for g in range(1, games_played + 1):
                # Alternate sides and first pick across the series.
                if g % 2 == 1:
                    team_blue, team_red = team_a, team_b
                else:
                    team_blue, team_red = team_b, team_a
                first_pick = team_a if g % 2 == 1 else team_b

                metas.append(
                    GameMeta(
                        game_id=f"{series_id}-g{g}",
                        series_id=series_id,
                        game_in_series=g,
                        best_of=best_of,
                        date=base_day.isoformat(),
                        patch=patch,
                        split=SPLIT,
                        team_blue=team_blue,
                        team_red=team_red,
                        first_pick=first_pick,
                        winner=winners[g - 1],
                        duration=int(rng.integers(1500, 2000)),
                    )
                )
    return metas


def season_fraction(metas: list[GameMeta], game_date: str) -> float:
    """Position a game's date within the season window as a fraction in [0, 1].

    Used to evaluate drifting tendencies. 0 = first game's date, 1 = last game's date.
    """
    dates = sorted(date.fromisoformat(m.date) for m in metas)
    first, last = dates[0], dates[-1]
    span = (last - first).days or 1
    return (date.fromisoformat(game_date) - first).days / span
