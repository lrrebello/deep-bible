import type { NextConfig } from "next";

/**
 * Cache: HTML sempre revalidado, arquivo com hash para sempre.
 *
 * Sem isto o Safari guarda o HTML de um build anterior (cache heurístico)
 * e ele pede CSS/JS com hash que o build novo já apagou: página sem
 * estilo que não se resolve fechando e abrindo o app. Com no-cache no
 * HTML, cada abertura revalida (304 quando nada mudou) e recebe os
 * hashes atuais; /_next/static continua imutável porque o nome muda
 * quando o conteúdo muda. O sw.js também nunca pode vir de cache velho.
 */
const nextConfig: NextConfig = {
  reactStrictMode: true,
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          { key: "Cache-Control", value: "private, no-cache, must-revalidate" },
        ],
      },
      {
        source: "/_next/static/:path*",
        headers: [
          { key: "Cache-Control", value: "public, max-age=31536000, immutable" },
        ],
      },
      {
        source: "/sw.js",
        headers: [
          { key: "Cache-Control", value: "no-cache, no-store, must-revalidate" },
          { key: "Service-Worker-Allowed", value: "/" },
        ],
      },
      {
        source: "/manifest.webmanifest",
        headers: [
          { key: "Cache-Control", value: "private, no-cache, must-revalidate" },
        ],
      },
    ];
  },
};

export default nextConfig;
