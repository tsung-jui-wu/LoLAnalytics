"""Tests for the synthetic PositionEvent generator."""

from __future__ import annotations

import itertools

from ingest.synthetic import generate_game
from transform.models import ROLES, TEAMS


def test_coordinates_normalized():
    events = generate_game(game_id="t", duration=300, seed=1)
    assert events, "generator produced no events"
    for e in events:
        assert 0.0 <= e.x <= 1.0, f"x out of range: {e.x}"
        assert 0.0 <= e.y <= 1.0, f"y out of range: {e.y}"


def test_confidence_in_range():
    events = generate_game(game_id="t", duration=120, seed=2)
    for e in events:
        assert 0.0 <= e.confidence <= 1.0


def test_exactly_ten_champions_with_full_roles_per_team():
    events = generate_game(game_id="t", duration=60, seed=3)

    champions = {e.champion for e in events}
    assert len(champions) == 10

    for team in TEAMS:
        roles = {e.role for e in events if e.team == team}
        assert roles == set(ROLES), f"team {team} missing roles: {set(ROLES) - roles}"


def test_one_sample_per_second_per_champion():
    duration = 100
    events = generate_game(game_id="t", duration=duration, seed=4)
    # 10 champions x (duration + 1) inclusive samples.
    assert len(events) == 10 * (duration + 1)


def test_timestamps_monotonic_per_champion():
    events = generate_game(game_id="t", duration=200, seed=5)
    key = lambda e: (e.team, e.role)  # noqa: E731
    for _, group in itertools.groupby(sorted(events, key=key), key=key):
        timestamps = [e.timestamp for e in group]
        assert timestamps == sorted(timestamps)


def test_deterministic_with_seed():
    a = generate_game(game_id="t", duration=80, seed=42)
    b = generate_game(game_id="t", duration=80, seed=42)
    assert [(e.x, e.y, e.confidence) for e in a] == [(e.x, e.y, e.confidence) for e in b]
