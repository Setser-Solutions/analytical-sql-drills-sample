-- 5 Free Analytical SQL Sample Drills (Verified in DuckDB 2.0 & ANSI SQL)
-- From the 60-drill Analytical SQL Workbook by Robert Setser / Setser Solutions
-- Full 60-drill workbook (20% off with code LAUNCH20): https://setsersolutions.gumroad.com/l/analytical-sql-workbook

-- ============================================================================
-- Drill M1_D01: Chronological Regional Running Gross Total
-- ============================================================================
-- DRILL_ID: M1_D01
SELECT
  region,
  order_id,
  order_ts,
  gross_amount,
  SUM(gross_amount) OVER (
    PARTITION BY region
    ORDER BY order_ts, order_id
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
  ) AS running_gross
FROM orders
WHERE status = 'completed'
ORDER BY region, order_ts, order_id;

-- ============================================================================
-- Drill M2_D01: Single-Pass Webhook Retry Deduplication (`QUALIFY`)
-- ============================================================================
-- DRILL_ID: M2_D01
SELECT
  event_id,
  account_id,
  user_id,
  event_ts,
  event_type
FROM saas_events
QUALIFY ROW_NUMBER() OVER (
  PARTITION BY user_id, event_ts, event_type
  ORDER BY event_id ASC
) = 1
ORDER BY event_id;

-- ============================================================================
-- Drill M3_D01: Point-in-Time Spot FX Conversion (`ASOF JOIN`)
-- ============================================================================
-- DRILL_ID: M3_D01
SELECT
  o.order_id,
  o.order_ts,
  o.currency,
  o.gross_amount - o.discount_amount AS net_local,
  f.usd_rate,
  ROUND((o.gross_amount - o.discount_amount) * f.usd_rate, 2) AS net_usd
FROM orders o
ASOF JOIN fx_rates f
  ON o.currency = f.currency
 AND o.order_ts >= f.effective_ts
ORDER BY o.order_id;

-- ============================================================================
-- Drill M4_D01: Regional Order Status Matrix (`PIVOT`)
-- ============================================================================
-- DRILL_ID: M4_D01
SELECT
  region,
  COALESCE("completed", 0) AS completed_cnt,
  COALESCE("pending", 0) AS pending_cnt,
  COALESCE("refunded", 0) AS refunded_cnt
FROM (
  SELECT region, status, order_id
  FROM orders
)
PIVOT (
  COUNT(order_id)
  FOR status IN ('completed', 'pending', 'refunded')
)
ORDER BY region;

-- ============================================================================
-- Drill M5_D06: Zero-Fan-Out In-Row Array Lambdas (`list_transform`, `list_sum`)
-- ============================================================================
-- DRILL_ID: M5_D06
SELECT
  order_id,
  account_id,
  len(line_items) AS distinct_skus,
  list_sum(list_transform(line_items, lambda x: x.qty)) AS total_units,
  list_max(list_transform(line_items, lambda x: x.qty * x.unit_price))
    AS max_line_gross
FROM orders
WHERE len(line_items) > 1
ORDER BY order_id;
