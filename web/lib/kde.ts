/**
 * Client-side kernel density estimation for the heatmap layer.
 *
 * We never precompute density in the pipeline (CLAUDE.md constraint) -- the server returns the
 * filtered point subset and this builds a density grid in the browser. Implementation: bin
 * points into an NxN grid, then apply a separable Gaussian blur (equivalent to a Gaussian KDE
 * but O(cells) instead of O(cells x points)). The grid is row-major in normalized space:
 * index = row*N + col, with col ~ x*N and row ~ y*N (row 0 = y=0, the blue-base bottom).
 *
 * `d3-contour` consumes the returned `values` to produce contour bands (see HeatmapLayer).
 */

export interface DensityGrid {
  size: number; // grid resolution N (values has length N*N)
  values: number[]; // row-major densities
  max: number; // peak density, for threshold selection
}

export interface XY {
  x: number;
  y: number;
}

/** 1D Gaussian kernel (normalized) for a given sigma in cell units. */
function gaussianKernel(sigma: number): number[] {
  const radius = Math.max(1, Math.ceil(sigma * 3));
  const kernel: number[] = [];
  let sum = 0;
  for (let i = -radius; i <= radius; i++) {
    const v = Math.exp(-(i * i) / (2 * sigma * sigma));
    kernel.push(v);
    sum += v;
  }
  return kernel.map((v) => v / sum);
}

/** Separable convolution of an NxN grid with a 1D kernel (rows then columns, edge-clamped). */
function blur(values: number[], n: number, kernel: number[]): number[] {
  const radius = (kernel.length - 1) / 2;
  const tmp = new Array<number>(n * n).fill(0);
  const out = new Array<number>(n * n).fill(0);

  // Horizontal pass.
  for (let r = 0; r < n; r++) {
    for (let c = 0; c < n; c++) {
      let acc = 0;
      for (let k = -radius; k <= radius; k++) {
        const cc = Math.min(n - 1, Math.max(0, c + k));
        acc += values[r * n + cc] * kernel[k + radius];
      }
      tmp[r * n + c] = acc;
    }
  }
  // Vertical pass.
  for (let r = 0; r < n; r++) {
    for (let c = 0; c < n; c++) {
      let acc = 0;
      for (let k = -radius; k <= radius; k++) {
        const rr = Math.min(n - 1, Math.max(0, r + k));
        acc += tmp[rr * n + c] * kernel[k + radius];
      }
      out[r * n + c] = acc;
    }
  }
  return out;
}

/**
 * Build a density grid from normalized points.
 *
 * @param points    Normalized (x, y) in [0, 1].
 * @param size      Grid resolution N (default 64).
 * @param bandwidth Gaussian bandwidth in normalized units (default 0.04).
 */
export function kdeGrid(points: XY[], size = 64, bandwidth = 0.04): DensityGrid {
  const values = new Array<number>(size * size).fill(0);
  for (const p of points) {
    const c = Math.min(size - 1, Math.max(0, Math.floor(p.x * size)));
    const r = Math.min(size - 1, Math.max(0, Math.floor(p.y * size)));
    values[r * size + c] += 1;
  }

  const sigmaCells = Math.max(0.5, bandwidth * size);
  const smoothed = blur(values, size, gaussianKernel(sigmaCells));

  let max = 0;
  for (const v of smoothed) if (v > max) max = v;
  return { size, values: smoothed, max };
}
