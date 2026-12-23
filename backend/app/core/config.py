from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Valores de exemplo que já circularam no repositório/README. Se um deles
# estiver no .env, é sinal de que o segredo nunca foi trocado: recusar subir
# é melhor do que subir "inseguro em silêncio" (P0 de segurança).
_PLACEHOLDER_SECRETS = {
    "CHANGE-ME-BEFORE-DEPLOYMENT-USE-A-LONG-RANDOM-SECRET",
    "troque-por-uma-chave-aleatoria-longa",
    "gere-uma-chave-aleatoria-longa-e-exclusiva",
    "changeme",
    "secret",
}

_MIN_SECRET_LENGTH = 32


class Settings(BaseSettings):
    app_name: str = "Bereia — Bíblia em Profundidade API"
    api_v1_prefix: str = "/api/v1"
    frontend_origin: str = "http://localhost:3000"
    # Origens extras de CORS, separadas por vírgula (ex.: o domínio HTTPS de
    # produção). Sem isto, só frontend_origin + localhost são aceitos.
    cors_origins: str = ""
    # Acesso pela rede local (celular em casa, IP 192.168.x.x:3000) só com
    # opt-in explícito no .env; em produção fica desligado.
    cors_allow_lan: bool = False
    # Sem padrões inseguros: os dois precisam vir do backend/.env.
    database_url: str = ""
    secret_key: str = ""
    access_token_minutes: int = 720
    ai_encryption_key: str = ""
    # Rate limit de autenticação (contador em memória, instância única).
    auth_login_max_failures: int = 5
    auth_login_window_minutes: int = 15
    auth_register_max_attempts: int = 20
    auth_register_window_minutes: int = 60
    # Recuperação de senha: pedidos de "esqueci minha senha" por IP+e-mail
    # e tentativas de usar um link, por IP (resposta sempre neutra).
    auth_password_reset_max_attempts: int = 5
    auth_password_reset_window_minutes: int = 60
    # Validade do link: curto no e-mail; o gerado pelo administrador dura
    # mais para dar tempo de entregar à pessoa, mas continua uso único.
    password_reset_token_minutes: int = 60
    admin_password_reset_token_minutes: int = 1440
    # URL pública do frontend para montar o link do e-mail (ex.:
    # https://bereia.exemplo.org). Sem ela, usa FRONTEND_ORIGIN.
    public_frontend_url: str = ""
    # SMTP opcional para enviar o link de redefinição. Sem SMTP_HOST e
    # SMTP_FROM, nenhum e-mail sai e a recuperação é pelo link gerado na
    # Administração. A senha do SMTP mora só no backend/.env do servidor.
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: SecretStr = SecretStr("")
    smtp_from: str = ""
    smtp_use_tls: bool = True
    smtp_use_ssl: bool = False
    smtp_timeout_seconds: int = 10

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @model_validator(mode="after")
    def _require_secrets(self) -> "Settings":
        problems: list[str] = []
        if not self.database_url.strip():
            problems.append(
                "DATABASE_URL não configurada. Defina a URL do PostgreSQL em backend/.env "
                "(veja backend/.env.example)."
            )
        secret = self.secret_key.strip()
        if not secret:
            problems.append(
                "SECRET_KEY não configurada. Gere uma com: "
                "python3 -c \"import secrets; print(secrets.token_urlsafe(48))\" "
                "e coloque em backend/.env."
            )
        elif secret in _PLACEHOLDER_SECRETS:
            problems.append(
                "SECRET_KEY ainda é o valor de exemplo do repositório. Gere uma exclusiva com: "
                "python3 -c \"import secrets; print(secrets.token_urlsafe(48))\" "
                "e coloque em backend/.env. Atenção: trocar a SECRET_KEY invalida os logins "
                "atuais e, se AI_ENCRYPTION_KEY estiver vazia, as chaves de IA já cadastradas "
                "não serão descriptografadas — nesse caso, copie antes a SECRET_KEY antiga "
                "para AI_ENCRYPTION_KEY ou recadastre os provedores."
            )
        elif len(secret) < _MIN_SECRET_LENGTH:
            problems.append(
                f"SECRET_KEY curta demais ({len(secret)} caracteres; mínimo {_MIN_SECRET_LENGTH}). "
                "Gere uma com: python3 -c \"import secrets; print(secrets.token_urlsafe(48))\" "
                "e coloque em backend/.env."
            )
        if problems:
            raise ValueError(
                "Configuração insegura/incompleta — a API não vai subir assim:\n- "
                + "\n- ".join(problems)
            )
        return self

    @property
    def allowed_cors_origins(self) -> list[str]:
        origins = [self.frontend_origin.strip().rstrip("/"), "http://127.0.0.1:3000"]
        for extra in self.cors_origins.split(","):
            extra = extra.strip().rstrip("/")
            if extra and extra not in origins:
                origins.append(extra)
        return [o for o in origins if o]

    @property
    def public_base_url(self) -> str:
        """Base pública do frontend (link do e-mail de redefinição)."""
        return (self.public_frontend_url.strip() or self.frontend_origin.strip()).rstrip("/")


settings = Settings()
