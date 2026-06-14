/**
 * Data-shaping for the trace layer: group the flat position subset into per-game ordered paths.
 */

import type { PositionPoint } from "@/types/position-event";

export interface TracePath {
  gameId: string;
  points: { x: number; y: number; t: number }[];
}

/** Group points by game and sort each game's points by time into a movement path. */
export function buildPaths(points: PositionPoint[]): TracePath[] {
  const byGame = new Map<string, PositionPoint[]>();
  for (const p of points) {
    const arr = byGame.get(p.gameId);
    if (arr) arr.push(p);
    else byGame.set(p.gameId, [p]);
  }
  const paths: TracePath[] = [];
  for (const [gameId, pts] of byGame) {
    pts.sort((a, b) => a.t - b.t);
    paths.push({ gameId, points: pts.map(({ x, y, t }) => ({ x, y, t })) });
  }
  return paths;
}

/** Largest timestamp across the subset (for normalizing time-based coloring). */
export function maxTime(points: PositionPoint[]): number {
  let m = 0;
  for (const p of points) if (p.t > m) m = p.t;
  return m || 1;
}
