from typing import Literal
from pydantic import BaseModel, Field


class MapSource(BaseModel):
    label: str
    url: str
    note: str | None = None
    source_type: Literal[
        "biblical_text", "ancient_literature", "historical_record",
        "archaeology", "religious_tradition", "local_tradition",
        "academic_research", "modern_reference", "not_classified"
    ] = "not_classified"
    evidence_role: Literal[
        "supports_location", "documents_tradition", "supports_historical_context",
        "alternative_hypothesis", "context_only", "not_assessed"
    ] = "not_assessed"


class MapPoint(BaseModel):
    id: str
    name: str
    modern_name: str | None = None
    modern_region: str | None = None
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    passage: str | None = None
    note: str | None = None
    visit_order: int | None = Field(default=None, ge=1)
    # Raio editorial da área possível já desenhada pelo mapa. Só preencher
    # quando a incerteza real é maior que o padrão da confiança; o centro
    # continua sendo referência visual, não ponto exato.
    uncertainty_radius_m: int | None = Field(default=None, ge=0)
    location_confidence: Literal["high", "approximate", "disputed", "symbolic"] = "approximate"
    identification_basis: Literal[
        "biblical_text", "ancient_historical_source", "archaeological_identification",
        "religious_tradition", "local_tradition", "academic_consensus",
        "scholarly_hypothesis", "regional_marker", "not_assessed"
    ] = "not_assessed"
    sources: list[MapSource] = Field(default_factory=list)


class BiblicalRoute(BaseModel):
    id: str
    title: str
    description: str
    period: str
    passage_references: list[str]
    route_is_schematic: bool = True
    points: list[MapPoint]
