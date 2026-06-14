"use client";

/**
 * Single-game scrubber (relocated from the Phase 0 home page). Loads one game's events from the
 * API and lets you scrub through time, watching the 10 champions move on the Rift. Reached by
 * clicking a game in the scouting dashboard.
 */

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";

import MinimapView from "@/components/MinimapView";
import TimeScrubber from "@/components/TimeScrubber";
import { SIDE_COLOR } from "@/lib/coords";
import { indexBySecond, loadGame } from "@/lib/loadGame";
import { ROLES, type GameData, type Side } from "@/types/position-event";

export default function GamePage() {
  const params = useParams<{ id: string }>();
  const gameId = params.id;

  const [game, setGame] = useState<GameData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [second, setSecond] = useState(0);
  const [playing, setPlaying] = useState(false);
  const rafLast = useRef<number>(0);

  useEffect(() => {
    if (!gameId) return;
    loadGame(gameId)
      .then(setGame)
      .catch((e: Error) => setError(e.message));
  }, [gameId]);

  const frames = useMemo(() => (game ? indexBySecond(game) : []), [game]);
  const maxSecond = game ? Math.round(game.durationSec) : 0;
  const snapshot = frames[second] ?? [];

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
    <main className="mx-auto flex min-h-screen w-full max-w-5xl flex-col gap-6 px-6 py-8">
      <header className="flex flex-col gap-1">
        <Link href="/" className="text-sm text-blue-400 hover:underline">
          ← Back to scouting
        </Link>
        <h1 className="text-2xl font-semibold tracking-tight">Game {gameId}</h1>
      </header>

      {error && (
        <div className="rounded-md bg-red-950 px-4 py-3 text-sm text-red-200">{error}</div>
      )}
      {!game && !error && <p className="text-zinc-400">Loading game…</p>}

      {game && (
        <div className="flex flex-col items-center gap-6 lg:flex-row lg:items-start">
          <MinimapView snapshot={snapshot} showHeatmap={false} showTraces={false} />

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

/** Roster legend grouped by side, ordered by role. */
function Roster({ game }: { game: GameData }) {
  const bySide = (side: Side) =>
    game.champions
      .filter((c) => c.side === side)
      .sort((a, b) => ROLES.indexOf(a.role) - ROLES.indexOf(b.role));

  return (
    <div className="grid grid-cols-2 gap-4 text-sm">
      {(["blue", "red"] as const).map((side) => {
        const roster = bySide(side);
        const org = roster[0]?.team ?? side;
        return (
          <div key={side}>
            <h2
              className="mb-1 font-semibold uppercase tracking-wide"
              style={{ color: SIDE_COLOR[side] }}
            >
              {org} <span className="text-zinc-500">({side})</span>
            </h2>
            <ul className="space-y-0.5 text-zinc-300">
              {roster.map((c) => (
                <li key={c.champion} className="flex justify-between gap-3">
                  <span className="text-zinc-500">{c.role}</span>
                  <span>{c.champion}</span>
                </li>
              ))}
            </ul>
          </div>
        );
      })}
    </div>
  );
}
