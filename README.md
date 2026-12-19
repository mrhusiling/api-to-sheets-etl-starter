# Paginated API to SQLite & Excel ETL Starter

[![CI](https://github.com/mrhusiling/api-to-sheets-etl-starter/actions/workflows/ci.yml/badge.svg)](https://github.com/mrhusiling/api-to-sheets-etl-starter/actions/workflows/ci.yml)

**Author:** Raymond Hu ([github.com/mrhusiling](https://github.com/mrhusiling)) | **Portfolio:** [mrhusiling.github.io](https://mrhusiling.github.io)

Idempotent Python ETL starter that ingests paginated JSON API payloads, validates & normalizes fields, performs conflict-safe SQLite upserts (`ON CONFLICT DO UPDATE`), and exports styled Excel (`.xlsx`) + `utf-8-sig` CSV reports ready for Google Sheets or BI dashboards.

> Note: Sample order IDs, names, and emails are masked with `**` for NDA-grade privacy demonstration.

## Quick Start

```bash
pip install -r requirements.txt
python etl_pipeline.py
python -m unittest discover -s tests -v
```
