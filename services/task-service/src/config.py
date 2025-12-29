# [T006] Task Service Configuration
# Environment-based settings using Pydantic

from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings from environment variables"""

    # Service Info
    SERVICE_NAME: str = "task-service"
    SERVICE_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8001
    DEBUG: bool = False
    RELOAD: bool = False

    # Database
    DATABASE_HOST: str = "localhost"
    DATABASE_PORT: int = 5432
    DATABASE_NAME: str = "neondb"
    DATABASE_USER: str = "neondb_owner"
    DATABASE_PASSWORD: str = "password"
    DATABASE_SCHEMA: str = "tasks_schema"

    @property
    def DATABASE_URL(self) -> str:
        """Construct PostgreSQL connection string"""
        return (
            f"postgresql://{self.DATABASE_USER}:{self.DATABASE_PASSWORD}@"
            f"{self.DATABASE_HOST}:{self.DATABASE_PORT}/{self.DATABASE_NAME}"
        )

    # Kafka / Dapr
    KAFKA_BROKERS: str = "localhost:9092"
    DAPR_HOST: str = "localhost"
    DAPR_PORT: int = 3500
    DAPR_GRPC_PORT: int = 50001
    DAPR_PUBSUB_NAME: str = "kafka-pubsub"
    DAPR_STATE_STORE: str = "postgres-state"

    # Event Topics
    KAFKA_TOPIC_TASKS: str = "task-events"
    KAFKA_TOPIC_REMINDERS: str = "reminders"
    KAFKA_TOPIC_UPDATES: str = "task-updates"
    KAFKA_TOPIC_AUDIT: str = "audit-events"

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    # Security
    JWT_SECRET: str = "change-me-in-production"
    JWT_EXPIRATION_HOURS: int = 24

    # API
    API_TITLE: str = "Task Service"
    API_DESCRIPTION: str = "Task CRUD and recurring task management"
    API_VERSION: str = "0.1.0"

    # Feature Flags
    ENABLE_REMINDERS: bool = True
    ENABLE_RECURRING: bool = True
    ENABLE_AUDIT: bool = True
    ENABLE_DAPR_JOBS_API: bool = True

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
