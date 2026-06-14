import type { NextConfig } from "next";

/**
 * Same-origin API proxy: the browser calls `/api/...` and Next forwards to the FastAPI serve
 * layer server-side. This keeps the client same-origin (no CORS) and is cloud-friendly -- in
 * production point `API_INTERNAL_URL` at the internal backend service. FastAPI runs on 8800
 * locally (8000 is taken by another project).
 */
const API_INTERNAL_URL = process.env.API_INTERNAL_URL ?? "http://127.0.0.1:8800";

const nextConfig: NextConfig = {
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${API_INTERNAL_URL}/:path*` }];
  },
};

export default nextConfig;
