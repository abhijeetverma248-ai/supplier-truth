# Supplier Truth — Real-Time Invoice Fraud Blocker
Built on Confluent Intelligence (Kafka + Flink SQL + Streaming Agents)

## Problem
Finance teams pay first, audit weeks later. By then fraud money is gone.

## Solution
Every invoice is scored in <60 seconds BEFORE payment:
- Mule Network check
- Price Drift check
- Invoice Velocity Spike check
- Benford + Round-Number check

Truth Score 0-100: 90+ APPROVE | 60-89 REVIEW | <60 BLOCK

## Run it (2 mins, no Confluent credentials needed for local demo)
Create and activate a virtual environment first so the demo's pinned packages do
not conflict with packages installed for other projects.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Then start the app:

```bash
python app.py
# Open http://localhost:8000
# Click "Run Demo" — watch 3 invoices get APPROVE / REVIEW / BLOCK live
```

## Confluent version (for judges / production)
See `flink.sql` — same logic as `fraud_engine.py`, written as Flink SQL for Confluent Intelligence.
Topics: `invoices` -> Flink SQL -> `scored_invoices` -> `blocked_invoices`
Real-Time Context Engine (MCP) serves the "Why was this blocked?" explanation.

## Measurable Benefit
Company paying Rs.10 Cr/year to suppliers: blocking 2% fraud = Rs.20 Lakh saved/year.
Audit time: days -> 60 seconds per invoice.
