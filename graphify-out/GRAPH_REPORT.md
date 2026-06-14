# Graph Report - .  (2026-06-13)

## Corpus Check
- Corpus is ~15,387 words - fits in a single context window. You may not need a graph.

## Summary
- 403 nodes · 669 edges · 34 communities (21 shown, 13 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 70 edges (avg confidence: 0.52)
- Token cost: 29,194 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Dashboard Page & Data Types|Dashboard Page & Data Types]]
- [[_COMMUNITY_Synthetic Movement Simulation|Synthetic Movement Simulation]]
- [[_COMMUNITY_Parquet Writer & Generation|Parquet Writer & Generation]]
- [[_COMMUNITY_FastAPI Serve & Metrics|FastAPI Serve & Metrics]]
- [[_COMMUNITY_Map Rendering & Heatmaps|Map Rendering & Heatmaps]]
- [[_COMMUNITY_Web Package Dependencies|Web Package Dependencies]]
- [[_COMMUNITY_Draft Ingest & Rosters|Draft Ingest & Rosters]]
- [[_COMMUNITY_Serve Data Loading Layer|Serve Data Loading Layer]]
- [[_COMMUNITY_TypeScript Config|TypeScript Config]]
- [[_COMMUNITY_Region Classification|Region Classification]]
- [[_COMMUNITY_Champion Archetypes|Champion Archetypes]]
- [[_COMMUNITY_Season Schedule Builder|Season Schedule Builder]]
- [[_COMMUNITY_Serve API Tests|Serve API Tests]]
- [[_COMMUNITY_Synthetic Data Tests|Synthetic Data Tests]]
- [[_COMMUNITY_Season Generation|Season Generation]]
- [[_COMMUNITY_Draft Logic Tests|Draft Logic Tests]]
- [[_COMMUNITY_App Layout & Fonts|App Layout & Fonts]]
- [[_COMMUNITY_Next.js Boilerplate Docs|Next.js Boilerplate Docs]]
- [[_COMMUNITY_Time Scrubber Control|Time Scrubber Control]]
- [[_COMMUNITY_Analyze Package Init|Analyze Package Init]]
- [[_COMMUNITY_Ingest Package Init|Ingest Package Init]]
- [[_COMMUNITY_Knowledge Package Init|Knowledge Package Init]]
- [[_COMMUNITY_Serve Package Init|Serve Package Init]]
- [[_COMMUNITY_Store Package Init|Store Package Init]]
- [[_COMMUNITY_Transform Package Init|Transform Package Init]]
- [[_COMMUNITY_GameMeta Serialization|GameMeta Serialization]]
- [[_COMMUNITY_ESLint Config|ESLint Config]]
- [[_COMMUNITY_Next.js Config|Next.js Config]]
- [[_COMMUNITY_PostCSS Config|PostCSS Config]]
- [[_COMMUNITY_File Icon Asset|File Icon Asset]]
- [[_COMMUNITY_Globe Icon Asset|Globe Icon Asset]]
- [[_COMMUNITY_Window Icon Asset|Window Icon Asset]]

## God Nodes (most connected - your core abstractions)
1. `GameMeta` - 22 edges
2. `compilerOptions` - 16 edges
3. `PositionEvent` - 15 edges
4. `DraftPick` - 14 edges
5. `Team` - 13 edges
6. `_Segment` - 12 edges
7. `classify()` - 10 edges
8. `generate_season()` - 10 edges
9. `_build_scripts()` - 9 edges
10. `_simulate_champion()` - 9 edges

## Surprising Connections (you probably didn't know these)
- `Web README (Next.js bootstrap docs)` --conceptually_related_to--> `Next.js wordmark logo (next.svg)`  [INFERRED]
  web/README.md → web/public/next.svg
- `_SeriesSpec` --uses--> `GameMeta`  [INFERRED]
  pipeline/ingest/schedule.py → pipeline/transform/models.py
