from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import json
import os
from datetime import datetime

app = FastAPI()
templates = Jinja2Templates(directory="templates")

TRANSACTION_FILE = "transactions.json"

# make sure file exists
if not os.path.exists(TRANSACTION_FILE):
    with open(TRANSACTION_FILE, "w") as f:
        json.dump([], f)


def save_transaction(data: dict):
    """Append transaction to transactions.json"""
    with open(TRANSACTION_FILE, "r+") as f:
        transactions = json.load(f)
        transactions.append(data)
        f.seek(0)
        json.dump(transactions, f, indent=2)


@app.get("/", response_class=HTMLResponse)
async def get_form(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/pay", response_class=HTMLResponse)
async def make_payment(
    request: Request,
    method: str = Form(...),
    amount: float = Form(...),
):
    if method not in ["Gopay", "Dana", "InternetBalance"]:
        return templates.TemplateResponse(
            "result.html",
            {"request": request, "status": "Failed", "message": "Invalid payment method."},
        )

    # build transaction data
    transaction = {
        "method": method,
        "amount": amount,
        "status": "Success",
        "timestamp": datetime.now().isoformat()
    }

    save_transaction(transaction)

    return templates.TemplateResponse(
        "result.html",
        {"request": request, "status": "Success", "message": f"Paid {amount} via {method}"}
    )


# ✅ Curl test endpoint
@app.post("/pay/json")
async def make_payment_json(payload: dict):
    method = payload.get("method")
    amount = payload.get("amount")

    if method not in ["Gopay", "Dana", "InternetBalance"]:
        return JSONResponse({"status": "Failed", "message": "Invalid payment method."})

    transaction = {
        "method": method,
        "amount": amount,
        "status": "Success",
        "timestamp": datetime.now().isoformat()
    }

    save_transaction(transaction)

    return {"status": "Success", "message": f"Paid {amount} via {method}"}


@app.get("/transactions")
async def get_transactions():
    """Return all transactions stored in JSON"""
    with open(TRANSACTION_FILE, "r") as f:
        transactions = json.load(f)
    return transactions