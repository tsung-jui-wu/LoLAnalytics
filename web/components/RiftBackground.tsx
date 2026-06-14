"use client";

/**
 * RiftBackground: draws a stylized, procedurally-rendered Summoner's Rift. No copyrighted
 * broadcast art -- drawn from primitives so a real Rift image can drop in later without changing
 * the coordinate contract (see lib/coords.ts). Reused as the base layer under the heatmap,
 * traces, and live dots in MinimapView.
 */

import { useEffect, useRef } from "react";

import { SIDE_COLOR, frac } from "@/lib/coords";

const BG = "#0b1622";
const MAP = "#10212e";
const LANE = "rgba(120, 150, 120, 0.16)";
const RIVER = "rgba(70, 130, 180, 0.22)";
const GRID = "rgba(255, 255, 255, 0.05)";

function drawBase(
  ctx: CanvasRenderingContext2D,
  size: number,
  cx: number,
  cy: number,
  color: string,
): void {
  ctx.beginPath();
  ctx.arc(cx, cy, size * 0.13, 0, Math.PI * 2);
  ctx.fillStyle = color + "33";
  ctx.fill();
  ctx.strokeStyle = color + "88";
  ctx.lineWidth = 2;
  ctx.stroke();
}

/** Draw the static map background: base corners, three lanes, river, jungle grid. */
export function drawRift(ctx: CanvasRenderingContext2D, size: number): void {
  ctx.fillStyle = BG;
  ctx.fillRect(0, 0, size, size);
  ctx.fillStyle = MAP;
  ctx.fillRect(0, 0, size, size);

  // Faint jungle-quadrant grid (quarters).
  ctx.strokeStyle = GRID;
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(frac(0.5, size), 0);
  ctx.lineTo(frac(0.5, size), size);
  ctx.moveTo(0, frac(0.5, size));
  ctx.lineTo(size, frac(0.5, size));
  ctx.stroke();

  // River: anti-diagonal band (top-left <-> bottom-right in canvas space).
  ctx.strokeStyle = RIVER;
  ctx.lineWidth = size * 0.14;
  ctx.lineCap = "round";
  ctx.beginPath();
  ctx.moveTo(frac(0.0, size), frac(0.0, size));
  ctx.lineTo(frac(1.0, size), frac(1.0, size));
  ctx.stroke();

  // Lanes (canvas space, y-down). Blue base = bottom-left, red base = top-right.
  ctx.strokeStyle = LANE;
  ctx.lineWidth = size * 0.075;
  ctx.lineJoin = "round";
  ctx.lineCap = "round";

  ctx.beginPath(); // top lane
  ctx.moveTo(frac(0.09, size), frac(0.91, size));
  ctx.lineTo(frac(0.09, size), frac(0.09, size));
  ctx.lineTo(frac(0.91, size), frac(0.09, size));
  ctx.stroke();

  ctx.beginPath(); // bot lane
  ctx.moveTo(frac(0.09, size), frac(0.91, size));
  ctx.lineTo(frac(0.91, size), frac(0.91, size));
  ctx.lineTo(frac(0.91, size), frac(0.09, size));
  ctx.stroke();

  ctx.beginPath(); // mid lane
  ctx.moveTo(frac(0.13, size), frac(0.87, size));
  ctx.lineTo(frac(0.87, size), frac(0.13, size));
  ctx.stroke();

  drawBase(ctx, size, frac(0.0, size), frac(1.0, size), SIDE_COLOR.blue); // blue bottom-left
  drawBase(ctx, size, frac(1.0, size), frac(0.0, size), SIDE_COLOR.red); // red top-right

  ctx.strokeStyle = "rgba(255,255,255,0.12)";
  ctx.lineWidth = 2;
  ctx.strokeRect(1, 1, size - 2, size - 2);
}

export default function RiftBackground({ size = 640 }: { size?: number }) {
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
    drawRift(ctx, size);
  }, [size]);

  return (
    <canvas
      ref={ref}
      style={{ width: size, height: size }}
      className="absolute left-0 top-0 rounded-lg"
      role="img"
      aria-label="Summoner's Rift minimap"
    />
  );
}
