"use client";

/**
 * TeamDateSelector: the dashboard's primary control. Pick an organization and a date window;
 * every view downstream reflects this selection. Stateless -- the page owns the values.
 */

import type { TeamSummary } from "@/types/position-event";

interface TeamDateSelectorProps {
  teams: TeamSummary[];
  team: string;
  start: string;
  end: string;
  onTeam: (team: string) => void;
  onStart: (date: string) => void;
  onEnd: (date: string) => void;
}

const labelCls = "flex flex-col gap-1 text-xs font-medium uppercase tracking-wide text-zinc-400";
const fieldCls =
  "rounded-md border border-zinc-700 bg-zinc-900 px-3 py-2 text-sm text-zinc-100 " +
  "focus:border-blue-500 focus:outline-none";

export default function TeamDateSelector({
  teams,
  team,
  start,
  end,
  onTeam,
  onStart,
  onEnd,
}: TeamDateSelectorProps) {
  return (
    <div className="flex flex-wrap items-end gap-4">
      <label className={labelCls}>
        Team
        <select className={fieldCls} value={team} onChange={(e) => onTeam(e.target.value)}>
          {teams.map((t) => (
            <option key={t.name} value={t.name}>
              {t.name} ({t.games})
            </option>
          ))}
        </select>
      </label>

      <label className={labelCls}>
        From
        <input
          type="date"
          className={fieldCls}
          value={start}
          max={end}
          onChange={(e) => onStart(e.target.value)}
        />
      </label>

      <label className={labelCls}>
        To
        <input
          type="date"
          className={fieldCls}
          value={end}
          min={start}
          onChange={(e) => onEnd(e.target.value)}
        />
      </label>
    </div>
  );
}
