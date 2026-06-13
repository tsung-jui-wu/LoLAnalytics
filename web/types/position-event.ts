/**
 * TypeScript mirror of the pipeline's canonical `PositionEvent` contract
 * (see `pipeline/transform/models.py`). Coordinates are normalized 0-1 in minimap space:
 * (0,0) = blue base (bottom-left), (1,1) = red base (top-right), y grows upward.
 *
 * Keep this in sync with the Python dataclass and the JSON sidecar emitted by
 * `pipeline/store/web_export.py`.
 */

export type Team = "blue" | "red";
export type Role = "top" | "jungle" | "mid" | "adc" | "support";

/** Canonical record, mirroring the Python `PositionEvent` field-for-field. */
export interface PositionEvent {
  gameId: string;
  timestamp: number;
  champion: string;
  team: Team;
  role: Role;
  x: number;
  y: number;
  confidence: number;
}

/** One row in the JSON sidecar's `events` array (compact; no per-row gameId). */
export interface GameEvent {
  t: number; // seconds since game start
  champion: string;
  team: Team;
  role: Role;
  x: number;
  y: number;
  confidence: number;
}

/** Roster entry in the sidecar's `champions` array. */
export interface ChampionMeta {
  champion: string;
  team: Team;
  role: Role;
}

/** Top-level shape of `web/public/data/<gameId>.json`. */
export interface GameData {
  gameId: string;
  durationSec: number;
  champions: ChampionMeta[];
  events: GameEvent[];
}
