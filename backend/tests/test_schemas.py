"""Schema tests ensure boundaries reject malformed input before business logic runs."""

import pytest
from pydantic import ValidationError

from app.schemas.auth import RegisterRequest
from app.schemas.tools import RagToolInput


def test_register_schema_valid() -> None:
    payload = RegisterRequest(email="test@example.com", password="longpassword")
    assert payload.email == "test@example.com"


def test_register_schema_invalid_email() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(email="not-an-email", password="longpassword")


def test_rag_tool_invalid_query() -> None:
    with pytest.raises(ValidationError):
        RagToolInput(query="a")
