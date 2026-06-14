"use client";

/**
 * TraceLayer: draws per-game movement paths as polylines colored by game time (early -> late).
 * Multiple games are overlaid faintly so a team's "typical" route reads as the densest band and
 * outliers stay visible. Pairs with the heatmap in MinimapView.
 */

import { interpolateTurbo } from "d3-scale-chromatic";
import { useEffect, useRef } from "react";

import { toCanvas } from "@/lib/coords";
import type { TracePath } from "@/lib/traces";

export default function TraceLayer({
  paths,
  maxT,
  size = 640,
}: {
  paths: TracePath[] | null;
  maxT: number;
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

    if (!paths || paths.length === 0) return;

    // Fainter lines when more games overlap, so density (not any single game) is what stands out.
    ctx.globalAlpha = Math.max(0.12, Math.min(0.5, 2 / paths.length));
    ctx.lineWidth = 2;
    ctx.lineCap = "round";

    for (const path of paths) {
      const pts = path.points;
      for (let i = 1; i < pts.length; i++) {
        const a = toCanvas(pts[i - 1].x, pts[i - 1].y, size);
        const b = toCanvas(pts[i].x, pts[i].y, size);
        ctx.strokeStyle = interpolateTurbo(pts[i].t / maxT);
        ctx.beginPath();
        ctx.moveTo(a.px, a.py);
        ctx.lineTo(b.px, b.py);
        ctx.stroke();
      }
    }
    ctx.globalAlpha = 1;
  }, [paths, maxT, size]);

  return (
    <canvas
      ref={ref}
      style={{ width: size, height: size }}
      className="absolute left-0 top-0"
      aria-hidden
    />
  );
}
