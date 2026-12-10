from typing import Literal
from pydantic import BaseModel, Field


class MapPoint(BaseModel):
    id: str
    name: str
    modern_name: str | None = None
    modern_region: str | None = None
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    passage: str | None = None
    note: str | None = None
    location_confidence: Literal["high", "approximate", "disputed", "symbolic"] = "approximate"


class BiblicalRoute(BaseModel):
    id: str
    title: str
    description: str
    period: str
    passage_references: list[str]
    route_is_schematic: bool = True
    points: list[MapPoint]
