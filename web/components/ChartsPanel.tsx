"use client";

/**
 * ChartsPanel: Recharts views over server-side aggregates -- a time-in-region breakdown bar
 * chart and a trend line of a tendency metric across the date range (per-week / per-patch).
 */

import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { RegionsResponse, TrendResponse } from "@/types/position-event";

const REGION_LABEL: Record<string, string> = {
  base_blue: "Blue base",
  base_red: "Red base",
  top_lane: "Top lane",
  mid_lane: "Mid lane",
  bot_lane: "Bot lane",
  river: "River",
  jng_blue_top: "Blue jng (top)",
  jng_blue_bot: "Blue jng (bot)",
  jng_red_top: "Red jng (top)",
  jng_red_bot: "Red jng (bot)",
};

const METRIC_LABEL: Record<string, string> = {
  jungle_topside_early: "Early top-side jungle presence",
  early_aggression: "Early enemy-half presence",
};

const pct = (v: number) => `${Math.round(v * 100)}%`;

function shortBucket(bucket: string): string {
  // Week buckets are ISO Mondays (YYYY-MM-DD) -> MM-DD; patch buckets pass through.
  return /^\d{4}-\d{2}-\d{2}$/.test(bucket) ? bucket.slice(5) : bucket;
}

export default function ChartsPanel({
  regions,
  trend,
  groupBy,
  onGroupBy,
}: {
  regions: RegionsResponse | null;
  trend: TrendResponse | null;
  groupBy: "week" | "patch";
  onGroupBy: (g: "week" | "patch") => void;
}) {
  const regionData = regions
    ? Object.entries(regions.regions)
        .map(([key, value]) => ({ label: REGION_LABEL[key] ?? key, value }))
        .filter((d) => d.value > 0)
        .sort((a, b) => b.value - a.value)
        .slice(0, 8)
    : [];

  const trendData = (trend?.points ?? []).map((p) => ({
    bucket: shortBucket(p.bucket),
    value: p.value,
    games: p.games,
  }));

  return (
    <div className="flex flex-col gap-6">
      <section>
        <h3 className="mb-2 text-sm font-semibold text-zinc-200">Time in region</h3>
        {regionData.length === 0 ? (
          <p className="text-xs text-zinc-500">No data for this selection.</p>
        ) : (
          <ResponsiveContainer width="100%" height={Math.max(160, regionData.length * 26)}>
            <BarChart data={regionData} layout="vertical" margin={{ left: 8, right: 16 }}>
              <CartesianGrid horizontal={false} stroke="#27272a" />
              <XAxis type="number" tickFormatter={pct} stroke="#71717a" fontSize={11} />
              <YAxis
                type="category"
                dataKey="label"
                width={96}
                stroke="#a1a1aa"
                fontSize={11}
              />
              <Tooltip
                formatter={(v) => pct(Number(v))}
                contentStyle={{ background: "#18181b", border: "1px solid #3f3f46", fontSize: 12 }}
              />
              <Bar dataKey="value" fill="#3b82f6" radius={[0, 3, 3, 0]} />
            </BarChart>
          </ResponsiveContainer>
        )}
      </section>

      <section>
        <div className="mb-2 flex items-center justify-between">
          <h3 className="text-sm font-semibold text-zinc-200">
            Trend: {METRIC_LABEL[trend?.metric ?? ""] ?? trend?.metric ?? "—"}
          </h3>
          <div className="flex gap-1">
            {(["week", "patch"] as const).map((g) => (
              <button
                key={g}
                type="button"
                onClick={() => onGroupBy(g)}
                className={
                  "rounded px-2 py-0.5 text-xs capitalize transition-colors " +
                  (groupBy === g
                    ? "bg-blue-600 text-white"
                    : "bg-zinc-800 text-zinc-300 hover:bg-zinc-700")
                }
              >
                {g}
              </button>
            ))}
          </div>
        </div>
        {trendData.length === 0 ? (
          <p className="text-xs text-zinc-500">No trend data for this selection.</p>
        ) : (
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={trendData} margin={{ left: 0, right: 16, top: 8 }}>
              <CartesianGrid stroke="#27272a" />
              <XAxis dataKey="bucket" stroke="#71717a" fontSize={11} />
              <YAxis domain={[0, 1]} tickFormatter={pct} stroke="#71717a" fontSize={11} />
              <Tooltip
                formatter={(v) => pct(Number(v))}
                contentStyle={{ background: "#18181b", border: "1px solid #3f3f46", fontSize: 12 }}
              />
              <Line
                type="monotone"
                dataKey="value"
                stroke="#f59e0b"
                strokeWidth={2}
                dot={{ r: 3 }}
              />
            </LineChart>
          </ResponsiveContainer>
        )}
      </section>
    </div>
  );
}
