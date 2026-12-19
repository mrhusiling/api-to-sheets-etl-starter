"""Paginated JSON API -> schema validation -> SQLite upsert -> styled Excel & CSV ETL pipeline."""

from __future__ import annotations

import argparse
import csv
import json
import sqlite3
from contextlib import closing
from pathlib import Path


def load_paginated_json(input_dir: Path) -> list[dict]:
    records: list[dict] = []
    for path in sorted(input_dir.glob("api_page_*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        records.extend(payload.get("data", []))
    return records


def normalize_record(raw: dict) -> dict | None:
    order_id = str(raw.get("order_id", "")).strip()
    if not order_id:
        return None
    amount = round(float(str(raw.get("amount_usd", "0")).replace("$", "").replace(",", "") or 0), 2)
    return {
        "order_id": order_id,
        "customer_name": str(raw.get("customer", "")).strip(),
        "email": str(raw.get("email", "")).strip().lower(),
        "order_date": str(raw.get("created_at", ""))[:10],
        "amount_usd": amount,
        "status": str(raw.get("status", "paid")).strip().lower(),
    }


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


def export_outputs(db_path: Path, out_csv: Path, out_xlsx: Path) -> list[dict]:
    import openpyxl
    from openpyxl.styles import Font, PatternFill

    with closing(sqlite3.connect(db_path)) as conn:
        conn.row_factory = sqlite3.Row
        rows = [dict(r) for r in conn.execute("SELECT * FROM orders ORDER BY order_date, order_id")]

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["order_id", "customer_name", "email", "order_date", "amount_usd", "status"]
    with out_csv.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Orders Sync"
    ws.append(["Order ID", "Customer", "Email", "Order Date", "Amount (USD)", "Status"])
    for c in ws[1]:
        c.fill = PatternFill("solid", fgColor="0B132B")
        c.font = Font(bold=True, color="FFFFFF")
    for r in rows:
        ws.append([r["order_id"], r["customer_name"], r["email"], r["order_date"], r["amount_usd"], r["status"]])
        ws.cell(row=ws.max_row, column=5).number_format = "$#,##0.00"
    ws.freeze_panes = "A2"
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = min(max(len(str(c.value or "")) for c in col) + 4, 40)
    wb.save(out_xlsx)
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description="Run paginated JSON API to SQLite & Excel ETL.")
    ap.add_argument("--input-dir", type=Path, default=Path("sample_data"))
    ap.add_argument("--db", type=Path, default=Path("sample_data/etl_warehouse.db"))
    ap.add_argument("--csv", type=Path, default=Path("sample_data/orders_sync.csv"))
    ap.add_argument("--xlsx", type=Path, default=Path("sample_data/orders_sync.xlsx"))
    args = ap.parse_args()

    raw_rows = load_paginated_json(args.input_dir)
    clean_rows = [r for item in raw_rows if (r := normalize_record(item)) is not None]
    total = upsert_sqlite(clean_rows, args.db)
    export_outputs(args.db, args.csv, args.xlsx)
    print(f"[DONE] Synced {total} unique orders -> {args.db}, {args.csv}, {args.xlsx}")


if __name__ == "__main__":
    main()
