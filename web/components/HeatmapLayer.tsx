"use client";

/**
 * HeatmapLayer: renders the client-side KDE as filled contour bands (chosen over a smooth
 * per-pixel ramp). Takes a density grid from lib/kde.ts, computes isolines with d3-contour, and
 * fills each band with an increasing color + alpha. Grid coords map to normalized space
 * (gx/N, gy/N) then through toCanvas (see lib/coords.ts) so the y-flip is handled consistently.
 */

import { contours } from "d3-contour";
import { interpolateInferno } from "d3-scale-chromatic";
import { useEffect, useRef } from "react";

import { toCanvas } from "@/lib/coords";
import type { DensityGrid } from "@/lib/kde";

// Threshold levels as fractions of peak density. Lowest band is skipped to avoid washing out
// the whole map; bands get warmer/brighter toward the peak.
const LEVELS = [0.12, 0.22, 0.35, 0.5, 0.66, 0.82, 0.93];

function fillRing(
  ctx: CanvasRenderingContext2D,
  ring: number[][],
  n: number,
  size: number,
): void {
  ring.forEach(([gx, gy], i) => {
    const { px, py } = toCanvas(gx / n, gy / n, size);
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  });
  ctx.closePath();
}

export default function HeatmapLayer({
  grid,
  size = 640,
}: {
  grid: DensityGrid | null;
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

    if (!grid || grid.max <= 0) return;

    const n = grid.size;
    const thresholds = LEVELS.map((f) => f * grid.max);
    const polys = contours().size([n, n]).thresholds(thresholds)(grid.values);

    polys.forEach((poly, idx) => {
      if (poly.value <= 0) return;
      const t = LEVELS[idx] ?? 0.5;
      ctx.beginPath();
      for (const polygon of poly.coordinates) {
        for (const ring of polygon) {
          fillRing(ctx, ring, n, size);
        }
      }
      ctx.fillStyle = interpolateInferno(0.15 + 0.8 * t);
      ctx.globalAlpha = 0.18 + 0.45 * t;
      ctx.fill("evenodd");
    });
    ctx.globalAlpha = 1;
  }, [grid, size]);

  return (
    <canvas
      ref={ref}
      style={{ width: size, height: size }}
      className="absolute left-0 top-0"
      aria-hidden
    />
  );
}
