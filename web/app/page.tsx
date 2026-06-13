"use client";

/**
 * Phase 0 demo page: load the synthetic game, scrub through time, and watch the 10 champions
 * move on the procedural Rift. All rendering lives in components/; data shaping in lib/.
 */

import { useEffect, useMemo, useRef, useState } from "react";

import MinimapCanvas from "@/components/MinimapCanvas";
import TimeScrubber from "@/components/TimeScrubber";
import { TEAM_COLOR } from "@/lib/coords";
import { indexBySecond, loadGame } from "@/lib/loadGame";
import type { GameData } from "@/types/position-event";

const GAME_ID = "demo";
const ROLE_ORDER = ["top", "jungle", "mid", "adc", "support"] as const;

export default function Home() {
  const [game, setGame] = useState<GameData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [second, setSecond] = useState(0);
  const [playing, setPlaying] = useState(false);
  const rafLast = useRef<number>(0);

  useEffect(() => {
    loadGame(GAME_ID).then(setGame).catch((e: Error) => setError(e.message));
  }, []);

  const frames = useMemo(() => (game ? indexBySecond(game) : []), [game]);
  const maxSecond = game ? Math.round(game.durationSec) : 0;
  const snapshot = frames[second] ?? [];

  // Auto-advance while playing (~1 game-second per 100ms of wall time).
  useEffect(() => {
    if (!playing || maxSecond === 0) return;
    let raf = 0;
    const tick = (ts: number) => {
      if (ts - rafLast.current >= 100) {
        rafLast.current = ts;
        setSecond((s) => {
          if (s >= maxSecond) {
            setPlaying(false);
            return s;
          }
          return s + 1;
        });
      }
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [playing, maxSecond]);

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-5xl flex-col gap-6 px-6 py-10">
      <header>
        <h1 className="text-2xl font-semibold tracking-tight">LCK Tactics — Phase 0</h1>
        <p className="text-sm text-zinc-400">
          Synthetic game scrubber. Drag the timeline to watch champions move on the Rift.
        </p>
      </header>

      {error && (
        <div className="rounded-md bg-red-950 px-4 py-3 text-sm text-red-200">
          {error} — did you run{" "}
          <code className="font-mono">uv run python -m generate --game-id demo</code> in{" "}
          <code className="font-mono">pipeline/</code>?
        </div>
      )}

      {!game && !error && <p className="text-zinc-400">Loading synthetic game…</p>}

      {game && (
        <div className="flex flex-col items-center gap-6 lg:flex-row lg:items-start">
          <MinimapCanvas snapshot={snapshot} size={620} />

          <div className="flex w-full flex-col gap-4">
            <TimeScrubber
              value={second}
              max={maxSecond}
              playing={playing}
              onChange={setSecond}
              onTogglePlay={() => setPlaying((p) => !p)}
            />

            <Roster game={game} />
          </div>
        </div>
      )}
    </main>
  );
}

/** Team roster legend, ordered by role. */
function Roster({ game }: { game: GameData }) {
  const byTeam = (team: "blue" | "red") =>
    game.champions
      .filter((c) => c.team === team)
      .sort((a, b) => ROLE_ORDER.indexOf(a.role) - ROLE_ORDER.indexOf(b.role));

  return (
    <div className="grid grid-cols-2 gap-4 text-sm">
      {(["blue", "red"] as const).map((team) => (
        <div key={team}>
          <h2
            className="mb-1 font-semibold uppercase tracking-wide"
            style={{ color: TEAM_COLOR[team] }}
          >
            {team}
          </h2>
          <ul className="space-y-0.5 text-zinc-300">
            {byTeam(team).map((c) => (
              <li key={c.champion} className="flex justify-between gap-3">
                <span className="text-zinc-500">{c.role}</span>
                <span>{c.champion}</span>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}
