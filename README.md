[English](README.md) | [简体中文](README.zh-CN.md) | [العربية](README.ar.md)

# Paginated API to SQLite & Excel ETL Starter

[![CI](https://github.com/mrhusiling/api-to-sheets-etl-starter/actions/workflows/ci.yml/badge.svg)](https://github.com/mrhusiling/api-to-sheets-etl-starter/actions/workflows/ci.yml)
[![Portfolio](https://img.shields.io/badge/Portfolio-mrhusiling.github.io-0284C7?style=flat-square)](https://mrhusiling.github.io)
[![NDA Privacy](https://img.shields.io/badge/Privacy-NDA_Masked_(**)-0B132B?style=flat-square)](https://github.com/mrhusiling)

> **Ingest paginated JSON API payloads, normalize schemas, upsert idempotently into SQLite (`ON CONFLICT DO UPDATE`), and export clean styled Excel (`.xlsx`) + `utf-8-sig` CSV reports—zero duplicate rows even if re-run hourly.**

---

## Live Execution & Deliverable Preview

![Live Execution Demo](assets/demo.gif)

### Before (Overlapping Paginated JSON) → After (Idempotent SQLite + Styled Excel)

![Before and After Preview](assets/preview.png)

> **NDA Privacy Notice:** Sample order IDs (`ORD-70**`), customer names, and emails are masked with `**` to demonstrate privacy-safe ETL practices.

---

## Who Needs This & Client Pain Points

| Client Profile | Manual Bottleneck | Automated Outcome |
| :--- | :--- | :--- |
| **SaaS & E-Commerce Ops** | Re-running API exports creates duplicate order rows or misses mid-day status updates (`paid` → `fulfilled`) | Idempotent SQLite `ON CONFLICT` upsert updates statuses in place without duplicating orders |
| **Operations & BI Teams** | Manually flattening nested paginated JSON into Excel or Google Sheets every morning | Normalizes ISO dates & `$` amounts and outputs a ready-to-share `.xlsx` + `.csv` |
| **Automation Agencies (n8n)** | Fragile no-code loops breaking on pagination edges or `$1,200.00` string formatting | Deterministic Python ETL step easily triggered by cron, GitHub Actions, or n8n |

---

## Features & Pipeline Architecture

```mermaid
flowchart LR
    A["Paginated JSON Pages (1..N)"] --> B["Schema Normalizer (ISO Date + USD)"]
    B --> C["SQLite Upsert (ON CONFLICT DO UPDATE)"]
    C --> D["Deduplicated Warehouse (3 Unique Orders)"]
    D --> E["Styled .xlsx + utf-8-sig .csv"]
```

- **Idempotent SQLite Upsert:** Safe to re-run hourly or daily—updates changing order statuses (`ORD-7012: paid → fulfilled`) without creating duplicate rows.
- **Typed Schema Normalization:** Converts `"$1,200.00"` strings to numeric floats and ISO timestamps to `YYYY-MM-DD`.
- **Clean File Resource Closing:** Uses `contextlib.closing` for safe cross-platform SQLite connection handling on Windows & Linux.

---

## Core Code Highlights

```python
def upsert_sqlite(records: list[dict], db_path: Path) -> int:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as conn, conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                customer_name TEXT NOT NULL,
                email TEXT NOT NULL,
                order_date TEXT NOT NULL,
                amount_usd REAL NOT NULL,
                status TEXT NOT NULL
            )
            """
        )
        conn.executemany(
            """
            INSERT INTO orders (order_id, customer_name, email, order_date, amount_usd, status)
            VALUES (:order_id, :customer_name, :email, :order_date, :amount_usd, :status)
            ON CONFLICT(order_id) DO UPDATE SET
                customer_name = excluded.customer_name,
                email = excluded.email,
                order_date = excluded.order_date,
                amount_usd = excluded.amount_usd,
                status = excluded.status
            """,
            records,
        )
        count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    return int(count)
```

---

## Quick Start & Automated Tests

```bash
pip install -r requirements.txt
python etl_pipeline.py
python -m unittest discover -s tests -v
```

---

## Need an API-to-Excel / Google Sheets Pipeline?

Share your public API documentation or sample JSON export via [mrhusiling.github.io](https://mrhusiling.github.io/#estimator) for a **free 20-row prototype deliverable**.
