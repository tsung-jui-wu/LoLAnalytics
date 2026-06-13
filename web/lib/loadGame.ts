/**
 * Data-shaping layer: fetch a game's JSON sidecar and index its events by second so the
 * scrubber can grab a snapshot in O(1).
 */

import type { GameData, GameEvent } from "@/types/position-event";

/** Fetch `web/public/data/<gameId>.json`. */
export async function loadGame(gameId: string): Promise<GameData> {
  const res = await fetch(`/data/${gameId}.json`, { cache: "force-cache" });
  if (!res.ok) {
    throw new Error(`Failed to load game "${gameId}": ${res.status} ${res.statusText}`);
  }
  return (await res.json()) as GameData;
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
