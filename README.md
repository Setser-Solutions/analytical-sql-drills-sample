# Analytical SQL Drills — Free DuckDB 2.0 & ANSI SQL Sample Lab

![DuckDB 2.0 Verified](https://img.shields.io/badge/DuckDB_2.0-5%2F5_Drills_Verified-38BDF8?style=flat-square)
![License: MIT](https://img.shields.io/badge/License-MIT-10B981?style=flat-square)

**5 runnable, machine-verified analytical SQL drills** extracted from the 60-drill **Analytical SQL Workbook** by Robert Setser ([Setser Solutions](https://setsersolutions.gumroad.com)).

Move past basic `SELECT` / `GROUP BY` exercises and practice real production patterns: **window frame clauses**, **`QUALIFY` deduplication**, **point-in-time `ASOF JOIN`**, **`PIVOT` cross-tabs**, and **DuckDB 2.0 `lambda x:` array transforms**.

---

## Quickstart (2 Commands)

```bash
pip install duckdb
python verify_sample.py
```

Or seed a local DuckDB database file and explore interactively:

```bash
python seed_sample.py --db workbook_sample.duckdb
duckdb workbook_sample.duckdb
```

---

## Included Sample Drills

| Drill ID | Pattern | Business Problem |
| --- | --- | --- |
| `M1_D01` | Chronological Regional Running Gross Total | Finance needs an intra-region cumulative ledger of `gross_amount` across all `'completed'` orders, ordered chronological… |
| `M2_D01` | Single-Pass Webhook Retry Deduplication (`QUALIFY`) | At-least-once telemetry ingestion produced duplicate event deliveries (such as events `13` and `14` for `u_105a` at `202… |
| `M3_D01` | Point-in-Time Spot FX Conversion (`ASOF JOIN`) | Convert every order's net local amount (`gross_amount - discount_amount`) into USD using the most recent spot FX rate ef… |
| `M4_D01` | Regional Order Status Matrix (`PIVOT`) | Pivot `orders` into a regional summary matrix with one row per `region` and count columns for `'completed'`, `'pending'`… |
| `M5_D06` | Zero-Fan-Out In-Row Array Lambdas (`list_transform`, `list_sum`) | For multi-SKU orders (`len(line_items) > 1`), compute total item units and the largest single line-item gross value *wit… |

- **Runnable SQL solutions:** [`drills_sample.sql`](drills_sample.sql)
- **Printable PDF sample pack (with explanations):** [`Free_5_Analytical_SQL_Drills_Sample.pdf`](Free_5_Analytical_SQL_Drills_Sample.pdf)

---

## Want All 60 Verified Drills Across 6 Core Modules?

The complete **Analytical SQL Workbook** includes all **60 DuckDB 2.0-verified drills**, an 86-page 6"×9" print-ready PDF workbook, `seed_datasets.py` across 3 synthetic enterprise domains (B2B SaaS Events, Multi-Currency Order Ledger, IoT Sensor Time-Series), and the automated `verify_drills.py` 60/60 test harness.

Use launch code **`LAUNCH20`** for **20% off** (first 25 buyers):

- **Gumroad (Instant ZIP Bundle — $14.99 before discount):** https://setsersolutions.gumroad.com/l/analytical-sql-workbook
- **Ko-fi Shop (Instant ZIP Bundle — $14.99 before discount):** https://ko-fi.com/s/639c3983dc
- **Free PDF Sample Pack on Gumroad ($0+):** https://setsersolutions.gumroad.com/l/free-sql-drills
- **Amazon KDP:** *Analytical SQL Workbook* by Robert Setser (Kindle eBook & 6"×9" Paperback)

---

## Transparency Notice

*Created with AI assistance and programmatically verified against DuckDB 2.0 (`verify_sample.py` / `verify_drills.py`). Independent educational project by Setser Solutions — not affiliated with or endorsed by DuckDB Labs.*
