"""Supplier Truth - FastAPI demo. Run: python app.py -> http://localhost:8000"""
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from fraud_engine import score_invoice, DEMO_INVOICES
import uvicorn

app = FastAPI(title="Supplier Truth")

class Invoice(BaseModel):
    invoice_id: str
    supplier_id: str
    supplier_name: str = "Unknown Supplier"
    amount: float
    bank_account: str = ""
    gst: str = ""

HTML = open(__file__.replace("app.py","index.html")).read() if False else None

@app.get("/", response_class=HTMLResponse)
def home():
    with open("index.html") as f:
        return f.read()

@app.post("/score")
def score(inv: Invoice):
    return score_invoice(inv.model_dump())

@app.get("/demo")
def demo():
    # Simulates: Kafka topic `invoices` -> Flink SQL -> `scored_invoices`
    return [score_invoice(i) for i in DEMO_INVOICES]

@app.get("/health")
def health():
    return {"status": "ok", "engine": "Supplier Truth v1", "checks": ["mule","price_drift","velocity","benford"]}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
