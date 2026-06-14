"""Tests for the synthetic season generator (multi-game, archetype/tendency driven)."""

from __future__ import annotations

from collections import defaultdict

from ingest.season import generate_season
from transform.models import ROLES, SIDES


def test_coordinates_normalized(season):
    assert season.events, "generator produced no events"
    for e in season.events:
        assert 0.0 <= e.x <= 1.0, f"x out of range: {e.x}"
        assert 0.0 <= e.y <= 1.0, f"y out of range: {e.y}"
        assert 0.0 <= e.confidence <= 1.0


def test_team_is_org_and_side_is_separate(season):
    # `team` is an organization name, never a side string; `side` is one of SIDES.
    for e in season.events:
        assert e.side in SIDES
        assert e.team not in SIDES, "team must be an org, not a side"


def test_each_game_has_ten_champions_full_roles_per_side(season):
    by_game: dict[str, list] = defaultdict(list)
    for e in season.events:
        by_game[e.game_id].append(e)

    assert len(by_game) == len(season.games)
    for game_id, events in by_game.items():
        champs = {e.champion for e in events}
        assert len(champs) == 10, f"{game_id} has {len(champs)} champions"
        for side in SIDES:
            roles = {e.role for e in events if e.side == side}
            assert roles == set(ROLES), f"{game_id} side {side} missing {set(ROLES) - roles}"


def test_one_sample_per_second_per_champion(season):
    by_key: dict[tuple, int] = defaultdict(int)
    durations = {m.game_id: m.duration for m in season.games}
    for e in season.events:
        by_key[(e.game_id, e.side, e.role)] += 1
    for (game_id, _side, _role), n in by_key.items():
        assert n == durations[game_id] + 1


def test_deterministic_with_seed():
    a = generate_season(seed=0)
    b = generate_season(seed=0)
    assert len(a.events) == len(b.events)
    assert [(e.x, e.y) for e in a.events[:500]] == [(e.x, e.y) for e in b.events[:500]]


def test_jungle_topside_drift_is_present(season):
    """DRX's jungler should invade top-side early at season start, much less so by the end.

    This is the deliberate trend the analysis layer must surface (start 0.78 -> end 0.30).
    """
    team = "DRX"
    # Group Seoul's early (t<180) jungle points by game date.
    by_date: dict[str, list[bool]] = defaultdict(list)
    date_of = {m.game_id: m.date for m in season.games}
    for e in season.events:
        if e.team == team and e.role == "jungle" and e.timestamp < 180:
            by_date[date_of[e.game_id]].append(e.y > e.x)

    dates = sorted(by_date)
    assert len(dates) >= 2, "need multiple Seoul games to see a trend"

    def topside_frac(date: str) -> float:
        hits = by_date[date]
        return sum(hits) / len(hits)

    first, last = topside_frac(dates[0]), topside_frac(dates[-1])
    assert first > last + 0.2, f"expected downward drift, got first={first:.2f} last={last:.2f}"
