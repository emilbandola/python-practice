from fastapi.testclient import TestClient
import api

client = TestClient(api.app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "payout-api"}


def test_create_and_list_payouts(tmp_path, monkeypatch):
    test_db = str(tmp_path / "test_api_payouts.db")
    monkeypatch.setattr(api, "DB_NAME", test_db)

    post_res = client.post(
        "/payouts",
        json={"platform": "Outlier AI", "usd_amount": 50.0, "exchange_rate": 58.0},
    )
    assert post_res.status_code == 201
    assert post_res.json()["php_amount"] == 2900.0

    get_res = client.get("/payouts")
    assert get_res.status_code == 200
    data = get_res.json()
    assert data["count"] == 1
    assert data["payouts"][0]["platform"] == "Outlier AI"


def test_create_payout_negative_amount(tmp_path, monkeypatch):
    test_db = str(tmp_path / "test_api_payouts.db")
    monkeypatch.setattr(api, "DB_NAME", test_db)

    response = client.post(
        "/payouts",
        json={"platform": "Outlier AI", "usd_amount": -10.0},
    )
    assert response.status_code == 400
    assert "negative" in response.json()["detail"].lower()


def test_create_payout_invalid_type():
    response = client.post(
        "/payouts",
        json={"platform": "Outlier AI", "usd_amount": "not-a-number"},
    )
    assert response.status_code == 422