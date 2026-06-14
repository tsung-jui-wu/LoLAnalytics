"use client";

/**
 * TacticPanel: the analysis side panel. Hosts the charts and -- per CLAUDE.md / PROJECT_PLAN.md
 * "habit vs. reaction" -- carries the explicit caveat that these estimates are unconditional
 * habits, not detected intent. Do not remove the disclaimer.
 */

import ChartsPanel from "@/components/ChartsPanel";
import type { RegionsResponse, TrendResponse } from "@/types/position-event";

export default function TacticPanel({
  team,
  sampleSize,
  gamesInView,
  regions,
  trend,
  groupBy,
  onGroupBy,
}: {
  team: string;
  sampleSize: number;
  gamesInView: number;
  regions: RegionsResponse | null;
  trend: TrendResponse | null;
  groupBy: "week" | "patch";
  onGroupBy: (g: "week" | "patch") => void;
}) {
  return (
    <div className="flex w-full flex-col gap-4">
      <div className="flex items-baseline justify-between">
        <h2 className="text-lg font-semibold text-zinc-100">{team}</h2>
        <span className="text-xs text-zinc-500">
          {gamesInView} games · {sampleSize.toLocaleString()} samples
        </span>
      </div>

      <p className="rounded-md border border-amber-500/30 bg-amber-500/10 px-3 py-2 text-xs text-amber-200">
        Habitual tendency — not adjusted for game state. These are unconditional patterns across
        the selected games, not detected intent (no vision/game-state conditioning yet).
      </p>

      <ChartsPanel regions={regions} trend={trend} groupBy={groupBy} onGroupBy={onGroupBy} />
    </div>
  );
}
