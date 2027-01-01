"""
FlowDesk Workflow Service - Configuration
"""
from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Application
    environment: str = Field(default="development", validation_alias="ENVIRONMENT")
    app_name: str = "FlowDesk Workflow Service"
    app_version: str = "1.0.0"
    debug: bool = Field(default=False, validation_alias="DEBUG")
    
    # API
    api_host: str = Field(default="0.0.0.0", validation_alias="WORKFLOW_API_HOST")
    api_port: int = Field(default=8000, validation_alias="WORKFLOW_API_PORT")
    api_prefix: str = "/api/v1"
    
    # CORS
    cors_origins: str = Field(
        default="http://localhost,http://localhost:3000,http://localhost:5173",
        validation_alias="WORKFLOW_CORS_ORIGINS"
    )
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from comma-separated string"""
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://workflow:workflow_password@localhost:5432/workflow_db",
        validation_alias="WORKFLOW_DATABASE_URL"
    )
    db_pool_size: int = Field(default=20, validation_alias="WORKFLOW_DB_POOL_SIZE")
    db_max_overflow: int = Field(default=10, validation_alias="WORKFLOW_DB_MAX_OVERFLOW")
    db_echo: bool = Field(default=False, validation_alias="SQL_ECHO")
    
    # Redis
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        validation_alias="WORKFLOW_REDIS_URL"
    )
    redis_stream_name: str = Field(
        default="flowdesk_events",
        validation_alias="WORKFLOW_REDIS_STREAM_NAME"
    )
    
    # JWT Authentication
    jwt_secret_key: str = Field(
        default="change-this-to-a-random-secret-key-in-production",
        validation_alias="WORKFLOW_JWT_SECRET_KEY"
    )
    jwt_algorithm: str = Field(default="HS256", validation_alias="WORKFLOW_JWT_ALGORITHM")
    jwt_expiry_minutes: int = Field(default=60, validation_alias="WORKFLOW_JWT_EXPIRY_MINUTES")
    refresh_token_expiry_days: int = Field(
        default=7,
        validation_alias="WORKFLOW_REFRESH_TOKEN_EXPIRY_DAYS"
    )
    
    # Microsoft Entra ID (Optional)
    entra_tenant_id: Optional[str] = Field(default=None, validation_alias="WORKFLOW_ENTRA_TENANT_ID")
    entra_client_id: Optional[str] = Field(default=None, validation_alias="WORKFLOW_ENTRA_CLIENT_ID")
    entra_client_secret: Optional[str] = Field(default=None, validation_alias="WORKFLOW_ENTRA_CLIENT_SECRET")
    
    @property
    def entra_configured(self) -> bool:
        """Check if Microsoft Entra ID is configured"""
        return all([self.entra_tenant_id, self.entra_client_id, self.entra_client_secret])
    
    # Rate Limiting
    rate_limit_per_minute: int = Field(
        default=100,
        validation_alias="WORKFLOW_RATE_LIMIT_PER_MINUTE"
    )
    rate_limit_burst: int = Field(default=20, validation_alias="WORKFLOW_RATE_LIMIT_BURST")
    
    # Approval Policies
    default_manager_approval_timeout_days: int = Field(
        default=3,
        validation_alias="WORKFLOW_DEFAULT_MANAGER_APPROVAL_TIMEOUT_DAYS"
    )
    default_finance_approval_timeout_days: int = Field(
        default=5,
        validation_alias="WORKFLOW_DEFAULT_FINANCE_APPROVAL_TIMEOUT_DAYS"
    )
    
    # File Upload
    max_file_size_mb: int = Field(default=10, validation_alias="WORKFLOW_MAX_FILE_SIZE_MB")
    allowed_file_types: str = Field(
        default="pdf,docx,xlsx,png,jpg,jpeg",
        validation_alias="WORKFLOW_ALLOWED_FILE_TYPES"
    )
    
    @property
    def allowed_file_types_list(self) -> List[str]:
        """Parse allowed file types from comma-separated string"""
        return [ft.strip().lower() for ft in self.allowed_file_types.split(",")]
    
    @property
    def max_file_size_bytes(self) -> int:
        """Convert max file size to bytes"""
        return self.max_file_size_mb * 1024 * 1024
    
    # Logging
    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")
    
    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        v_upper = v.upper()
        if v_upper not in valid_levels:
            raise ValueError(f"log_level must be one of {valid_levels}")
        return v_upper
    
    # OpenTelemetry
    otel_endpoint: Optional[str] = Field(
        default=None,
        validation_alias="OTEL_EXPORTER_OTLP_ENDPOINT"
    )
    
    @property
    def otel_enabled(self) -> bool:
        """Check if OpenTelemetry is configured"""
        return self.otel_endpoint is not None
    
    # Prometheus
    prometheus_port: int = Field(default=9090, validation_alias="PROMETHEUS_PORT")
    
    # Feature Flags
    load_seed_data: bool = Field(default=True, validation_alias="LOAD_SEED_DATA")


# Global settings instance
settings = Settings()
