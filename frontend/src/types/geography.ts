export type LocationConfidence = "high" | "approximate" | "disputed" | "symbolic";
export type IdentificationBasis =
  | "biblical_text" | "ancient_historical_source" | "archaeological_identification"
  | "religious_tradition" | "local_tradition" | "academic_consensus"
  | "scholarly_hypothesis" | "regional_marker" | "not_assessed";
export interface MapSource {
  label: string;
  url: string;
  note?: string | null;
  source_type?: string;
  evidence_role?: string;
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
  identification_basis?: IdentificationBasis;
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
