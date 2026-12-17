from typing import Any
from pydantic import BaseModel, Field, model_validator


class PassageSelection(BaseModel):
    book_id: int = Field(gt=0)
    chapter_start: int = Field(gt=0)
    verse_start: int = Field(gt=0)
    chapter_end: int = Field(gt=0)
    verse_end: int = Field(gt=0)

    @model_validator(mode="after")
    def validate_range(self):
        if (self.chapter_end, self.verse_end) < (self.chapter_start, self.verse_start):
            raise ValueError("A passagem final não pode anteceder a passagem inicial.")
        return self


class StudyIdentityRequest(BaseModel):
    version_code: str | None = Field(default=None, max_length=30)
    methodology_version: str = Field(default="1", max_length=40)
    prompt_version: str = Field(default="1", max_length=40)
    theological_scope: dict[str, Any] = Field(default_factory=dict)
    passages: list[PassageSelection] = Field(min_length=1)


class StudyDraftRequest(StudyIdentityRequest):
    title: str = Field(min_length=2, max_length=250)
    passage_label: str = Field(min_length=2, max_length=500)
    content: dict[str, Any] = Field(default_factory=dict)
    generated_by_model: str | None = Field(default=None, max_length=160)


class ReviewRequest(BaseModel):
    decision: str = Field(pattern=r"^(approved|changes_requested|rejected|comment)$")
    comments: str | None = Field(default=None, max_length=10000)
    specialty_slug: str | None = Field(default=None, max_length=80)


class RoleAssignmentRequest(BaseModel):
    role_slug: str = Field(min_length=2, max_length=60)


class ApprovalRequest(BaseModel):
    decision: str = Field(pattern="^(approved|rejected)$")
    # Papel concedido ao aprovar. Padrão seguro: Leitor, sem geração de IA.
    role_slug: str = Field(default="reader", min_length=2, max_length=60)


class SpecialtyAssignmentRequest(BaseModel):
    specialty_slug: str = Field(min_length=2, max_length=80)


class NoteRequest(BaseModel):
    note_title: str | None = Field(default=None, max_length=180)
    note_content: str = Field(min_length=1, max_length=30000)


class SuggestionRequest(BaseModel):
    suggestion: str = Field(min_length=10, max_length=12000)
