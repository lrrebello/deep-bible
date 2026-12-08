export type LocationConfidence = "high" | "approximate" | "disputed" | "symbolic";
export interface MapPoint {
  id: string;
  name: string;
  latitude: number;
  longitude: number;
  passage?: string | null;
  note?: string | null;
  location_confidence: LocationConfidence;
}
export interface BiblicalRoute {
  id: string;
  title: string;
  description: string;
  period: string;
  passage_references: string[];
  route_is_schematic: boolean;
  points: MapPoint[];
}
