from pydantic_settings import BaseSettings, SettingsConfigDict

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
    if settings.allow_public_registration:
        raise RuntimeError("Public registration must remain disabled in production")
    if "*" in settings.cors_origin_list:
        raise RuntimeError("Wildcard CORS origins are not allowed in production")
