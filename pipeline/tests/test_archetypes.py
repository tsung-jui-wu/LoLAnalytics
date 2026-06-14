"""Tests for the champion archetype knowledge lookup."""

from __future__ import annotations

from ingest.teams import TEAMS
from knowledge.archetypes import CHAMPION_ARCHETYPES, CHAMPIONS_BY_ROLE, archetype
from transform.models import ROLES


def test_ten_champions_per_role():
    for role in ROLES:
        assert len(CHAMPIONS_BY_ROLE[role]) == 10, f"{role} pool wrong size"


def test_archetype_value_ranges():
    for a in CHAMPION_ARCHETYPES.values():
        assert 0.0 <= a.scaling <= 1.0
        assert 0.0 <= a.aggression <= 1.0
        assert a.side_pref in {"top", "bot", "neutral"}
        assert a.role in ROLES


def test_every_team_pool_champion_has_an_archetype():
    for team in TEAMS:
        for role in ROLES:
            for champ in team.pool[role]:
                assert champ in CHAMPION_ARCHETYPES, f"{champ} missing archetype"


def test_every_drafted_champion_has_an_archetype(season):
    for p in season.drafts:
        assert p.champion in CHAMPION_ARCHETYPES, f"{p.champion} drafted but has no archetype"


def test_unknown_champion_falls_back():
    fallback = archetype("Definitely Not A Champion")
    assert fallback.champion == "Unknown"
    assert 0.0 <= fallback.scaling <= 1.0
