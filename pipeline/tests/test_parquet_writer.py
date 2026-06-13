"""Round-trip tests for the Parquet store and the JSON sidecar exporter."""

from __future__ import annotations

import json

from ingest.synthetic import generate_game
from store.parquet_writer import COLUMNS, read_events_frame, write_events
from store.web_export import build_game_data, write_web_json


def test_parquet_round_trip_preserves_schema_and_rows(tmp_path):
    events = generate_game(game_id="rt", duration=60, seed=7)
    out = write_events(events, tmp_path / "rt.parquet")
    assert out.exists()

    frame = read_events_frame(out)
    assert list(frame.columns) == COLUMNS
    assert len(frame) == len(events)
    assert frame["x"].between(0.0, 1.0).all()
    assert frame["y"].between(0.0, 1.0).all()
    assert set(frame["champion"].unique()) == {e.champion for e in events}


def test_web_json_shape_and_sync_with_events(tmp_path):
    events = generate_game(game_id="demo", duration=90, seed=8)
    out = write_web_json(events, "demo", tmp_path / "demo.json")
    payload = json.loads(out.read_text("utf-8"))

    assert payload["gameId"] == "demo"
    assert payload["durationSec"] == 90.0
    assert len(payload["champions"]) == 10
    assert len(payload["events"]) == len(events)

    first = payload["events"][0]
    assert set(first.keys()) == {"t", "champion", "team", "role", "x", "y", "confidence"}
    # events must be sorted by timestamp
    times = [ev["t"] for ev in payload["events"]]
    assert times == sorted(times)


def test_build_game_data_roster_is_unique():
    events = generate_game(game_id="x", duration=30, seed=9)
    data = build_game_data(events, "x")
    roster = data["champions"]
    keys = {(c["champion"], c["team"], c["role"]) for c in roster}
    assert len(keys) == len(roster) == 10
