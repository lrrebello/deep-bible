from pydantic import BaseModel


class Theme(BaseModel):
    title: str
    reference: str
    description: str


class TimelineEvent(BaseModel):
    label: str
    period: str
    note: str


class StudyResponse(BaseModel):
    id: str
    title: str
    subtitle: str
    reference: str
    summary: str
    themes: list[Theme]
    timeline: list[TimelineEvent]
    caveat: str
