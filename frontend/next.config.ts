import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  distDir: process.env.NEXT_DIST_DIR ?? ".next",
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${process.env.INTERNAL_API_URL ?? "http://127.0.0.1:8015"}/:path*` }];
  },
};

export default nextConfig;
