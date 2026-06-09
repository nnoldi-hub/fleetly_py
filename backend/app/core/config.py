from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Aplicație
    APP_ENV: str = "development"
    APP_SECRET_KEY: str = "change_me"
    DEBUG: bool = True

    # PostgreSQL
    DATABASE_URL: str = "postgresql+asyncpg://fleetly:fleetly_dev_password@postgres:5432/fleetly"

    # Redis
    REDIS_URL: str = "redis://:redis_dev_password@redis:6379/0"

    # Celery
    CELERY_BROKER_URL: str = "amqp://fleetly:rabbitmq_dev_password@rabbitmq:5672//"
    CELERY_RESULT_BACKEND: str = "redis://:redis_dev_password@redis:6379/1"

    # JWT
    JWT_SECRET_KEY: str = "change_me"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    FRONTEND_URL: str = "http://localhost:3000"

    # Email
    EMAIL_FROM: str = "noreply@fleetly.ro"
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""

    # Sentry (opțional — erori în producție)
    SENTRY_DSN: str = ""


settings = Settings()
