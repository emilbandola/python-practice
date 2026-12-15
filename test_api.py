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


def test_payout_summary(tmp_path, monkeypatch):
    test_db = str(tmp_path / "test_summary.db")
    monkeypatch.setattr(api, "DB_NAME", test_db)

    client.post("/payouts", json={"platform": "Outlier AI", "usd_amount": 50.0, "exchange_rate": 58.0})
    client.post("/payouts", json={"platform": "DataAnnotation", "usd_amount": 30.0, "exchange_rate": 58.0})

    response = client.get("/payouts/summary")
    assert response.status_code == 200
    assert response.json() == {
        "total_count": 2,
        "total_usd": 80.0,
        "total_php": 4640.0,
    }


def test_delete_payout_success(tmp_path, monkeypatch):
    test_db = str(tmp_path / "test_delete.db")
    monkeypatch.setattr(api, "DB_NAME", test_db)

    client.post("/payouts", json={"platform": "Outlier AI", "usd_amount": 25.0, "exchange_rate": 58.0})
    payout_id = client.get("/payouts").json()["payouts"][0]["id"]

    del_res = client.delete(f"/payouts/{payout_id}")
    assert del_res.status_code == 200
    assert del_res.json() == {"message": f"Payout {payout_id} deleted"}
    assert client.get("/payouts").json()["count"] == 0


def test_delete_payout_not_found(tmp_path, monkeypatch):
    test_db = str(tmp_path / "test_delete_404.db")
    monkeypatch.setattr(api, "DB_NAME", test_db)

    response = client.delete("/payouts/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Payout 999 not found"}


def test_update_payout_success(tmp_path, monkeypatch):
    test_db = str(tmp_path / "test_update.db")
    monkeypatch.setattr(api, "DB_NAME", test_db)

    client.post("/payouts", json={"platform": "Outlier AI", "usd_amount": 40.0, "exchange_rate": 58.0})
    payout_id = client.get("/payouts").json()["payouts"][0]["id"]

    put_res = client.put(
        f"/payouts/{payout_id}",
        json={"platform": "DataAnnotation", "usd_amount": 60.0, "exchange_rate": 58.0},
    )
    assert put_res.status_code == 200
    assert put_res.json()["php_amount"] == 3480.0

    updated_row = client.get("/payouts").json()["payouts"][0]
    assert updated_row["platform"] == "DataAnnotation"
    assert updated_row["usd_amount"] == 60.0


def test_update_payout_not_found(tmp_path, monkeypatch):
    test_db = str(tmp_path / "test_update_404.db")
    monkeypatch.setattr(api, "DB_NAME", test_db)

    response = client.put(
        "/payouts/999",
        json={"platform": "Outlier AI", "usd_amount": 50.0, "exchange_rate": 58.0},
    )
    assert response.status_code == 404
    assert response.json() == {"detail": "Payout 999 not found"}


def test_update_payout_negative_amount(tmp_path, monkeypatch):
    test_db = str(tmp_path / "test_update_400.db")
    monkeypatch.setattr(api, "DB_NAME", test_db)

    response = client.put(
        "/payouts/1",
        json={"platform": "Outlier AI", "usd_amount": -20.0},
    )
    assert response.status_code == 400


def test_serve_dashboard():
    response = client.get("/")
    assert response.status_code == 200
    assert "Freelance Payout Tracker" in response.text
