# Supplier Truth - Real-Time Invoice Fraud Blocker

Supplier Truth checks invoices before payment, helping finance teams identify
potentially fraudulent invoices, unusual price changes, and suspicious invoice
volume before money leaves the business.

The demo scores each invoice using four checks:
- Mule Network check
- Price Drift check
- Invoice Velocity Spike check
- Benford + Round-Number check

Each invoice receives a Truth Score from 0 to 100:
90+ APPROVE | 60-89 REVIEW | below 60 BLOCK

## Run it (no Confluent credentials needed for local demo)

Create and activate a virtual environment first so the demo's pinned packages
do not conflict with packages installed for other projects.

On Windows PowerShell:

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
```

Open http://localhost:8000 and click "Run Demo" to score three sample invoices.

## Confluent version

See `flink.sql` for the same scoring logic in Flink SQL.
Topics: `invoices` -> Flink SQL -> `scored_invoices` -> `blocked_invoices`.
The Real-Time Context Engine (MCP) serves the "Why was this blocked?"
explanation.

## Measurable benefit

For a company paying Rs. 10 Cr per year to suppliers, blocking 2% fraud could
save Rs. 20 Lakh per year. The demo also illustrates reducing invoice review
time from days to seconds.
