"""Round-trip tests for the Parquet stores (positions, games, drafts)."""

from __future__ import annotations

from store.parquet_writer import (
    DRAFT_COLUMNS,
    GAME_COLUMNS,
    POSITION_COLUMNS,
    read_events_frame,
    write_drafts,
    write_events,
    write_games,
)


def test_positions_round_trip_preserves_schema_and_rows(season, tmp_path):
    out = write_events(season.events, tmp_path / "positions.parquet")
    frame = read_events_frame(out)
    assert list(frame.columns) == POSITION_COLUMNS
    assert len(frame) == len(season.events)
    assert frame["x"].between(0.0, 1.0).all()
    assert frame["y"].between(0.0, 1.0).all()
    assert set(frame["side"].unique()) <= {"blue", "red"}


def test_games_round_trip(season, tmp_path):
    out = write_games(season.games, tmp_path / "games.parquet")
    frame = read_events_frame(out)
    assert list(frame.columns) == GAME_COLUMNS
    assert len(frame) == len(season.games)
    # game_id is unique per game.
    assert frame["game_id"].is_unique


def test_drafts_round_trip(season, tmp_path):
    out = write_drafts(season.drafts, tmp_path / "drafts.parquet")
    frame = read_events_frame(out)
    assert list(frame.columns) == DRAFT_COLUMNS
    assert len(frame) == len(season.drafts)
    assert frame["pick_order"].between(1, 10).all()
