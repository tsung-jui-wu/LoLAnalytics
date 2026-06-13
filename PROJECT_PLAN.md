# LCK Tactics — Project Plan

A build plan for an analytics tool that extracts player positions from LCK minimap footage
and visualizes movement patterns to detect team tactics.

Build the phases **in order**. Each phase produces something runnable. Phase 0 deliberately
unblocks the frontend and analysis work before the hard CV problem is solved.

---

## Goals

- Turn LCK match footage into structured `(timestamp, champion, x, y)` position data.
- Visualize that data as heatmaps, movement traces, and timeline scrubs over a Rift map.
- Automatically flag recurring tactical patterns: jungle pathing, mid roams, vision setups,
  pre-objective grouping, and recall timing.

## Non-goals (for v1)

- Real-time / live-match analysis (batch VOD processing only).
- Full champion-pool coverage on day one (start with the most-played LCK champions).
- Betting / win-prediction modeling.

---

## Architecture at a glance

```
VOD ──► [ingest] ──► frames ──► [detect] ──► raw detections
                                                  │
                                                  ▼
                                 [transform] normalize + smooth + role-assign
                                                  │
                                                  ▼
                                    PositionEvent store (Parquet/SQLite → DynamoDB)
                                          │                    │
                                          ▼                    ▼
                                   [analyze]            [serve] FastAPI
                                tactic detectors              │
                                                              ▼
                                                    Next.js frontend (viz)
```

The `PositionEvent` record (defined in `CLAUDE.md`) is the contract between every stage.
Ingestion sits behind an interface so a structured data feed could later replace the CV stage
without touching anything downstream.

---

## Phase 0 — Synthetic data + frontend scaffold (no ML required)

**Why first:** lets you build and validate the entire visualization and analysis stack before
the detector works. De-risks the whole project.

Tasks:
1. Write a synthetic data generator that emits realistic `PositionEvent` streams for a fake
   game — 10 champions, plausible lane assignments, jungle pathing, a couple of roams, and a
   teamfight. Output Parquet to `data/processed/`.
2. Scaffold the Next.js app. Add a `MinimapCanvas` component rendering a Summoner's Rift
   background with normalized 0–1 coordinate mapping.
3. Build a time-scrubber: a slider that moves through game time and plots all 10 champion
   positions at that timestamp.
4. Mirror `PositionEvent` as a TypeScript type in `web/types/`.

**Done when:** you can scrub through a synthetic game and watch champions move on the map.

---

## Phase 1 — Visualization layers

Build on the synthetic data.

Tasks:
1. **Heatmap layer** — kernel-density overlay of where a selected champion/role spent time.
   Filterable by champion, team, and time window (e.g. 0–10 min).
2. **Trace layer** — draw movement paths as lines; color by time so you can read direction.
3. **Filters & controls** — game phase (early/mid/late), single player isolation, team toggle.
4. **Charts panel** — Recharts: distance traveled over time, time-in-region breakdown (jungle
   quadrants, lanes, river).

**Done when:** the synthetic jungle path is visually obvious as a heatmap + trace.

---

## Phase 2 — CV ingestion pipeline (the hard part)

Now make it real.

Tasks:
1. **Frame extraction** (`ingest/`) — pull frames from a VOD at 1 fps with OpenCV/ffmpeg.
   Detect and crop the minimap region (fixed broadcast position, but make the crop box
   configurable per source).
2. **Detector** (`detect/`) — start with existing DeepLeague/DeeperLeague YOLO weights to get
   bounding boxes + champion labels. Wrap it behind a `Detector` interface.
3. **Evaluate** on a handful of hand-labeled LCK frames. Measure precision/recall per champion.
   Expect gaps on newer champions.
4. **Transform** (`transform/`) — convert detection pixel coords → normalized 0–1; temporal
   smoothing (e.g. Kalman or simple moving average) to fix flicker; assign roles from
   draft/lane heuristics.
