"""CLI: generate the full synthetic season and write the three canonical Parquet stores.

Run from the `pipeline/` directory:

    uv run python -m generate --seed 0

Outputs (paths relative to the repo root, i.e. the parent of `pipeline/`):
    data/processed/positions.parquet   all PositionEvent rows (every game)
    data/processed/games.parquet       one GameMeta row per game
    data/processed/drafts.parquet      one DraftPick row per pick

The Next.js frontend no longer reads a static JSON sidecar -- it queries the FastAPI serve
layer (pipeline/serve), which reads these Parquet files.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from ingest.season import generate_season
from store.parquet_writer import write_drafts, write_events, write_games

# Repo root = parent of the pipeline package directory.
REPO_ROOT = Path(__file__).resolve().parent.parent
PROCESSED = REPO_ROOT / "data" / "processed"


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic LCK Tactics season data.")
    parser.add_argument("--seed", type=int, default=0, help="Base RNG seed for reproducibility.")
    args = parser.parse_args()

    season = generate_season(seed=args.seed)

    positions_path = write_events(season.events, PROCESSED / "positions.parquet")
    games_path = write_games(season.games, PROCESSED / "games.parquet")
    drafts_path = write_drafts(season.drafts, PROCESSED / "drafts.parquet")

    print(
        f"Generated season: {len(season.games)} games, {len(season.events)} position events, "
        f"{len(season.drafts)} draft picks (seed={args.seed})."
    )
    print(f"  Positions: {positions_path}")
    print(f"  Games:     {games_path}")
    print(f"  Drafts:    {drafts_path}")


if __name__ == "__main__":
    main()
