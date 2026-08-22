from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="DATAWIKI_",
        extra="ignore",
    )

    environment: Literal["local", "development", "test", "production"] = "local"
    log_level: str = "INFO"
    auth_mode: Literal["mock", "entra"] = "mock"
    knowledge_source_mode: Literal["synthetic", "repository"] = "synthetic"
    repository_provider: Literal["github", "bitbucket"] = "github"
    authoritative_repository_url: str | None = None
    mirror_repository_url: str | None = None
    repository_branch: str = "main"
    repository_path_filter: str = "wiki/**/*.md"
    github_token: SecretStr | None = None
    bitbucket_token: SecretStr | None = None
    allowed_knowledge_classifications: list[str] = Field(
        default_factory=lambda: ["public", "internal"]
    )
    knowledge_index_path: str = "artifacts/knowledge-index.json"
    ingestion_dead_letter_path: str = "artifacts/ingestion-dead-letter.jsonl"
    repository_request_timeout_seconds: float = Field(default=30.0, gt=0, le=120)
    repository_max_retries: int = Field(default=3, ge=0, le=5)
    repository_max_concurrency: int = Field(default=8, ge=1, le=32)
    foundry_project_endpoint: str | None = None
    foundry_model_deployment_name: str | None = None
    search_endpoint: str | None = None
    search_index_name: str | None = None
    fabric_api_base_url: str = "https://api.fabric.microsoft.com"
    fabric_workspace_id: str | None = None
    fabric_data_agent_id: str | None = None
    power_bi_semantic_model_id: str | None = None
    power_bi_report_url: str | None = None
    applicationinsights_connection_string: str | None = None
    download_storage_account_url: str | None = None
    allowed_origins: list[str] = Field(default_factory=lambda: ["http://localhost:8000"])

    @model_validator(mode="after")
    def reject_mock_auth_outside_local(self) -> "Settings":
        if self.environment != "local" and self.auth_mode == "mock":
            raise ValueError("mock authentication is allowed only in the local environment")
        if self.environment == "production" and self.knowledge_source_mode == "synthetic":
            raise ValueError("synthetic knowledge is prohibited in production")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
