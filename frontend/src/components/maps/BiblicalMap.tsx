"use client";

import { MapContainer, Marker, Polyline, Popup, TileLayer, useMap } from "react-leaflet";
import L from "leaflet";
import { useEffect } from "react";
import type { BiblicalMapRoute } from "./types";

type Props = {
  route: BiblicalMapRoute;
  height?: string;
};

const markerIcon = new L.Icon({
  iconUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png",
  iconRetinaUrl:
    "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png",
  shadowUrl:
    "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

function FitRoute({ route }: { route: BiblicalMapRoute }) {
  const map = useMap();

  useEffect(() => {
    if (route.places.length === 0) return;
    const bounds = L.latLngBounds(
      route.places.map((place) => [place.latitude, place.longitude] as [number, number]),
    );
    map.fitBounds(bounds, { padding: [36, 36] });
  }, [map, route]);

  return null;
}

function certaintyLabel(value: BiblicalMapRoute["places"][number]["certainty"]) {
  if (value === "high") return "Localização bem estabelecida";
  if (value === "medium") return "Localização provável";
  return "Localização discutida";
}

export default function BiblicalMap({ route, height = "520px" }: Props) {
  const positions = route.places.map(
    (place) => [place.latitude, place.longitude] as [number, number],
  );

  return (
    <section className="space-y-3">
      <header>
        <h2 className="text-xl font-semibold">{route.title}</h2>
        <p className="text-sm text-slate-600">{route.description}</p>
      </header>

      <div className="overflow-hidden rounded-xl border border-slate-200">
        <MapContainer
          center={positions[0] ?? [35, 32]}
          zoom={5}
          scrollWheelZoom
          style={{ height, width: "100%" }}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          <FitRoute route={route} />
          {positions.length > 1 && <Polyline positions={positions} />}
          {route.places.map((place, index) => (
            <Marker
              key={place.id}
              position={[place.latitude, place.longitude]}
              icon={markerIcon}
            >
              <Popup>
                <div className="max-w-64 space-y-1">
                  <strong>
                    {index + 1}. {place.name}
                  </strong>
                  {place.modernName && <p>{place.modernName}</p>}
                  <p>{place.description}</p>
                  <p>
                    <strong>Referências:</strong> {place.references.join(", ")}
                  </p>
                  <p>
                    <em>{certaintyLabel(place.certainty)}</em>
                  </p>
                </div>
              </Popup>
            </Marker>
          ))}
        </MapContainer>
      </div>
      <p className="text-xs text-slate-500">
        Mapa ilustrativo. As linhas representam uma sequência geral, não uma
        reconstrução exata do caminho percorrido. Coordenadas e identificações
        devem ser revisadas conforme as fontes históricas utilizadas no estudo.
      </p>
    </section>
  );
}
