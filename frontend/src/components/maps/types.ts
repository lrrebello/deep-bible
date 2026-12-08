export type BiblicalMapPlace = {
  id: string;
  name: string;
  modernName?: string;
  latitude: number;
  longitude: number;
  description: string;
  references: string[];
  certainty: "high" | "medium" | "disputed";
};

export type BiblicalMapRoute = {
  id: string;
  title: string;
  description: string;
  places: BiblicalMapPlace[];
};
