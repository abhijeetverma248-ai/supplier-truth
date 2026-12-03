-- Supplier Truth on Confluent Intelligence (Flink SQL)
-- Kafka topics: invoices, supplier_history -> scored_invoices, blocked_invoices

-- 1. Enrich invoice with supplier history (stream-stream join)
CREATE VIEW invoices_enriched AS
SELECT i.invoice_id, i.supplier_id, i.amount, i.bank_account,
       h.avg_price, h.invoices_this_week, h.avg_per_week,
       h.bank_supplier_count
FROM invoices i
LEFT JOIN supplier_history h ON i.supplier_id = h.supplier_id;

-- 2. Truth Score: 4 fraud checks in one Flink SQL query
CREATE VIEW scored_invoices AS
SELECT *,
  100
    - CASE WHEN bank_supplier_count > 1 THEN 40 ELSE 0 END   -- Mule Network
    - CASE WHEN (amount - avg_price)/avg_price*100 > 20 THEN 25 ELSE 0 END -- Price Drift
    - CASE WHEN invoices_this_week >= avg_per_week*3 THEN 20 ELSE 0 END   -- Velocity Spike
    - CASE WHEN MOD(CAST(amount AS BIGINT), 100000) = 0 THEN 15 ELSE 0 END -- Round-Number / Benford
  AS truth_score,
  CASE
    WHEN truth_score < 60 THEN 'BLOCK'
    WHEN truth_score < 90 THEN 'REVIEW'
    ELSE 'APPROVE'
  END AS decision
FROM invoices_enriched;

-- 3. Streaming Agent: block + alert Finance Controller instantly
INSERT INTO blocked_invoices
SELECT * FROM scored_invoices WHERE decision = 'BLOCK';

-- Real-Time Context Engine (MCP) exposes scored_invoices so any AI agent can ask:
-- "Why was INV-1003 blocked?" -> Mule + Round-Number + Velocity