- `GameMeta` --uses--> `GameMeta`  [INFERRED]
  pipeline/ingest/schedule.py → pipeline/transform/models.py
- `Season` --uses--> `DraftPick`  [INFERRED]
  pipeline/ingest/season.py → pipeline/transform/models.py
- `Season` --uses--> `GameMeta`  [INFERRED]
  pipeline/ingest/season.py → pipeline/transform/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Next.js boilerplate public icon assets** — public_file_icon, public_globe_icon, public_window_icon, public_next_logo, public_vercel_logo [INFERRED 0.75]

## Communities (34 total, 13 thin omitted)

### Community 0 - "Dashboard Page & Data Types"
Cohesion: 0.06
Nodes (42): METRIC_LABEL, REGION_LABEL, FilterControlsProps, PHASE_LABEL, PHASE_OPTS, ROLE_OPTS, SIDE_OPTS, MinimapView() (+34 more)

### Community 1 - "Synthetic Movement Simulation"
Cohesion: 0.11
Nodes (33): ChampionArchetype, _blended_jungle_path(), _build_scripts(), generate_game(), _lerp(), _mid_roam_segments(), Synthetic PositionEvent generator (Phase 0/1 stand-in for the CV ingestion stage, Mid roams whose count/earliness scale with team roam rate and champion aggressio (+25 more)

### Community 2 - "Parquet Writer & Generation"
Cohesion: 0.11
Nodes (32): main(), CLI: generate the full synthetic season and write the three canonical Parquet st, DataFrame, DraftPick, GameMeta, Path, drafts_to_frame(), events_to_frame() (+24 more)

### Community 3 - "FastAPI Serve & Metrics"
Cohesion: 0.09
Nodes (27): DataFrame, Series, game_detail(), game_events(), games(), positions(), FastAPI app: team + date-scoped queries feeding the Next.js scouting frontend., Filtered position points aggregated across the selected games (heatmap + traces) (+19 more)

### Community 4 - "Map Rendering & Heatmaps"
Cohesion: 0.14
Nodes (22): ChampionDots(), drawChampion(), fillRing(), HeatmapLayer(), LEVELS, MinimapViewProps, drawBase(), drawRift() (+14 more)

### Community 5 - "Web Package Dependencies"
Cohesion: 0.07
Nodes (26): dependencies, d3-contour, d3-scale-chromatic, next, react, react-dom, recharts, devDependencies (+18 more)

### Community 6 - "Draft Ingest & Rosters"
Cohesion: 0.18
Nodes (19): GameRoster, build_drafts(), _draft_game(), _pick_champion(), First comfort-pool champion for `role` not locked by fearless or already taken t, Draft one game, mutating the series-level `used` set for Hard Fearless., Generate fearless-respecting drafts for the whole season.      Returns all `Draf, A scouting subject: an org name, per-role comfort pool, and habitual tendency. (+11 more)

### Community 7 - "Serve Data Loading Layer"
Cohesion: 0.16
Nodes (19): DataFrame, Path, data_dir(), _eligible_game_ids(), Frames, games_for(), get_frames(), list_teams() (+11 more)

### Community 8 - "TypeScript Config"
Cohesion: 0.10
Nodes (19): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+11 more)

### Community 9 - "Region Classification"
Cohesion: 0.18
Nodes (16): classify(), _dist(), _dist_to_polyline(), _point_to_segment(), Map-region classification in normalized minimap space.  Splits the Rift into int, Shortest distance from point (px,py) to segment (ax,ay)-(bx,by)., Classify a normalized minimap point into exactly one region in REGIONS.      Pri, Fraction of points falling in each region. Returns all REGIONS keys (0.0 if empt (+8 more)

### Community 10 - "Champion Archetypes"
Cohesion: 0.15
Nodes (8): Hard Fearless draft generation.  For each Bo3/Bo5 series, a champion picked in a, _pool(), Fake scouting subjects: organizations with comfort pools and habitual tendencies, Build a per-role comfort pool by rotating each role's champion list by `offset`., Champion archetype knowledge lookup.  A small, hand-seeded prior describing the, Tests for the champion archetype knowledge lookup., test_unknown_champion_falls_back(), Canonical data model shared by every pipeline stage.  `PositionEvent` is THE con

### Community 11 - "Season Schedule Builder"
Cohesion: 0.19
Nodes (12): build_schedule(), _distribute_wins(), _patch_for_week(), Season schedule: ~25 synthetic games grouped into Bo3/Bo5 series over a ~6-week, Position a game's date within the season window as a fraction in [0, 1].      Us, Authored skeleton for one series; realized into per-game GameMeta below., One patch every two weeks: 26.12 (wk0-1), 26.13 (wk2-3), 26.14 (wk4-5)., Per-game winners: `winner` clinches on the final game; losses fill earlier games (+4 more)

### Community 12 - "Serve API Tests"
Cohesion: 0.17
Nodes (3): Tests for the FastAPI serve layer (filtering, subsetting, trend reflects drift)., Seoul's early top-side jungle presence should trend downward across the weeks., test_trend_reflects_baked_drift()

### Community 13 - "Synthetic Data Tests"
Cohesion: 0.25
Nodes (3): Tests for the synthetic season generator (multi-game, archetype/tendency driven), Seoul Sentinels' jungler should invade top-side early at season start, less so b, test_jungle_topside_drift_is_present()

### Community 14 - "Season Generation"
Cohesion: 0.33
Nodes (6): generate_season(), Season orchestrator: build the whole synthetic dataset (events + meta + drafts)., The complete synthetic season: position events, game metadata, and draft picks., Generate the full synthetic season as (events, games, drafts)., Season, test_deterministic_with_seed()

### Community 15 - "Draft Logic Tests"
Cohesion: 0.29
Nodes (3): Tests for fearless draft generation., A champion used in any game of a series must not reappear later in that series., test_hard_fearless_no_reuse_within_a_series()

### Community 16 - "App Layout & Fonts"
Cohesion: 0.40
Nodes (3): geistMono, geistSans, metadata

### Community 17 - "Next.js Boilerplate Docs"
Cohesion: 0.40
Nodes (5): Next.js wordmark logo (next.svg), Vercel triangle logo (vercel.svg), Web README (Next.js bootstrap docs), create-next-app bootstrap, Next.js dev server (npm run dev)

### Community 18 - "Time Scrubber Control"
Cohesion: 0.67
Nodes (3): formatTime(), TimeScrubber(), TimeScrubberProps

## Knowledge Gaps
- **67 isolated node(s):** `geistSans`, `geistMono`, `metadata`, `REGION_LABEL`, `METRIC_LABEL` (+62 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GameMeta` connect `Draft Ingest & Rosters` to `Synthetic Movement Simulation`, `Parquet Writer & Generation`, `Champion Archetypes`, `Season Schedule Builder`, `Season Generation`, `GameMeta Serialization`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Why does `PositionEvent` connect `Synthetic Movement Simulation` to `Parquet Writer & Generation`, `Champion Archetypes`, `Season Generation`, `Draft Ingest & Rosters`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **Why does `DraftPick` connect `Draft Ingest & Rosters` to `Parquet Writer & Generation`, `Champion Archetypes`, `Season Generation`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `GameMeta` (e.g. with `ChampionArchetype` and `GameRoster`) actually correct?**
  _`GameMeta` has 19 INFERRED edges - model-reasoned connections that need verification._
- **Are the 12 inferred relationships involving `PositionEvent` (e.g. with `ChampionArchetype` and `Season`) actually correct?**
  _`PositionEvent` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Are the 11 inferred relationships involving `DraftPick` (e.g. with `GameRoster` and `Season`) actually correct?**
  _`DraftPick` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Are the 11 inferred relationships involving `Team` (e.g. with `ChampionArchetype` and `GameRoster`) actually correct?**
  _`Team` has 11 INFERRED edges - model-reasoned connections that need verification._