/**
 * TypeScript mirrors of the pipeline's canonical contracts (see `pipeline/transform/models.py`)
 * and the FastAPI serve-layer response shapes (see `pipeline/serve/app.py`).
 *
 * Coordinates are normalized 0-1 in minimap space: (0,0) = blue base (bottom-left),
 * (1,1) = red base (top-right), y grows upward. `team` is the organization we scout; `side`
 * is which half of the map that org played that game. Keep this in sync with the Python
 * dataclasses and the API JSON.
 */

export type Side = "blue" | "red";
export type Role = "top" | "jungle" | "mid" | "adc" | "support";

export const ROLES: Role[] = ["top", "jungle", "mid", "adc", "support"];

/** Canonical position record, mirroring the Python `PositionEvent`. */
export interface PositionEvent {
  gameId: string;
  timestamp: number;
  champion: string;
  team: string; // organization (who we scout)
  side: Side; // map half this game
  role: Role;
  x: number;
  y: number;
  confidence: number;
}

/** Per-game context, mirroring the Python `GameMeta`. */
export interface GameMeta {
  game_id: string;
  series_id: string;
  game_in_series: number;
  best_of: number;
  date: string; // ISO YYYY-MM-DD
  patch: string;
  split: string;
  team_blue: string;
  team_red: string;
  first_pick: string;
  winner: string;
  duration: number;
}

/** One draft pick, mirroring the Python `DraftPick`. */
export interface DraftPick {
  game_id: string;
  team: string;
  side: Side;
  role: Role;
  champion: string;
  pick_order: number;
}

/** Team summary from `GET /teams`. */
export interface TeamSummary {
  name: string;
  games: number;
  firstDate: string;
  lastDate: string;
}

/** One row in the single-game scrubber payload's `events` array (`GET /games/{id}/events`). */
export interface GameEvent {
  t: number; // seconds since game start
  champion: string;
  team: string;
  side: Side;
  role: Role;
  x: number;
  y: number;
  confidence: number;
}

/** Roster entry for the scrubber payload. */
export interface ChampionMeta {
  champion: string;
  team: string;
  side: Side;
  role: Role;
}

/** Payload of `GET /games/{id}/events` (single-game scrubber data). */
export interface GameData {
  gameId: string;
  durationSec: number;
  champions: ChampionMeta[];
  events: GameEvent[];
}

/** A single position point from `GET /positions` (heatmap + traces). */
export interface PositionPoint {
  x: number;
  y: number;
  t: number;
  gameId: string;
  champion: string;
}

/** Payload of `GET /positions`. */
export interface PositionsResponse {
  team: string;
  count: number;
  games: number;
  points: PositionPoint[];
}

/** Payload of `GET /regions` (time-in-region breakdown). */
export interface RegionsResponse {
  team: string;
  sampleSize: number;
  regions: Record<string, number>;
}

/** One point in a `GET /trend` series. */
export interface TrendPoint {
  bucket: string;
  value: number;
  samples: number;
  games: number;
}

/** Payload of `GET /trend`. */
export interface TrendResponse {
  team: string;
  metric: string;
  groupBy: "week" | "patch";
  role: string;
  points: TrendPoint[];
}
