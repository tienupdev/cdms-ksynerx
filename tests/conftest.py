"""Setup `conftest.py` for running test cases with `pytest`."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient


@pytest.fixture
def client() -> TestClient:
    app = FastAPI()
    return TestClient(app, raise_server_exceptions=False)
