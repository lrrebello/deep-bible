import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "Bereia — Bíblia em Profundidade",
    short_name: "Bereia",
    description:
      "Estudos bíblicos examinados com rigor, como os bereanos de Atos 17,11: infográfico, mapa, linha do tempo e teologia.",
    lang: "pt-BR",
    start_url: "/biblioteca",
    scope: "/",
    display: "standalone",
    background_color: "#f5f1e8",
    theme_color: "#1e3328",
    icons: [
      { src: "/icon.svg", sizes: "any", type: "image/svg+xml", purpose: "any" },
      { src: "/icons/icon-192.png", sizes: "192x192", type: "image/png", purpose: "any" },
      { src: "/icons/icon-512.png", sizes: "512x512", type: "image/png", purpose: "any" },
      { src: "/icons/icon-maskable-512.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
    ],
  };
}
