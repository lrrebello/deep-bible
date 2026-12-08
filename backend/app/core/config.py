from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Bíblia em Profundidade API"
    api_v1_prefix: str = "/api/v1"
    frontend_origin: str = "http://localhost:3000"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/biblia_em_profundidade"
    secret_key: str = "CHANGE-ME-BEFORE-DEPLOYMENT-USE-A-LONG-RANDOM-SECRET"
    access_token_minutes: int = 720
    ai_encryption_key: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
