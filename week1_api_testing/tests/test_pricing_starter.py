import pytest
from fastapi.testclient import TestClient

from week1_api_testing.app import app, reset_state

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_state():
    """Ensure every test starts from clean in-memory coupon/order data."""
    reset_state()


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.parametrize(
    "amount, expected_reduction, expected_final",
    [
        (50.0, 0.0, 50.0),
        (120.0, 20.0, 100.0),
    ],
)
def test_basic_price_calculation(amount, expected_reduction, expected_final):
    response = client.post(
        "/api/price/calculate",
        json={"amount": amount, "is_vip": False},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["full_reduction"] == expected_reduction
    assert body["final_amount"] == expected_final


def test_order_consumes_coupon_once():
    first = client.post(
        "/api/orders",
        json={
            "user_id": "user_001",
            "amount": 150.0,
            "is_vip": False,
            "coupon_code": "SAVE10",
        },
    )
    assert first.status_code == 201
    assert first.json()["final_amount"] == 120.0

    # Reusing the same coupon should be rejected with 409 Conflict
    second = client.post(
        "/api/orders",
        json={
            "user_id": "user_001",
            "amount": 150.0,
            "is_vip": False,
            "coupon_code": "SAVE10",
        },
    )
    assert second.status_code == 409
