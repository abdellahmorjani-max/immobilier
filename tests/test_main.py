import os

import pytest
from httpx import ASGITransport, AsyncClient


os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

from app.main import app, get_current_user, ml_service  # noqa: E402
from app.models import User  # noqa: E402


@pytest.mark.asyncio
async def test_predict_returns_200_and_numeric_price(monkeypatch: pytest.MonkeyPatch) -> None:
    def override_get_current_user() -> User:
        return User(
            id=1,
            email="test@example.com",
            hashed_password="hashed",
            full_name="Test User",
            budget=100000.0,
        )

    app.dependency_overrides[get_current_user] = override_get_current_user

    monkeypatch.setattr(ml_service, "model", object())
    monkeypatch.setattr(ml_service, "predict", lambda data: 250000.0)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post(
            "/predict",
            json={
                "surface": 85.0,
                "ville": "Casablanca",
                "chambres": 3,
            },
            headers={"Authorization": "Bearer fake-token"},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert isinstance(body["estimated_price"], (int, float))
