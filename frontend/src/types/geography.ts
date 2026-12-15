export type LocationConfidence = "high" | "approximate" | "disputed" | "symbolic";
export type IdentificationBasis =
  | "biblical_text" | "ancient_historical_source" | "archaeological_identification"
  | "religious_tradition" | "local_tradition" | "academic_consensus"
  | "scholarly_hypothesis" | "regional_marker" | "not_assessed";
export type GeographicRole =
  | "narrative_setting" | "mentioned_place" | "historical_reference"
  | "symbolic_reference" | "context_place";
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
  /** Texto do versículo/trecho da etapa, quando o backend o fornece. */
  verse_text?: string | null;
  note?: string | null;
  visit_order?: number | null;
  location_confidence: LocationConfidence;
  identification_basis?: IdentificationBasis;
  geographic_role?: GeographicRole | string | null;
  /**
   * Raio (metros) da área provável quando a localização não é um ponto exato
   * (approximate/disputed/symbolic). Sem este campo, o frontend deriva um
   * raio honesto da confiança: approximate 3000, disputed 8000, symbolic 15000.
   */
  uncertainty_radius_m?: number | null;
  /**
   * Distância da etapa anterior (km) e tempo estimado a pé (horas), quando o
   * backend os fornece. Sem eles, o frontend calcula a distância em linha
   * reta (haversine) e estima o tempo a ~4,5 km/h, rotulando como estimativa.
   */
  distance_from_previous_km?: number | null;
  walking_hours_from_previous?: number | null;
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
