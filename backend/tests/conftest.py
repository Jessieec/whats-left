"""Shared test setup. pytest loads this file automatically before any test."""

import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.fixture(autouse=True)
def use_mock_provider(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "mock")


@pytest.fixture
def client():
    """Calls the API in-process, without starting a real server."""
    return TestClient(app)
