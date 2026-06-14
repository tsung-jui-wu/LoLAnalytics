/**
 * Single source of truth for the normalized-minimap <-> canvas-pixel transform.
 *
 * Pipeline convention (see CLAUDE.md / models.py): normalized space has (0,0) at the blue
 * base in the bottom-left and y growing UPWARD. The HTML canvas has its origin at the
 * TOP-left with y growing DOWNWARD, so the y-axis is flipped here. This is the one place
 * that conversion happens on the frontend.
 */

import type { Side } from "@/types/position-event";

export interface Pixel {
  px: number;
  py: number;
}

/** Convert a normalized (x, y) in [0,1] to pixel coordinates on a `size`x`size` canvas. */
export function toCanvas(x: number, y: number, size: number): Pixel {
  return { px: x * size, py: (1 - y) * size };
}

/** Convenience: fraction of the canvas (0-1 in canvas/top-left space) -> pixels. */
export function frac(f: number, size: number): number {
  return f * size;
}

/** Side accent colors used for champion dots and the legend. */
export const SIDE_COLOR: Record<Side, string> = {
  blue: "#3b82f6",
  red: "#ef4444",
};
