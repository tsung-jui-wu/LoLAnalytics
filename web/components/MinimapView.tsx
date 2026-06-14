"use client";

/**
 * MinimapView: stacks the Rift base map with optional heatmap, trace, and live-dot layers as
 * absolutely-positioned canvases of equal size. The dashboard passes a density grid + trace
 * paths; the single-game scrubber passes a snapshot of live dots.
 */

import ChampionDots from "@/components/ChampionDots";
import HeatmapLayer from "@/components/HeatmapLayer";
import RiftBackground from "@/components/RiftBackground";
import TraceLayer from "@/components/TraceLayer";
import type { DensityGrid } from "@/lib/kde";
import type { TracePath } from "@/lib/traces";
import type { GameEvent } from "@/types/position-event";

interface MinimapViewProps {
  size?: number;
  grid?: DensityGrid | null;
  paths?: TracePath[] | null;
  maxT?: number;
  snapshot?: GameEvent[] | null;
  showHeatmap?: boolean;
  showTraces?: boolean;
}

export default function MinimapView({
  size = 620,
  grid = null,
  paths = null,
  maxT = 1,
  snapshot = null,
  showHeatmap = true,
  showTraces = true,
}: MinimapViewProps) {
  return (
    <div
      className="relative shrink-0 rounded-lg shadow-lg ring-1 ring-white/10"
      style={{ width: size, height: size }}
    >
      <RiftBackground size={size} />
      {showHeatmap && <HeatmapLayer grid={grid} size={size} />}
      {showTraces && <TraceLayer paths={paths} maxT={maxT} size={size} />}
      {snapshot && <ChampionDots snapshot={snapshot} size={size} />}
    </div>
  );
}
