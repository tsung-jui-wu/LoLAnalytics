"use client";

/**
 * TimeScrubber: a range slider over game time plus a play/pause control. Stateless -- the
 * owning page holds the current second and playing flag and passes callbacks down.
 */

interface TimeScrubberProps {
  value: number; // current second
  max: number; // duration in seconds
  playing: boolean;
  onChange: (second: number) => void;
  onTogglePlay: () => void;
}

function formatTime(totalSeconds: number): string {
  const m = Math.floor(totalSeconds / 60);
  const s = Math.floor(totalSeconds % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}

export default function TimeScrubber({
  value,
  max,
  playing,
  onChange,
  onTogglePlay,
}: TimeScrubberProps) {
  return (
    <div className="flex w-full items-center gap-4">
      <button
        type="button"
        onClick={onTogglePlay}
        className="flex h-10 w-16 shrink-0 items-center justify-center rounded-md bg-blue-600 font-medium text-white transition-colors hover:bg-blue-500"
        aria-label={playing ? "Pause" : "Play"}
      >
        {playing ? "Pause" : "Play"}
      </button>

      <input
        type="range"
        min={0}
        max={max}
        step={1}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="h-2 w-full cursor-pointer appearance-none rounded-full bg-zinc-700 accent-blue-500"
        aria-label="Game time"
      />

      <span className="w-24 shrink-0 text-right font-mono text-sm tabular-nums text-zinc-300">
        {formatTime(value)} / {formatTime(max)}
      </span>
    </div>
  );
}
