"use client";

/**
 * MinimapCanvas: draws a stylized, procedurally-rendered Summoner's Rift and plots the
 * champion positions for a single timestamp. No copyrighted broadcast art -- the map is
 * drawn from primitives so a real Rift image can be dropped in later without changing the
 * coordinate contract (see lib/coords.ts).
 */

import { useEffect, useRef } from "react";

import { TEAM_COLOR, frac, toCanvas } from "@/lib/coords";
import type { GameEvent } from "@/types/position-event";

interface MinimapCanvasProps {
  snapshot: GameEvent[];
  size?: number;
}

const BG = "#0b1622";
const MAP = "#10212e";
const LANE = "rgba(120, 150, 120, 0.16)";
const RIVER = "rgba(70, 130, 180, 0.22)";
const GRID = "rgba(255, 255, 255, 0.05)";

/** Draw the static map background: base corners, three lanes, river, jungle grid. */
function drawRift(ctx: CanvasRenderingContext2D, size: number): void {
  ctx.fillStyle = BG;
  ctx.fillRect(0, 0, size, size);

  // Map plate.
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

  // Top lane: up the left edge, then across the top.
  ctx.beginPath();
  ctx.moveTo(frac(0.09, size), frac(0.91, size));
  ctx.lineTo(frac(0.09, size), frac(0.09, size));
  ctx.lineTo(frac(0.91, size), frac(0.09, size));
  ctx.stroke();

  // Bot lane: across the bottom, then up the right edge.
  ctx.beginPath();
  ctx.moveTo(frac(0.09, size), frac(0.91, size));
  ctx.lineTo(frac(0.91, size), frac(0.91, size));
  ctx.lineTo(frac(0.91, size), frac(0.09, size));
  ctx.stroke();

  // Mid lane: diagonal.
  ctx.beginPath();
  ctx.moveTo(frac(0.13, size), frac(0.87, size));
  ctx.lineTo(frac(0.87, size), frac(0.13, size));
  ctx.stroke();

  // Base corners.
  drawBase(ctx, size, frac(0.0, size), frac(1.0, size), TEAM_COLOR.blue); // blue: bottom-left
  drawBase(ctx, size, frac(1.0, size), frac(0.0, size), TEAM_COLOR.red); // red: top-right

  // Border.
  ctx.strokeStyle = "rgba(255,255,255,0.12)";
  ctx.lineWidth = 2;
  ctx.strokeRect(1, 1, size - 2, size - 2);
}

function drawBase(
  ctx: CanvasRenderingContext2D,
  size: number,
  cx: number,
  cy: number,
  color: string,
): void {
  ctx.beginPath();
  ctx.arc(cx, cy, size * 0.13, 0, Math.PI * 2);
  ctx.fillStyle = color + "33"; // ~20% alpha
  ctx.fill();
  ctx.strokeStyle = color + "88";
  ctx.lineWidth = 2;
  ctx.stroke();
}

/** Plot one champion dot with a champion label. */
function drawChampion(ctx: CanvasRenderingContext2D, e: GameEvent, size: number): void {
  const { px, py } = toCanvas(e.x, e.y, size);
  const r = size * 0.016;

  ctx.beginPath();
  ctx.arc(px, py, r, 0, Math.PI * 2);
  ctx.fillStyle = TEAM_COLOR[e.team];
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

export default function MinimapCanvas({ snapshot, size = 640 }: MinimapCanvasProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    // Handle high-DPI displays crisply.
    const dpr = typeof window !== "undefined" ? window.devicePixelRatio || 1 : 1;
    canvas.width = size * dpr;
    canvas.height = size * dpr;
    canvas.style.width = `${size}px`;
    canvas.style.height = `${size}px`;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    drawRift(ctx, size);
    for (const e of snapshot) {
      drawChampion(ctx, e, size);
    }
  }, [snapshot, size]);

  return (
    <canvas
      ref={canvasRef}
      className="rounded-lg shadow-lg ring-1 ring-white/10"
      role="img"
      aria-label="Summoner's Rift minimap with champion positions"
    />
  );
}
