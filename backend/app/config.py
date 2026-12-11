from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

class Settings(BaseSettings):
    app_name: str = "BINA Platform"
    app_version: str = "1.0.0"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://bina:bina@db:5432/bina"
    jwt_secret_key: str = "CHANGE_ME_IN_PRODUCTION"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    cors_origins: str = "http://localhost:5173"
    allow_public_registration: bool = False
    smtp_enabled: bool = False
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 465
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""
    smtp_timeout_seconds: int = 8
    # Select "brevo" for HTTPS delivery, "smtp" for legacy SMTP, or "disabled".
    email_provider: str = "disabled"
    brevo_api_key: str = ""
    brevo_sender_email: str = ""
    brevo_sender_name: str = "BINA Platform"
    email_api_timeout_seconds: int = 10
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    @property
    def cors_origin_list(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

settings = Settings()
if settings.environment.lower() == "production":
    secret = settings.jwt_secret_key.strip()
    placeholders = {
        "CHANGE_ME_IN_PRODUCTION",
        "replace-with-a-long-random-secret",
        "your-secret-key",
        "change-me",
        "secret",
    }
    if secret in placeholders or len(secret) < 32:
        raise RuntimeError("Production requires a unique JWT_SECRET_KEY of at least 32 characters")
    if settings.jwt_algorithm not in {"HS256", "HS384", "HS512"}:
        raise RuntimeError("Production JWT algorithm must be a supported HMAC algorithm")
    if not 1 <= settings.access_token_expire_minutes <= 60:
        raise RuntimeError("Production access tokens must expire within 1 to 60 minutes")
    database = make_url(settings.database_url)
    # SQLAlchemy reports the legacy postgres:// URL scheme as backend "postgres".
    # database.py normalizes provider URLs to postgresql+psycopg before engine creation.
    if database.get_backend_name() not in {"postgresql", "postgres"}:
        raise RuntimeError("Production requires PostgreSQL")
    database_password = database.password or ""
    if len(database_password) < 24 or database_password.lower() in {"bina", "password", "postgres", "changeme", "change_me_use_a_unique_random_password"}:
        raise RuntimeError("Production requires a unique PostgreSQL password of at least 24 characters")
    if settings.allow_public_registration:
        raise RuntimeError("Public registration must remain disabled in production")
    if "*" in settings.cors_origin_list:
        raise RuntimeError("Wildcard CORS origins are not allowed in production")
