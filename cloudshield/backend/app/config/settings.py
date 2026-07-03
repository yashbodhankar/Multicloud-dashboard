from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    project_name: str = Field(default="CloudShield", alias="PROJECT_NAME")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    api_prefix: str = Field(default="/api", alias="API_PREFIX")
    api_version: str = Field(default="1.0.0", alias="API_VERSION")

    jwt_secret: str = Field(default="change_me", alias="JWT_SECRET")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_access_token_expire_minutes: int = Field(default=30, alias="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")
    jwt_refresh_token_expire_days: int = Field(default=30, alias="JWT_REFRESH_TOKEN_EXPIRE_DAYS")
    password_reset_token_expire_hours: int = Field(default=2, alias="PASSWORD_RESET_TOKEN_EXPIRE_HOURS")
    email_verification_token_expire_hours: int = Field(default=24, alias="EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS")

    mongo_uri: str = Field(default="mongodb://mongo:27017/cloudshield", alias="MONGO_URI")
    redis_url: str = Field(default="redis://redis:6379/0", alias="REDIS_URL")

    celery_broker_url: str = Field(default="redis://redis:6379/1", alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(default="redis://redis:6379/2", alias="CELERY_RESULT_BACKEND")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
