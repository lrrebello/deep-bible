export type LocationConfidence = "high" | "approximate" | "disputed" | "symbolic";
export interface MapSource {
  label: string;
  url: string;
  note?: string | null;
}
export interface MapPoint {
  id: string;
  name: string;
  modern_name?: string | null;
  modern_region?: string | null;
  latitude: number;
  longitude: number;
  passage?: string | null;
  note?: string | null;
  visit_order?: number | null;
  location_confidence: LocationConfidence;
  sources?: MapSource[];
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
