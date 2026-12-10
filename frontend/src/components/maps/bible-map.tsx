"use client";

import dynamic from "next/dynamic";
import type { BiblicalRoute } from "@/types/geography";

const BibleMapLeaflet = dynamic(
  () => import("@/components/maps/bible-map-leaflet").then((module) => module.BibleMapLeaflet),
  {
    ssr: false,
    loading: () => <p className="notice">Carregando mapa geográfico…</p>,
  },
);

export function BibleMap({ routeData }: { routeData: BiblicalRoute }) {
  return <BibleMapLeaflet routeData={routeData} />;
}
