"use client";

/**
 * FilterControls: role isolation, side toggle, game-phase window, champion filter, and layer
 * toggles. All operate on the already-fetched subset; the page re-queries when role/side/phase
 * change (server-side) and filters by champion client-side.
 */

import type { DashboardFilters, Phase, RoleFilter, SideFilter } from "@/lib/filters";
import { ROLES } from "@/types/position-event";

interface FilterControlsProps {
  filters: DashboardFilters;
  championOptions: string[];
  showHeatmap: boolean;
  showTraces: boolean;
  onChange: (patch: Partial<DashboardFilters>) => void;
  onToggleHeatmap: () => void;
  onToggleTraces: () => void;
}

const ROLE_OPTS: RoleFilter[] = ["all", ...ROLES];
const SIDE_OPTS: SideFilter[] = ["all", "blue", "red"];
const PHASE_OPTS: Phase[] = ["all", "early", "mid", "late"];
const PHASE_LABEL: Record<Phase, string> = {
  all: "All",
  early: "Early 0–10",
  mid: "Mid 10–20",
  late: "Late 20+",
};

const groupCls = "flex flex-col gap-1.5";
const legendCls = "text-xs font-medium uppercase tracking-wide text-zinc-400";
const rowCls = "flex flex-wrap gap-1";

function Segmented<T extends string>({
  options,
  value,
  onSelect,
  label,
}: {
  options: T[];
  value: T;
  onSelect: (v: T) => void;
  label?: (v: T) => string;
}) {
  return (
    <div className={rowCls}>
      {options.map((opt) => (
        <button
          key={opt}
          type="button"
          onClick={() => onSelect(opt)}
          className={
            "rounded-md px-2.5 py-1 text-xs font-medium capitalize transition-colors " +
            (value === opt
              ? "bg-blue-600 text-white"
              : "bg-zinc-800 text-zinc-300 hover:bg-zinc-700")
          }
        >
          {label ? label(opt) : opt}
        </button>
      ))}
    </div>
  );
}

export default function FilterControls({
  filters,
  championOptions,
  showHeatmap,
  showTraces,
  onChange,
  onToggleHeatmap,
  onToggleTraces,
}: FilterControlsProps) {
  return (
    <div className="flex flex-col gap-4">
      <div className={groupCls}>
        <span className={legendCls}>Role</span>
        <Segmented options={ROLE_OPTS} value={filters.role} onSelect={(role) => onChange({ role, champion: "all" })} />
      </div>

      <div className={groupCls}>
        <span className={legendCls}>Side</span>
        <Segmented options={SIDE_OPTS} value={filters.side} onSelect={(side) => onChange({ side })} />
      </div>

      <div className={groupCls}>
        <span className={legendCls}>Game phase</span>
        <Segmented
          options={PHASE_OPTS}
          value={filters.phase}
          onSelect={(phase) => onChange({ phase })}
          label={(p) => PHASE_LABEL[p]}
        />
      </div>

      <div className={groupCls}>
        <span className={legendCls}>Champion</span>
        <select
          className="rounded-md border border-zinc-700 bg-zinc-900 px-2.5 py-1.5 text-sm text-zinc-100 focus:border-blue-500 focus:outline-none"
          value={filters.champion}
          onChange={(e) => onChange({ champion: e.target.value })}
        >
          <option value="all">All champions</option>
          {championOptions.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
      </div>

      <div className={groupCls}>
        <span className={legendCls}>Layers</span>
        <div className={rowCls}>
          <button
            type="button"
            onClick={onToggleHeatmap}
            className={
              "rounded-md px-2.5 py-1 text-xs font-medium transition-colors " +
              (showHeatmap ? "bg-blue-600 text-white" : "bg-zinc-800 text-zinc-300 hover:bg-zinc-700")
            }
          >
            Heatmap
          </button>
          <button
            type="button"
            onClick={onToggleTraces}
            className={
              "rounded-md px-2.5 py-1 text-xs font-medium transition-colors " +
              (showTraces ? "bg-blue-600 text-white" : "bg-zinc-800 text-zinc-300 hover:bg-zinc-700")
            }
          >
            Traces
          </button>
        </div>
      </div>
    </div>
  );
}
