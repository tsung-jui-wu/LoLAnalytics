/**
 * Shared filter model for the scouting dashboard, plus the game-phase -> time-window mapping.
 * These tendency views are UNCONDITIONAL (no game state); the UI labels them as habitual.
 */

import type { Role, Side } from "@/types/position-event";

export type RoleFilter = Role | "all";
export type SideFilter = Side | "all";
export type Phase = "all" | "early" | "mid" | "late";

export interface DashboardFilters {
  role: RoleFilter;
  side: SideFilter;
  phase: Phase;
  champion: string | "all";
}

export const DEFAULT_FILTERS: DashboardFilters = {
  role: "jungle", // jungle pathing is the headline scouting view
  side: "all",
  phase: "all",
  champion: "all",
};

/** Intra-game time window (seconds) for a game phase; undefined bounds mean open-ended. */
export function phaseWindow(phase: Phase): { t_start?: number; t_end?: number } {
  switch (phase) {
    case "early":
      return { t_start: 0, t_end: 600 }; // 0-10 min
    case "mid":
      return { t_start: 600, t_end: 1200 }; // 10-20 min
    case "late":
      return { t_start: 1200 }; // 20+ min
    default:
      return {};
  }
}
