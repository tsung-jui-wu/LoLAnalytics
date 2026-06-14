/**
 * Typed fetchers for the FastAPI serve layer. The browser calls same-origin `/api/...`, which
 * Next.js rewrites to the FastAPI backend (see next.config.ts). All filtering happens
 * server-side -- these only ever receive the subset for the current view.
 */

import type {
  GameData,
  GameMeta,
  PositionsResponse,
  RegionsResponse,
  TeamSummary,
  TrendResponse,
} from "@/types/position-event";

const BASE = "/api";

async function getJSON<T>(path: string, params?: Record<string, string | number | undefined>): Promise<T> {
  const url = new URL(`${BASE}${path}`, window.location.origin);
  if (params) {
    for (const [k, v] of Object.entries(params)) {
      if (v !== undefined && v !== "") url.searchParams.set(k, String(v));
    }
  }
  const res = await fetch(url.toString());
  if (!res.ok) {
    throw new Error(`API ${path} failed: ${res.status} ${res.statusText}`);
  }
  return (await res.json()) as T;
}

export function fetchTeams(): Promise<TeamSummary[]> {
  return getJSON<TeamSummary[]>("/teams");
}

export function fetchGames(params: {
  team?: string;
  start?: string;
  end?: string;
}): Promise<GameMeta[]> {
  return getJSON<GameMeta[]>("/games", params);
}

export function fetchGameEvents(gameId: string): Promise<GameData> {
  return getJSON<GameData>(`/games/${encodeURIComponent(gameId)}/events`);
}

/** Filters for the position-subset endpoints (heatmap, traces, regions). */
export interface PositionQuery {
  team: string;
  start?: string;
  end?: string;
  role?: string;
  champion?: string;
  side?: string;
  t_start?: number;
  t_end?: number;
}

export function fetchPositions(q: PositionQuery): Promise<PositionsResponse> {
  return getJSON<PositionsResponse>("/positions", { ...q });
}

export function fetchRegions(q: PositionQuery): Promise<RegionsResponse> {
  return getJSON<RegionsResponse>("/regions", { ...q });
}

export function fetchTrend(params: {
  team: string;
  metric?: string;
  group_by?: "week" | "patch";
  start?: string;
  end?: string;
  role?: string;
}): Promise<TrendResponse> {
  return getJSON<TrendResponse>("/trend", params);
}
