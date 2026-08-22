import pytest
from pydantic import ValidationError

from datawiki_intelligence.config import Settings


def test_mock_auth_is_local_only() -> None:
    with pytest.raises(ValidationError, match="mock authentication"):
        Settings(environment="production", auth_mode="mock")


def test_production_accepts_entra_auth() -> None:
    settings = Settings(
        environment="production",
        auth_mode="entra",
        knowledge_source_mode="repository",
    )

    assert settings.auth_mode == "entra"


def test_production_rejects_synthetic_knowledge() -> None:
    with pytest.raises(ValidationError, match="synthetic knowledge"):
        Settings(environment="production", auth_mode="entra", knowledge_source_mode="synthetic")
