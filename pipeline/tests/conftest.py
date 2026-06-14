"""Shared pytest fixtures: one generated season and a TestClient over fresh Parquet fixtures."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest

from ingest.season import Season, generate_season


@pytest.fixture(scope="session")
def season() -> Season:
    """A lighter synthetic season (fewer weeks) generated once per session for fast tests.

    The drift still spans the whole window, so trend assertions hold; the CLI generates 6 weeks.
    """
    return generate_season(seed=0, num_weeks=2)


@pytest.fixture(scope="session")
def api_client(season: Season):
    """A FastAPI TestClient backed by the season written to a temporary data directory."""
    from fastapi.testclient import TestClient

    from serve import data as serve_data
    from serve.app import app
    from store.parquet_writer import write_drafts, write_events, write_games

    data_dir = Path(tempfile.mkdtemp(prefix="lck_test_data_"))
    write_events(season.events, data_dir / "positions.parquet")
    write_games(season.games, data_dir / "games.parquet")
    write_drafts(season.drafts, data_dir / "drafts.parquet")

    os.environ["LCK_DATA_DIR"] = str(data_dir)
    serve_data.reset_cache()

    return TestClient(app)
