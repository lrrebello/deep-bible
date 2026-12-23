"use client";

import dynamic from "next/dynamic";
import type { BiblicalRoute, MapPoint } from "@/types/geography";

// Importa o mapa narrativo direto (e não via bible-map.tsx) para poder passar
// a sincronia com o texto: etapa selecionada vinda do estudo e aviso de troca
// de etapa feita no mapa. Sem essas props, o comportamento é o de antes.
const BibleMapLeaflet = dynamic(
  () => import("@/components/maps/bible-map-leaflet").then((module) => module.BibleMapLeaflet),
  {
    ssr: false,
    loading: () => <p className="notice">Carregando mapa geográfico…</p>,
  },
);

type Props = {
  title: string;
  eventDescription: string;
  mapPlan: any;
  /** Etapa selecionada a partir do texto do estudo (id do ponto). */
  selectedPointId?: string | null;
  /** Chamado quando o leitor troca de etapa no mapa (lista, pinos, anterior/seguinte). */
  onStageSelect?: (point: MapPoint) => void;
};

const CONFIDENCE_LABELS: Record<string, string> = {
  high: "localização bem estabelecida", approximate: "localização aproximada",
  disputed: "localização debatida", symbolic: "representação simbólica",
  biblical: "referência bíblica", historical: "identificação histórica",
  traditional: "tradição antiga",
};
function confidenceLabel(value: any): string {
  return CONFIDENCE_LABELS[String(value ?? "").toLowerCase().trim()] ?? "";
}

function finiteOrNull(value: any): number | null {
  const parsed = Number(value);
  return value !== null && value !== undefined && value !== "" && Number.isFinite(parsed)
    ? parsed
    : null;
}

export function DynamicStudyMap({
  title,
  eventDescription,
  mapPlan,
  selectedPointId,
  onStageSelect,
}: Props) {
  const locations = Array.isArray(mapPlan?.verified_locations) ? mapPlan.verified_locations : [];
  // route_stages pode trazer o versículo/nota da etapa mesmo quando a
  // localidade verificada não os repete; casa pelo nome do lugar.
  const stagesByPlace = new Map<string, any>();
  (Array.isArray(mapPlan?.route_stages) ? mapPlan.route_stages : []).forEach((stage: any) => {
    const key = String(stage?.place || stage?.name || "").trim().toLocaleLowerCase("pt-BR");
    if (key) stagesByPlace.set(key, stage);
  });
  const points: MapPoint[] = locations
    .filter((item: any) => Number.isFinite(Number(item.latitude)) && Number.isFinite(Number(item.longitude)))
    .map((item: any, index: number) => {
      const stage = stagesByPlace.get(String(item.name || "").trim().toLocaleLowerCase("pt-BR"));
      const confidence = item.confidence ?? item.location_confidence;
      return {
        // ATENÇÃO: study-view deriva o mesmo id para ligar referência do texto
        // ↔ etapa do mapa. Se mudar aqui, mude lá também.
        id: String(item.id || item.name || index),
        name: String(item.name || "Localidade bíblica"),
        modern_name: item.modern_name || null,
        modern_region: item.modern_region || null,
        latitude: Number(item.latitude),
        longitude: Number(item.longitude),
        passage: item.passage || item.reference || stage?.reference || "",
        verse_text: item.verse_text || stage?.verse_text || null,
        note: item.note || stage?.note || "",
        visit_order:
          Number.isInteger(item.visit_order) && item.visit_order > 0
            ? item.visit_order
            : Number.isInteger(stage?.visit_order) && stage.visit_order > 0
              ? stage.visit_order
              : null,
        location_confidence: ["high", "approximate", "disputed", "symbolic"].includes(confidence)
          ? confidence
          : "approximate",
        identification_basis: item.identification_basis || stage?.identification_basis || "not_assessed",
        geographic_role: item.geographic_role || stage?.geographic_role || null,
        // Campos novos opcionais: quando o backend não os envia, o mapa deriva
        // área provável da confiança e distância/tempo por haversine.
        uncertainty_radius_m: finiteOrNull(item.uncertainty_radius_m ?? stage?.uncertainty_radius_m),
        distance_from_previous_km: finiteOrNull(
          item.distance_from_previous_km ?? stage?.distance_from_previous_km,
        ),
        walking_hours_from_previous: finiteOrNull(
          item.walking_hours_from_previous ?? stage?.walking_hours_from_previous,
        ),
        sources: Array.isArray(item.sources) ? item.sources : [],
      };
    });
  if (!points.length) return <p className="notice">Não há coordenadas verificadas suficientes para exibir este mapa.</p>;
  const route: BiblicalRoute = {
    id: "study-dynamic-map",
    title,
    description: eventDescription,
    period: String(mapPlan?.period_label || mapPlan?.period || mapPlan?.dating || mapPlan?.era_title || "Contexto geográfico bíblico"),
    passage_references: points.map((point) => point.passage || "").filter(Boolean),
    route_is_schematic: Boolean(mapPlan?.route_is_schematic) && ["itinerary", "migration"].includes(String(mapPlan?.map_type)),
    points,
  };
  return (
    <section className="dynamic-study-map">
      <BibleMapLeaflet
        routeData={route}
        selectedPointId={selectedPointId}
        onSelectPoint={onStageSelect}
      />
      {mapPlan?.uncertainty_note && (
        <details className="map-warning">
          <summary>Incerteza deste mapa</summary>
          <p>{mapPlan.uncertainty_note}</p>
        </details>
      )}
      {Array.isArray(mapPlan?.alternative_routes) && mapPlan.alternative_routes.length > 0 && (
        <div className="historical-atlas-notes">
          <h4>Hipóteses e alternativas</h4>
          {mapPlan.alternative_routes.map((item: any, index: number) => (
            <p key={index}><strong>{item.name}:</strong> {item.description}{confidenceLabel(item.confidence) && <> <em>({confidenceLabel(item.confidence)})</em></>}</p>
          ))}
        </div>
      )}
    </section>
  );
}
