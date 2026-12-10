"use client";

import { useEffect } from "react";
import { CircleMarker, MapContainer, Polyline, Popup, TileLayer, Tooltip, useMap } from "react-leaflet";
import type { BiblicalRoute, MapPoint } from "@/types/geography";

function FitRoute({ points }: { points: MapPoint[] }) {
  const map = useMap();
  useEffect(() => {
    if (points.length) {
      map.fitBounds(
        points.map((point) => [point.latitude, point.longitude] as [number, number]),
        { padding: [28, 28], maxZoom: 8 },
      );
    }
  }, [map, points]);
  return null;
}

const basisLabels: Record<string, string> = {
  biblical_text: "Lugar citado no texto bíblico",
  ancient_historical_source: "Identificação apoiada por fonte histórica antiga",
  archaeological_identification: "Identificação arqueológica",
  religious_tradition: "Identificação segundo tradição religiosa",
  local_tradition: "Identificação segundo tradição local",
  academic_consensus: "Identificação predominante na pesquisa acadêmica",
  scholarly_hypothesis: "Hipótese acadêmica",
  regional_marker: "Marcador regional aproximado",
  not_assessed: "Origem da identificação ainda não avaliada",
};

const sourceRoleLabels: Record<string, string> = {
  supports_location: "apoia a localização",
  documents_tradition: "documenta a tradição",
  supports_historical_context: "apoia o contexto histórico",
  alternative_hypothesis: "registra hipótese alternativa",
  context_only: "referência contextual",
  not_assessed: "papel da fonte não avaliado",
};

const sourceTypeLabels: Record<string, string> = {
  biblical_text: "Texto bíblico",
  ancient_literature: "Literatura antiga",
  historical_record: "Registro histórico",
  archaeology: "Fonte arqueológica",
  religious_tradition: "Tradição religiosa",
  local_tradition: "Tradição local",
  academic_research: "Pesquisa acadêmica",
  modern_reference: "Referência geográfica moderna",
  not_classified: "Natureza não classificada",
};

const confidence: Record<MapPoint["location_confidence"], string> = {
  high: "Localização bem estabelecida",
  approximate: "Localização aproximada",
  disputed: "Localização debatida",
  symbolic: "Representação simbólica",
};

export function BibleMapLeaflet({ routeData }: { routeData: BiblicalRoute }) {
  const points = routeData.points ?? [];
  if (!points.length) return <p className="notice">Não há coordenadas verificadas para exibir.</p>;

  const hasVisitOrder = points.some((point) => Number.isInteger(point.visit_order) && Number(point.visit_order) > 0);

  const positions = points.map(
    (point) => [point.latitude, point.longitude] as [number, number],
  );

  return (
    <div className="map-section">
      <div className="map-caption">
        <strong>{routeData.title}</strong>
        <span>{routeData.period}</span>
        <p>{routeData.description}</p>
      </div>

      <div className="map-frame">
        <MapContainer
          center={positions[0]}
          zoom={6}
          scrollWheelZoom={false}
          touchZoom
          doubleClickZoom
          dragging
          className="leaflet-map"
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          <FitRoute points={points} />
          {routeData.route_is_schematic && points.length > 1 && (
            <Polyline
              positions={positions}
              pathOptions={{ color: "#b7791f", weight: 4, dashArray: "8 7" }}
            />
          )}
          {points.map((point) => (
            <CircleMarker
              key={point.id}
              center={[point.latitude, point.longitude]}
              radius={point.visit_order ? 12 : 7}
              pathOptions={{ color: "#7c2d12", fillColor: "#f59e0b", fillOpacity: 0.9 }}
            >
              {point.visit_order && <Tooltip permanent direction="center" className="map-visit-number" opacity={1}>{point.visit_order}</Tooltip>}
              <Popup>
                <strong>{point.visit_order ? `${point.visit_order}. ` : ""}{point.modern_name || point.name}</strong>
                <p><em>Identificação bíblica: {point.name}</em></p>
                {point.modern_region && <p>{point.modern_region}</p>}
                {point.passage && <p>Referência: {point.passage}</p>}
                {point.note && <p>{point.note}</p>}
                {point.identification_basis && <p><strong>{basisLabels[point.identification_basis] || point.identification_basis}</strong></p>}
                <em>{confidence[point.location_confidence]}</em>
              </Popup>
            </CircleMarker>
          ))}
        </MapContainer>
      </div>

      <p className="map-warning">
        {routeData.description} As coordenadas são aproximadas quando indicado. {routeData.route_is_schematic ? "A linha tracejada é apenas esquemática e não representa estradas antigas comprovadas." : "Os marcadores não estão conectados por linhas."} Mapa-base: OpenStreetMap.
      </p>

      {hasVisitOrder && <p className="map-warning">A numeração indica a ordem das visitas conforme a sequência narrativa identificada; não representa uma rota física nem o traçado do deslocamento.</p>}
      <ol className="stop-list">
        {points.map((point) => (
          <li key={point.id}>
            <b>{point.visit_order ? `${point.visit_order}. ` : ""}{point.modern_name || point.name}</b>
            <span>Referência antiga: {point.name}</span>
            {point.modern_region && <span>Localização atual: {point.modern_region}</span>}
            {point.passage && <span>{point.passage}</span>}
            {point.note && <p>{point.note}</p>}
            {point.identification_basis && <small><strong>{basisLabels[point.identification_basis] || point.identification_basis}</strong></small>}
            <small>{confidence[point.location_confidence]}</small>
            {point.sources && point.sources.length > 0 && <div className="map-source-list"><strong>Fontes e identificação</strong><ul>{point.sources.map((source) => <li key={source.url}><a href={source.url} target="_blank" rel="noreferrer">{source.label}</a>{source.note && <small> — {source.note}</small>}{source.source_type && <small> · Natureza: {sourceTypeLabels[source.source_type] || source.source_type}</small>}{source.evidence_role && <small> · Papel: {sourceRoleLabels[source.evidence_role] || source.evidence_role}</small>}</li>)}</ul></div>}
          </li>
        ))}
      </ol>
    </div>
  );
}
