"""CLI: generate a synthetic game and write both the canonical Parquet and the web JSON.

Run from the `pipeline/` directory:

    uv run python -m generate --game-id demo --seed 1

Outputs (paths are relative to the repo root, i.e. the parent of `pipeline/`):
    data/processed/<game_id>.parquet     canonical PositionEvent store
    web/public/data/<game_id>.json       sidecar consumed by the Next.js frontend
"""

from __future__ import annotations

import argparse
from pathlib import Path

from ingest.synthetic import generate_game
from store.parquet_writer import write_events
from store.web_export import write_web_json

# Repo root = parent of the pipeline package directory.
REPO_ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic LCK Tactics position data.")
    parser.add_argument("--game-id", default="demo", help="Identifier stamped on every event.")
    parser.add_argument("--seed", type=int, default=0, help="RNG seed for reproducibility.")
    parser.add_argument("--duration", type=int, default=1200, help="Game length in seconds.")
    args = parser.parse_args()

    events = generate_game(game_id=args.game_id, duration=args.duration, seed=args.seed)

    parquet_path = REPO_ROOT / "data" / "processed" / f"{args.game_id}.parquet"
    json_path = REPO_ROOT / "web" / "public" / "data" / f"{args.game_id}.json"

    write_events(events, parquet_path)
    write_web_json(events, args.game_id, json_path)

    print(f"Generated {len(events)} events for game '{args.game_id}' (seed={args.seed}).")
    print(f"  Parquet: {parquet_path}")
    print(f"  Web JSON: {json_path}")


if __name__ == "__main__":
    main()
