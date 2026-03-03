"""Application configuration using Pydantic Settings."""

import os
import secrets
import warnings
from functools import lru_cache
from typing import Literal

from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Application
    app_name: str = "Agent Platform"
    app_version: str = "0.1.0"
    debug: bool = False
    environment: Literal["development", "staging", "production"] = "development"

    # API
    api_v1_prefix: str = "/api/v1"

    # Database - NO default value for security
    database_url: str = Field(default="", description="Database connection URL")
    database_echo: bool = False

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # JWT - NO default value for security
    jwt_secret_key: str = Field(
        default="",
        min_length=32,
        description="JWT secret key (min 32 characters)",
    )
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60
    jwt_refresh_token_expire_days: int = 7

    # Password hashing
    password_bcrypt_rounds: int = 12

    # Encryption key for API keys (32 bytes, base64 encoded)
    encryption_key: str = Field(
        default="",
        description="Fernet key for encrypting sensitive data",
    )

    def model_post_init(self, __context: object) -> None:
        """Validate security-critical settings after initialization."""
        object.__setattr__(self, '_validated', True)
        self._validate_security_settings()

    def _validate_security_settings(self) -> None:
        """Validate that security-critical settings are properly configured."""
        is_dev_default = False

        # Check JWT secret key
        if not self.jwt_secret_key:
            if self.environment == "development":
                # Generate a temporary key for development
                self.jwt_secret_key = secrets.token_urlsafe(32)
                warnings.warn(
                    "JWT_SECRET_KEY not set. Using temporary key for development. "
                    "Set JWT_SECRET_KEY environment variable for production.",
                    UserWarning,
                    stacklevel=2,
                )
            else:
                raise ValueError(
                    "JWT_SECRET_KEY environment variable is required in non-development "
                    "environments. Generate a secure key with: python -c \"import secrets; "
                    "print(secrets.token_urlsafe(32))\""
                )
        elif self.jwt_secret_key == "your-super-secret-key-change-in-production":
            if self.environment == "production":
                raise ValueError(
                    "JWT_SECRET_KEY is using the insecure default value. "
                    "Set a secure JWT_SECRET_KEY environment variable for production."
                )
            warnings.warn(
                "JWT_SECRET_KEY is using the insecure default value. "
                "Set a secure key for production.",
                UserWarning,
                stacklevel=2,
            )
            is_dev_default = True

        # Check database URL
        if not self.database_url:
            if self.environment == "development":
                self.database_url = (
                    "postgresql+asyncpg://postgres:postgres@localhost:5432/"
                    "agent_platform"
                )
                warnings.warn(
                    "DATABASE_URL not set. Using local development database. "
                    "Set DATABASE_URL environment variable for production.",
                    UserWarning,
                    stacklevel=2,
                )
            else:
                raise ValueError(
                    "DATABASE_URL environment variable is required in non-development "
                    "environments."
                )
        elif "postgres:postgres" in self.database_url and self.environment == "production":
            raise ValueError(
                "DATABASE_URL contains insecure default credentials for production. "
                "Use secure credentials in the connection string."
            )

        # Check encryption key for API keys
        if not self.encryption_key:
            if self.environment == "development":
                # Generate a temporary key for development
                from cryptography.fernet import Fernet
                self.encryption_key = Fernet.generate_key().decode()
                warnings.warn(
                    "ENCRYPTION_KEY not set. Using temporary key for development. "
                    "Set ENCRYPTION_KEY environment variable for production.",
                    UserWarning,
                    stacklevel=2,
                )
            else:
                raise ValueError(
                    "ENCRYPTION_KEY environment variable is required in non-development "
                    "environments. Generate a key with: python -c \"from cryptography.fernet "
                    "import Fernet; print(Fernet.generate_key().decode())\""
                )

        return None


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()