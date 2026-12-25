import os
from fastapi.responses import FileResponse
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from payout_calculator import calculate_php_payout
from payout_db import delete_payout, get_all_payouts, get_payout_summary, init_db, save_payout, update_payout

app = FastAPI()
DB_NAME = os.getenv("PAYOUT_DB_PATH", "payouts.db")


class PayoutCreate(BaseModel):
    platform: str
    usd_amount: float
    exchange_rate: float = 58.0


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "payout-api"}


@app.get("/")
def serve_dashboard():
    return FileResponse("index.html")


@app.get("/payouts")
def list_payouts():
    init_db(DB_NAME)
    rows = get_all_payouts(DB_NAME)
    payouts = []
    for row in rows:
        payouts.append({
            "id": row[0],
            "platform": row[1],
            "usd_amount": row[2],
            "php_amount": row[3],
            "created_at": row[4],
        })
    return {"count": len(payouts), "payouts": payouts}


@app.post("/payouts", status_code=201)
def create_payout(payload: PayoutCreate):
    try:
        php_amount = calculate_php_payout(payload.usd_amount, payload.exchange_rate)
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))

    init_db(DB_NAME)
    save_payout(payload.platform, payload.usd_amount, php_amount, DB_NAME)
    return {
        "message": "Payout saved",
        "platform": payload.platform,
        "usd_amount": payload.usd_amount,
        "php_amount": php_amount,
    }


@app.get("/payouts/summary") 
def payout_summary():
    init_db(DB_NAME)
    return get_payout_summary(DB_NAME)


@app.delete("/payouts/{payout_id}")
def remove_payout(payout_id: int):
    init_db(DB_NAME)
    deleted = delete_payout(payout_id, DB_NAME)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Payout {payout_id} not found")
    return {"message": f"Payout {payout_id} deleted"}


@app.put("/payouts/{payout_id}")
def edit_payout(payout_id: int, payload: PayoutCreate):
    try:
        php_amount = calculate_php_payout(payload.usd_amount, payload.exchange_rate)
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))

    init_db(DB_NAME)
    updated = update_payout(payout_id, payload.platform, payload.usd_amount, php_amount, DB_NAME)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Payout {payout_id} not found")

    return {
        "message": f"Payout {payout_id} updated",
        "id": payout_id,
        "platform": payload.platform,
        "usd_amount": payload.usd_amount,
        "php_amount": php_amount,
    }