from typing import Literal
from pydantic import BaseModel, Field


class MapSource(BaseModel):
    label: str
    url: str
    note: str | None = None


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
    location_confidence: Literal["high", "approximate", "disputed", "symbolic"] = "approximate"
    sources: list[MapSource] = Field(default_factory=list)


class BiblicalRoute(BaseModel):
    id: str
    title: str
    description: str
    period: str
    passage_references: list[str]
    route_is_schematic: bool = True
    points: list[MapPoint]
