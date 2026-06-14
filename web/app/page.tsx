"use client";

/**
 * Scouting dashboard (Phase 1): pick a team + date range, then see their habitual movement as
 * an aggregated contour heatmap + traces, with a charts panel showing time-in-region and a
 * tendency trend across the window. All filtering is server-side; KDE is computed client-side
 * on the returned subset. Click a game to open its single-game scrubber at /game/[id].
 */

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import FilterControls from "@/components/FilterControls";
import MinimapView from "@/components/MinimapView";
import TacticPanel from "@/components/TacticPanel";
import TeamDateSelector from "@/components/TeamDateSelector";
import { fetchGames, fetchPositions, fetchRegions, fetchTeams, fetchTrend } from "@/lib/api";
import { DEFAULT_FILTERS, type DashboardFilters, phaseWindow } from "@/lib/filters";
import { kdeGrid } from "@/lib/kde";
import { buildPaths, maxTime } from "@/lib/traces";
import type {
  GameMeta,
  PositionsResponse,
  RegionsResponse,
  TeamSummary,
  TrendResponse,
} from "@/types/position-event";

/** Trend metric + role follow the role filter: jungle uses the headline top-side metric. */
function trendParams(role: string): { metric: string; role: string } {
  if (role === "jungle" || role === "all") {
    return { metric: "jungle_topside_early", role: "jungle" };
  }
  return { metric: "early_aggression", role };
}

export default function Dashboard() {
  const [teams, setTeams] = useState<TeamSummary[]>([]);
  const [team, setTeam] = useState("");
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");
  const [filters, setFilters] = useState<DashboardFilters>(DEFAULT_FILTERS);
  const [groupBy, setGroupBy] = useState<"week" | "patch">("week");
  const [showHeatmap, setShowHeatmap] = useState(true);
  const [showTraces, setShowTraces] = useState(true);

  const [positions, setPositions] = useState<PositionsResponse | null>(null);
  const [regions, setRegions] = useState<RegionsResponse | null>(null);
  const [trend, setTrend] = useState<TrendResponse | null>(null);
  const [games, setGames] = useState<GameMeta[]>([]);
  const [error, setError] = useState<string | null>(null);

  // Load teams once; default to the first team and its full date span.
  useEffect(() => {
    fetchTeams()
      .then((ts) => {
        setTeams(ts);
        if (ts.length > 0) {
          setTeam(ts[0].name);
          setStart(ts[0].firstDate);
          setEnd(ts[0].lastDate);
        }
      })
      .catch((e: Error) => setError(e.message));
  }, []);

  // Reset the date window to the selected team's span when the team changes.
  function onTeam(name: string) {
    setTeam(name);
    const t = teams.find((x) => x.name === name);
    if (t) {
      setStart(t.firstDate);
      setEnd(t.lastDate);
    }
  }

  // Fetch the position subset + region breakdown + games list on selection/filter change.
  useEffect(() => {
    if (!team || !start || !end) return;
    let cancelled = false;
    const tw = phaseWindow(filters.phase);
    const q = {
      team,
      start,
      end,
      role: filters.role === "all" ? undefined : filters.role,
      side: filters.side === "all" ? undefined : filters.side,
      t_start: tw.t_start,
      t_end: tw.t_end,
    };
    Promise.all([fetchPositions(q), fetchRegions(q), fetchGames({ team, start, end })])
      .then(([pos, reg, gms]) => {
        if (cancelled) return;
        setError(null);
        setPositions(pos);
        setRegions(reg);
        setGames(gms);
      })
      .catch((e: Error) => !cancelled && setError(e.message));
    return () => {
      cancelled = true;
    };
  }, [team, start, end, filters.role, filters.side, filters.phase]);

  // Fetch the trend series (depends on grouping + role-derived metric).
  useEffect(() => {
    if (!team || !start || !end) return;
    let cancelled = false;
    const tp = trendParams(filters.role);
    fetchTrend({ team, start, end, group_by: groupBy, ...tp })
      .then((tr) => !cancelled && setTrend(tr))
      .catch((e: Error) => !cancelled && setError(e.message));
    return () => {
      cancelled = true;
    };
  }, [team, start, end, groupBy, filters.role]);

  // Client-side champion filter on the fetched subset, then KDE + traces.
  const points = useMemo(() => {
    const all = positions?.points ?? [];
    return filters.champion === "all"
      ? all
      : all.filter((p) => p.champion === filters.champion);
  }, [positions, filters.champion]);

  const championOptions = useMemo(() => {
    const s = new Set<string>();
    for (const p of positions?.points ?? []) s.add(p.champion);
    return [...s].sort();
  }, [positions]);

  const grid = useMemo(() => (points.length ? kdeGrid(points) : null), [points]);
  const paths = useMemo(() => buildPaths(points), [points]);
  const maxT = useMemo(() => maxTime(points), [points]);

  function patchFilters(patch: Partial<DashboardFilters>) {
    setFilters((f) => ({ ...f, ...patch }));
  }

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-7xl flex-col gap-6 px-6 py-8">
      <header>
        <h1 className="text-2xl font-semibold tracking-tight">LCK Tactics — Scouting</h1>
        <p className="text-sm text-zinc-400">
          Aggregated habitual movement across a team&apos;s games. Pick a team and date range.
        </p>
      </header>

      {error && (
        <div className="rounded-md bg-red-950 px-4 py-3 text-sm text-red-200">
          {error} — is the API running? Start it with{" "}
          <code className="font-mono">uv run uvicorn serve.app:app --port 8800</code> in{" "}
          <code className="font-mono">pipeline/</code>.
        </div>
      )}

      <TeamDateSelector
        teams={teams}
        team={team}
        start={start}
        end={end}
        onTeam={onTeam}
        onStart={setStart}
        onEnd={setEnd}
      />

      <div className="flex flex-col gap-8 lg:flex-row lg:items-start">
        <div className="flex flex-col gap-4">
          <MinimapView
            grid={grid}
            paths={paths}
            maxT={maxT}
            showHeatmap={showHeatmap}
            showTraces={showTraces}
          />
          <TimeLegend />
          <GamesList team={team} games={games} />
        </div>

        <div className="flex w-full flex-col gap-6 lg:max-w-md">
          <FilterControls
            filters={filters}
            championOptions={championOptions}
            showHeatmap={showHeatmap}
            showTraces={showTraces}
            onChange={patchFilters}
            onToggleHeatmap={() => setShowHeatmap((v) => !v)}
            onToggleTraces={() => setShowTraces((v) => !v)}
          />
          <TacticPanel
            team={team || "—"}
            sampleSize={points.length}
            gamesInView={positions?.games ?? 0}
            regions={regions}
            trend={trend}
            groupBy={groupBy}
            onGroupBy={setGroupBy}
          />
        </div>
      </div>
    </main>
  );
}

