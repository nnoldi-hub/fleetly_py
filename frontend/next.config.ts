import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",       // necesar pentru Dockerfile multi-stage
  poweredByHeader: false,     // ascunde "X-Powered-By: Next.js"
  compress: true,
};

export default nextConfig;
