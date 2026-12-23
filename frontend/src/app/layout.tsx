import type { Metadata, Viewport } from "next";
import "leaflet/dist/leaflet.css";
import "./globals.css";
import { PwaRegister } from "@/components/pwa-register";

const SITE_URL = (process.env.NEXT_PUBLIC_SITE_URL
  || process.env.BEREIA_PUBLIC_URL
  || "https://bereia.hopto.org").replace(/\/$/, "");

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: { default: "Bereia — Bíblia em Profundidade", template: "%s · Bereia" },
  description: "Bereia — Bíblia em Profundidade: estudos bíblicos examinados com rigor, como os bereanos de Atos 17,11.",
  openGraph: {
    title: "Bereia — Bíblia em Profundidade",
    description: "Estudos bíblicos examinados com rigor, como os bereanos de Atos 17,11.",
    url: "/",
    siteName: "Bereia — Bíblia em Profundidade",
    locale: "pt_BR",
    type: "website",
  },
  applicationName: "Bereia",
  manifest: "/manifest.webmanifest",
  appleWebApp: { capable: true, title: "Bereia", statusBarStyle: "default" },
  icons: {
    icon: [{ url: "/icon.svg", type: "image/svg+xml" }, { url: "/icons/icon-192.png", sizes: "192x192", type: "image/png" }],
    apple: [{ url: "/icons/apple-touch-icon.png", sizes: "180x180", type: "image/png" }],
  },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  maximumScale: 5,
  viewportFit: "cover",
  themeColor: [{ media: "(prefers-color-scheme: light)", color: "#f5f1e8" }, { media: "(prefers-color-scheme: dark)", color: "#171d19" }],
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="pt-BR" suppressHydrationWarning>
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html:
              "try{var t=localStorage.getItem('bep-theme');if(t==='dark'||t==='light')document.documentElement.dataset.theme=t;}catch(e){}",
          }}
        />
      </head>
      <body>{children}<PwaRegister /></body>
    </html>
  );
}
