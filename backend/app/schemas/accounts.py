from datetime import date

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.services.accounts import validate_date_of_birth


class _DateOfBirthMixin(BaseModel):
    """Data de nascimento opcional: só sugere a faixa da biblioteca."""

    date_of_birth: date | None = None

    @field_validator("date_of_birth")
    @classmethod
    def _check_date_of_birth(cls, value: date | None) -> date | None:
        return validate_date_of_birth(value)


class RegisterRequest(_DateOfBirthMixin):
    email: EmailStr
    display_name: str = Field(min_length=2, max_length=160)
    password: str = Field(min_length=10, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ProfileUpdateRequest(_DateOfBirthMixin):
    """PATCH /auth/me: campo ausente não muda; date_of_birth nulo apaga."""

    display_name: str | None = Field(default=None, min_length=2, max_length=160)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=20, max_length=200)
    new_password: str = Field(min_length=10, max_length=128)


class UserResponse(BaseModel):
    id: int
    email: str
    display_name: str
    approval_status: str | None = None
    roles: list[str]
    # Só do próprio usuário (login e /me); nunca em lista pública/admin.
    date_of_birth: date | None = None
    audience_age_group: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