5. Write real `PositionEvent` Parquet. Point the existing frontend at it. **No frontend changes
   should be needed** — that's the payoff of the shared contract.

**Done when:** a real LCK VOD produces a position track you can view in the Phase 1 UI.

---

## Phase 3 — Detector improvement

Only if Phase 2 accuracy is too low (it probably will be for current champions).

Tasks:
1. Build a labeling loop — auto-generate synthetic minimap crops (DeeperLeague's approach) by
   compositing champion icons onto map backgrounds with augmentation (rotation, occlusion,
   ping overlays, fog).
2. Fine-tune YOLO on the augmented set + your hand-labeled LCK frames.
3. Re-evaluate; target solid recall on the current LCK champion pool.

**Done when:** detection holds up across a full current-meta game.

---

## Phase 4 — Tactic detection

The actual research payoff. All of this reads `PositionEvent` data.

Tasks:
1. **Jungle pathing** — extract the jungler's first 3 minutes; classify clear order and
   identify invade vs. full-clear vs. gank-priority starts.
2. **Mid roams** — detect when mid leaves lane, direction, and timing relative to wave state.
3. **Vision / grouping** — cluster team positions (DBSCAN) to find grouping events before
   objectives (dragon/baron spawn windows).
4. **Recall timing** — detect base returns and correlate with objective/tower pressure.
5. **Pattern mining across games** — aggregate per-player tendencies over many VODs. This is
   where "detect tactics" becomes "scout this team's habits."
6. Surface all of it in a `TacticPanel` in the frontend with annotations on the timeline.

**Done when:** for a given team you can answer "where does their jungler start, and when does
mid roam?" from data.

---

## Phase 5 — Productionize (optional, AWS)

- Move inference to Lambda (containerized, ECR) triggered by S3 VOD uploads.
- DynamoDB single-table store for `PositionEvent` (partition by `game_id`, sort by `timestamp`).
- S3 for raw frames + processed Parquet.
- FastAPI serving layer behind API Gateway; frontend deploys to Vercel/Amplify.

---

## Data sources reference

| Source | What it gives | Access | Notes |
|---|---|---|---|
| GRID / Riot Esports Data | Structured live positional feed | Application required | LCK is **media-use only**; LCS/LEC/Worlds open to data customers |
| PandaScore API | CV-derived positions as a service | Free tier + paid | Fastest if you want clean data without building CV |
| DeepLeague | Open-source CV model + 100K labeled images | Free / GitHub | Champion pool biased to 2017–18 |
| DeeperLeague | Improved CV, auto-generated training data | Free / GitHub | Better generalization approach |
| LCK VODs (YouTube/Twitch) | Raw footage | Public | Your CV input; check terms for redistribution |

**Strategy:** build the CV-from-VOD path (independent, no gatekept access), but keep ingestion
behind an interface so a structured feed (GRID/PandaScore) can be swapped in later for the same
`PositionEvent` output.

---

## Suggested first Claude Code prompts

Once imported, drive the build with prompts like:

1. *"Read CLAUDE.md and PROJECT_PLAN.md. Implement Phase 0: the synthetic PositionEvent
   generator in `pipeline/` and the Next.js scaffold with MinimapCanvas and a time scrubber."*
2. *"Implement the Phase 1 heatmap layer using a kernel-density estimate over the synthetic
   data, filterable by champion and time window."*
3. *"Set up the Phase 2 ingest module: ffmpeg frame extraction at 1fps and a configurable
   minimap crop, with a Detector interface stub."*

Build one phase per session; verify it runs before moving on.

---

## Open questions to decide early

- **Map background:** use a generic Rift render, not a copyrighted broadcast asset.
- **Champion icon source:** Data Dragon (Riot's official asset CDN) for clean icon templates.
- **Storage v1:** Parquet + SQLite is enough until you have many games; defer DynamoDB to Phase 5.
- **Smoothing aggressiveness:** too much smoothing hides real fast movements (flashes, recalls).
  Tune against ground-truth clips.
