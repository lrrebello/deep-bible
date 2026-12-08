from typing import Literal
from pydantic import BaseModel


class CommentaryEntry(BaseModel):
    id: str
    passage: str
    author: str
    work_title: str
    tradition: str
    content_type: Literal["editorial_summary", "direct_quote", "paraphrase"]
    content: str
    source_reference: str
    source_status: Literal["verified", "needs_verification", "illustrative"]
    interpretive_position: str
    editorial_note: str | None = None