/** Legend for the trace layer's early -> late time coloring. */
function TimeLegend() {
  return (
    <div className="flex items-center gap-2 text-xs text-zinc-400">
      <span>Trace time:</span>
      <span>early</span>
      <span
        className="h-2 w-32 rounded-full"
        style={{
          background:
            "linear-gradient(90deg,#30123b,#28bceb,#a4fc3c,#fb8022,#7a0403)",
        }}
      />
      <span>late</span>
    </div>
  );
}

/** Games within the selected window; each links to its single-game scrubber. */
function GamesList({ team, games }: { team: string; games: GameMeta[] }) {
  if (games.length === 0) return null;
  return (
    <div className="text-sm">
      <h3 className="mb-1 text-xs font-medium uppercase tracking-wide text-zinc-400">
        Games in view ({games.length})
      </h3>
      <ul className="flex max-h-40 flex-col gap-0.5 overflow-y-auto pr-2">
        {games.map((g) => {
          const opp = g.team_blue === team ? g.team_red : g.team_blue;
          const side = g.team_blue === team ? "blue" : "red";
          return (
            <li key={g.game_id}>
              <Link
                href={`/game/${g.game_id}`}
                className="flex justify-between gap-3 rounded px-2 py-1 text-zinc-300 hover:bg-zinc-800"
              >
                <span className="text-zinc-500">{g.date}</span>
                <span>
                  vs {opp}{" "}
                  <span className={side === "blue" ? "text-blue-400" : "text-red-400"}>
                    ({side})
                  </span>
                </span>
                <span className="text-zinc-500">{g.patch}</span>
              </Link>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
