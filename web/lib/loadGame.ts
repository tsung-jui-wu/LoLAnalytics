/**
 * Data-shaping for the single-game scrubber: fetch a game's events from the API and index them
 * by second so the scrubber can grab a snapshot in O(1).
 */

import { fetchGameEvents } from "@/lib/api";
import type { GameData, GameEvent } from "@/types/position-event";

/** Fetch one game's events via the serve layer (`GET /api/games/{id}/events`). */
export function loadGame(gameId: string): Promise<GameData> {
  return fetchGameEvents(gameId);
}

/**
 * Bucket events into one array per integer second (index = second). The generator samples at
 * 1/second, so each bucket holds the 10 champion positions for that timestamp.
 */
export function indexBySecond(data: GameData): GameEvent[][] {
  const frames: GameEvent[][] = Array.from(
    { length: Math.round(data.durationSec) + 1 },
    () => [],
  );
  for (const e of data.events) {
    const s = Math.round(e.t);
    if (s >= 0 && s < frames.length) {
      frames[s].push(e);
    }
  }
  return frames;
}
