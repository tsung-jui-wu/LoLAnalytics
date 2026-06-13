# CLAUDE.md

> Project context for Claude Code. Read this before working on any task in this repo.

## What this project is

**LCK Tactics** is an analytics tool that extracts player positions from League of
Legends esports (LCK-focused) minimap footage, then visualizes movement patterns to
surface team tactics — jungle pathing, mid roams, vision control, pre-teamfight
positioning, and recall timing.

There are two halves:

1. **`pipeline/`** — Python. Ingests VODs (or a structured data feed), extracts per-frame
   `(timestamp, champion, x, y)` records, and writes them to a normalized event store.
2. **`web/`** — Next.js + TypeScript frontend. Reads the event store and renders interactive
   heatmaps, movement traces, and a tactic-detection dashboard over a Summoner's Rift map.

## Tech stack (do not swap without asking)

- **Pipeline:** Python 3.11, OpenCV, PyTorch (Ultralytics YOLO), NumPy, Pandas, FastAPI (serving layer)
- **ML model:** YOLO-based champion-icon detector on minimap crops; clustering via scikit-learn (DBSCAN / KMeans)
- **Frontend:** Next.js (App Router), TypeScript, Tailwind, D3.js (or visx) for the map overlays, Recharts for charts
- **Storage:** Start with Parquet/SQLite locally. Production target: DynamoDB single-table + S3 for raw frames (matches existing T&T patterns)
- **Infra (later):** AWS Lambda for inference jobs, S3 for VOD/frame storage

## Data model (the spine of the project)

Every downstream feature reads from one canonical record type:

```python
@dataclass
class PositionEvent:
    game_id: str        # unique match identifier
    timestamp: float    # seconds since game start
    champion: str       # e.g. "Lee Sin"
    team: str           # "blue" | "red"
    role: str           # "top" | "jungle" | "mid" | "adc" | "support"
    x: float            # normalized 0.0-1.0, minimap space
    y: float            # normalized 0.0-1.0, minimap space
    confidence: float   # detector confidence 0.0-1.0
```

Normalize ALL coordinates to 0.0–1.0 in minimap space at ingestion. The frontend assumes
this. Never leak raw pixel coordinates past the pipeline boundary.

## Repo layout

```
lck-tactics/
├── CLAUDE.md                 # you are here
├── PROJECT_PLAN.md           # full phased build plan — consult for scope/sequencing
├── pipeline/
│   ├── ingest/               # VOD frame extraction, minimap cropping
│   ├── detect/               # YOLO model, inference, champion classification
│   ├── transform/            # pixel → normalized coords, smoothing, role assignment
│   ├── store/                # Parquet/SQLite writers; DynamoDB adapter later
│   ├── analyze/              # tactic detectors (jungle path, roams, clustering)
│   ├── serve/                # FastAPI endpoints feeding the frontend
│   └── tests/
├── web/
│   ├── app/                  # Next.js routes
│   ├── components/           # MinimapCanvas, HeatmapLayer, TraceLayer, TacticPanel
│   ├── lib/                  # data fetching, coordinate helpers
│   └── types/                # mirror PositionEvent in TS
└── data/
    ├── raw/                  # VODs / source frames (gitignored)
    ├── interim/              # extracted frames, detections
    └── processed/            # final PositionEvent parquet files
```

## Conventions

- **Commits:** Conventional Commits (`feat:`, `fix:`, `refactor:`, `chore:`, `docs:`). There's
  a git-commit skill available — use it.
- **Python:** type hints everywhere, `ruff` for lint/format, `pytest` for tests. Keep the
  detector swappable behind an interface — we may move from DeepLeague weights to a custom YOLO.
- **TS/React:** functional components, no class components. Keep map rendering logic in
  `components/` and data shaping in `lib/`.
- **Coordinates:** normalized 0–1 only past the pipeline. Document the minimap crop box used.

## Important constraints & gotchas

- **LCK data is restricted.** Official structured positional feeds (via GRID) are "media use
  only" for LCK. The CV-from-VOD path is the realistic route for an independent project. Build
  the pipeline so a clean structured feed could later be dropped in *instead of* the CV stage
  (same `PositionEvent` output) — keep ingestion behind an interface.
- **Detector generalization:** off-the-shelf DeepLeague weights are biased toward 2017–2018
  champion pools and miss newer champions. Plan to fine-tune or augment training data.
- **Frame rate:** 1 detection/second is plenty for tactical analysis. Don't process every frame.
- **Start with simulated data.** Phase 0 generates synthetic `PositionEvent` data so the
  frontend and analysis layers can be built and tested before the CV pipeline is reliable.

## Where to start

Read `PROJECT_PLAN.md`. Build phases in order. Phase 0 (synthetic data + frontend scaffold)
unblocks everything else and needs no working detector.
