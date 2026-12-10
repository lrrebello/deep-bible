"use client";

import { BibleMap } from "@/components/maps/bible-map";
import type { BiblicalRoute, MapPoint } from "@/types/geography";

type Props = {
  title: string;
  eventDescription: string;
  mapPlan: any;
};

export function DynamicStudyMap({ title, eventDescription, mapPlan }: Props) {
  const locations = Array.isArray(mapPlan?.verified_locations) ? mapPlan.verified_locations : [];
  const points: MapPoint[] = locations
    .filter((item: any) => Number.isFinite(Number(item.latitude)) && Number.isFinite(Number(item.longitude)))
    .map((item: any, index: number) => ({
      id: String(item.id || item.name || index),
      name: String(item.name || "Localidade bíblica"),
      modern_name: item.modern_name || null,
      modern_region: item.modern_region || null,
      latitude: Number(item.latitude),
      longitude: Number(item.longitude),
      passage: item.passage || "",
      note: item.note || "",
      visit_order: Number.isInteger(item.visit_order) && item.visit_order > 0 ? item.visit_order : null,
      location_confidence: ["high", "approximate", "disputed", "symbolic"].includes(item.confidence) ? item.confidence : "approximate",
      identification_basis: item.identification_basis || "not_assessed",
      sources: Array.isArray(item.sources) ? item.sources : [],
    }));
  if (!points.length) return <p className="notice">Não há coordenadas verificadas suficientes para exibir este mapa.</p>;
  const route: BiblicalRoute = {
    id: "study-dynamic-map",
    title,
    description: eventDescription + " As localizações vêm do catálogo geográfico editorial compartilhado.",
    period: "Contexto geográfico bíblico",
    passage_references: points.map((point) => point.passage || "").filter(Boolean),
    route_is_schematic: Boolean(mapPlan?.route_is_schematic) && ["itinerary", "migration"].includes(String(mapPlan?.map_type)),
    points,
  };
  return (
    <section className="dynamic-study-map">
      <BibleMap routeData={route} />
      {mapPlan?.uncertainty_note && <p className="map-warning">{mapPlan.uncertainty_note}</p>}
      {Array.isArray(mapPlan?.alternative_routes) && mapPlan.alternative_routes.length > 0 && (
        <div className="historical-atlas-notes">
          <h4>Hipóteses e alternativas</h4>
          {mapPlan.alternative_routes.map((item: any, index: number) => (
            <p key={index}><strong>{item.name}:</strong> {item.description} <em>({item.confidence})</em></p>
          ))}
        </div>
      )}
    </section>
  );
}
