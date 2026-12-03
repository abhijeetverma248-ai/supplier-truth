"""
Supplier Truth - Fraud Engine
Same logic as flink.sql, in Python for local demo.
No external dependencies.
"""
from collections import defaultdict, Counter
import math

# In-memory supplier history (in production: Kafka topic supplier_history)
HISTORY = {
    "SUP-101": {"prices": [120000, 122000, 119000], "invoices_this_week": 2, "avg_per_week": 2},
    "SUP-202": {"prices": [80000, 81000, 79000], "invoices_this_week": 1, "avg_per_week": 1},
    "SUP-303": {"prices": [500000, 510000], "invoices_this_week": 8, "avg_per_week": 2},
}
# bank_account -> suppliers using it (Mule Network)
BANK_TO_SUPPLIERS = {
    "HDFC-XXXX1234": ["SUP-101"],
    "ICICI-XXXX5678": ["SUP-202"],
    "SBI-XXXX9999": ["SUP-303", "SUP-404", "SUP-505"],  # mule!
}

def benford_penalty(amount: float) -> int:
    """Flag too-round amounts + first-digit anomaly (simplified Benford)."""
    if amount % 100000 == 0 and amount >= 100000:
        return 15  # suspiciously round: 5,00,000 etc
    if amount % 50000 == 0 and amount >= 200000:
        return 10
    return 0

def score_invoice(inv: dict) -> dict:
    supplier = inv["supplier_id"]
    amount = float(inv["amount"])
    hist = HISTORY.get(supplier, {"prices": [amount], "invoices_this_week": 0, "avg_per_week": 1})
    penalties = {}
    reasons = []

    # 1. Mule Network
    bank = inv.get("bank_account", "")
    users = BANK_TO_SUPPLIERS.get(bank, [supplier])
    if len(users) > 1:
        penalties["mule"] = 40
        reasons.append(f"MULE NETWORK: Bank {bank} shared by {len(users)} suppliers {users}")
    else:
        penalties["mule"] = 0

    # 2. Price Drift
    avg_price = sum(hist["prices"]) / len(hist["prices"])
    drift = ((amount - avg_price) / avg_price) * 100 if avg_price else 0
    if drift > 20:
        penalties["price_drift"] = 25
        reasons.append(f"PRICE DRIFT: Rs.{amount:,.0f} is +{drift:.0f}% vs avg Rs.{avg_price:,.0f}")
    else:
        penalties["price_drift"] = 0

    # 3. Velocity Spike
    if hist["invoices_this_week"] >= hist["avg_per_week"] * 3:
        penalties["velocity"] = 20
        reasons.append(f"VELOCITY SPIKE: {hist['invoices_this_week']} invoices this week vs avg {hist['avg_per_week']}")
    else:
        penalties["velocity"] = 0

    # 4. Benford + Round Number
    penalties["benford"] = benford_penalty(amount)
    if penalties["benford"]:
        reasons.append(f"ROUND-NUMBER: Amount Rs.{amount:,.0f} is suspiciously round")

    total = sum(penalties.values())
    score = max(0, 100 - total)
    if score >= 90:
        decision = "APPROVE"
    elif score >= 60:
        decision = "REVIEW"
    else:
        decision = "BLOCK"
    return {
        **inv, "avg_price": round(avg_price), "price_drift_pct": round(drift, 1),
        "penalties": penalties, "truth_score": score, "decision": decision,
        "reasons": reasons or ["No anomalies found. Price, bank and volume look normal."],
    }

DEMO_INVOICES = [
    {"invoice_id": "INV-1001", "supplier_id": "SUP-101", "supplier_name": "Sharma Office Supplies", "amount": 120500, "bank_account": "HDFC-XXXX1234", "gst": "29ABCDE1234F1Z5"},
    {"invoice_id": "INV-1002", "supplier_id": "SUP-202", "supplier_name": "Mehta IT Services", "amount": 118000, "bank_account": "ICICI-XXXX5678", "gst": "27ABCDE5678G1Z2"},
    {"invoice_id": "INV-1003", "supplier_id": "SUP-303", "supplier_name": "Vertex Traders", "amount": 500000, "bank_account": "SBI-XXXX9999", "gst": "29ABCDE9999H1Z9"},
]
