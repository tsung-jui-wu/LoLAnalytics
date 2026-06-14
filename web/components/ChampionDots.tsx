"use client";

/**
 * ChampionDots: plots champion positions for a single timestamp on a transparent overlay canvas.
 * Used by the single-game scrubber (stacked over RiftBackground in MinimapView). Dots are
 * colored by side (blue/red).
 */

import { useEffect, useRef } from "react";

import { SIDE_COLOR, toCanvas } from "@/lib/coords";
import type { GameEvent } from "@/types/position-event";

function drawChampion(ctx: CanvasRenderingContext2D, e: GameEvent, size: number): void {
  const { px, py } = toCanvas(e.x, e.y, size);
  const r = size * 0.016;

  ctx.beginPath();
  ctx.arc(px, py, r, 0, Math.PI * 2);
  ctx.fillStyle = SIDE_COLOR[e.side];
  ctx.fill();
  ctx.lineWidth = 1.5;
  ctx.strokeStyle = "rgba(255,255,255,0.9)";
  ctx.stroke();

  ctx.fillStyle = "rgba(255,255,255,0.92)";
  ctx.font = `${Math.round(size * 0.022)}px ui-sans-serif, system-ui, sans-serif`;
  ctx.textAlign = "center";
  ctx.textBaseline = "bottom";
  ctx.fillText(e.champion, px, py - r - 2);
}

export default function ChampionDots({
  snapshot,
  size = 640,
}: {
  snapshot: GameEvent[];
  size?: number;
}) {
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = ref.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const dpr = typeof window !== "undefined" ? window.devicePixelRatio || 1 : 1;
    canvas.width = size * dpr;
    canvas.height = size * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, size, size);
    for (const e of snapshot) drawChampion(ctx, e, size);
  }, [snapshot, size]);

  return (
    <canvas
      ref={ref}
      style={{ width: size, height: size }}
      className="absolute left-0 top-0"
      aria-hidden
    />
  );
}
