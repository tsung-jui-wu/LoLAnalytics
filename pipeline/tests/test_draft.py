"""Tests for fearless draft generation."""

from __future__ import annotations

from collections import defaultdict
from itertools import groupby

from transform.models import ROLES


def test_each_game_has_five_picks_per_team_one_per_role(season):
    by_game: dict[str, list] = defaultdict(list)
    for p in season.drafts:
        by_game[p.game_id].append(p)

    for game_id, picks in by_game.items():
        assert len(picks) == 10, f"{game_id} has {len(picks)} picks"
        by_team: dict[str, list] = defaultdict(list)
        for p in picks:
            by_team[p.team].append(p)
        assert len(by_team) == 2
        for team, team_picks in by_team.items():
            roles = sorted(p.role for p in team_picks)
            assert roles == sorted(ROLES), f"{game_id} {team} roles {roles}"


def test_no_mirror_pick_within_a_game(season):
    by_game: dict[str, list[str]] = defaultdict(list)
    for p in season.drafts:
        by_game[p.game_id].append(p.champion)
    for game_id, champs in by_game.items():
        assert len(champs) == len(set(champs)), f"duplicate champion in {game_id}"


def test_hard_fearless_no_reuse_within_a_series(season):
    """A champion used in any game of a series must not reappear later in that series."""
    # Map game_id -> series_id and game_in_series.
    series_of = {m.game_id: m.series_id for m in season.games}
    order_of = {m.game_id: m.game_in_series for m in season.games}

    picks_by_game: dict[str, list[str]] = defaultdict(list)
    for p in season.drafts:
        picks_by_game[p.game_id].append(p.champion)

    # Group games by series, walk in series order, ensure no champion repeats.
    games_sorted = sorted(series_of, key=lambda g: (series_of[g], order_of[g]))
    for series_id, game_ids in groupby(games_sorted, key=lambda g: series_of[g]):
        seen: set[str] = set()
        for game_id in game_ids:
            champs = picks_by_game[game_id]
            clash = seen.intersection(champs)
            assert not clash, f"series {series_id}: {clash} reused in {game_id}"
            seen.update(champs)


def test_pick_order_is_one_to_ten(season):
    by_game: dict[str, list[int]] = defaultdict(list)
    for p in season.drafts:
        by_game[p.game_id].append(p.pick_order)
    for game_id, orders in by_game.items():
        assert sorted(orders) == list(range(1, 11)), f"{game_id} pick_order {sorted(orders)}"
