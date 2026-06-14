"""Tests for the FastAPI serve layer (filtering, subsetting, trend reflects drift)."""

from __future__ import annotations


def test_teams_lists_all_ten_lck_orgs(api_client):
    teams = api_client.get("/teams").json()
    names = {t["name"] for t in teams}
    assert len(teams) == 10
    assert {"T1", "Gen.G", "DRX", "Hanwha Life Esports", "KT Rolster"} <= names
    for t in teams:
        assert t["games"] > 0
        assert t["firstDate"] <= t["lastDate"]


def test_games_filter_by_team_and_date_narrows(api_client):
    all_games = api_client.get("/games").json()
    t1 = api_client.get("/games", params={"team": "T1"}).json()
    assert 0 < len(t1) < len(all_games)
    for g in t1:
        assert "T1" in (g["team_blue"], g["team_red"])

    # A tight date window returns a strict subset of the team's games.
    windowed = api_client.get(
        "/games", params={"team": "T1", "start": "2026-05-01", "end": "2026-05-10"}
    ).json()
    assert len(windowed) <= len(t1)
    for g in windowed:
        assert "2026-05-01" <= g["date"] <= "2026-05-10"


def test_positions_returns_only_requested_team_subset(api_client):
    resp = api_client.get("/positions", params={"team": "T1", "role": "jungle"}).json()
    assert resp["count"] > 0
    assert resp["count"] == len(resp["points"])
    # Sanity: far fewer points than the entire store (subset, not everything).
    everything = api_client.get("/positions", params={"team": "T1"}).json()
    assert resp["count"] < everything["count"]
    for pt in resp["points"][:50]:
        assert 0.0 <= pt["x"] <= 1.0 and 0.0 <= pt["y"] <= 1.0


def test_positions_time_window_filters(api_client):
    early = api_client.get(
        "/positions",
        params={"team": "T1", "role": "jungle", "t_start": 0, "t_end": 180},
    ).json()
    full = api_client.get("/positions", params={"team": "T1", "role": "jungle"}).json()
    assert 0 < early["count"] < full["count"]


def test_game_events_shape(api_client):
    games = api_client.get("/games").json()
    gid = games[0]["game_id"]
    data = api_client.get(f"/games/{gid}/events").json()
    assert data["gameId"] == gid
    assert len(data["champions"]) == 10
    assert data["events"], "expected events"
    first = data["events"][0]
    assert set(first) == {"t", "champion", "team", "side", "role", "x", "y", "confidence"}


def test_game_detail_has_draft(api_client):
    games = api_client.get("/games").json()
    gid = games[0]["game_id"]
    detail = api_client.get(f"/games/{gid}").json()
    assert detail["meta"]["game_id"] == gid
    assert len(detail["draft"]) == 10


def test_regions_breakdown_sums_to_one(api_client):
    resp = api_client.get("/regions", params={"team": "T1", "role": "jungle"}).json()
    assert resp["sampleSize"] > 0
    assert abs(sum(resp["regions"].values()) - 1.0) < 1e-6


def test_trend_reflects_baked_drift(api_client):
    """DRX's early top-side jungle presence should trend downward across the weeks."""
    resp = api_client.get(
        "/trend",
        params={"team": "DRX", "metric": "jungle_topside_early", "group_by": "week"},
    ).json()
    points = resp["points"]
    assert len(points) >= 2
    # Buckets are week-Monday ISO dates, already sorted ascending.
    assert points[0]["value"] > points[-1]["value"] + 0.15


def test_trend_rejects_unknown_metric(api_client):
    resp = api_client.get("/trend", params={"team": "T1", "metric": "nonsense"})
    assert resp.status_code == 400
