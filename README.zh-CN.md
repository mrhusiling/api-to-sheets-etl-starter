[English](README.md) | [简体中文](README.zh-CN.md) | [العربية](README.ar.md)

# 分页 JSON API → SQLite 与 Excel 幂等同步 ETL 工程

[![CI](https://github.com/mrhusiling/api-to-sheets-etl-starter/actions/workflows/ci.yml/badge.svg)](https://github.com/mrhusiling/api-to-sheets-etl-starter/actions/workflows/ci.yml)
[![Portfolio](https://img.shields.io/badge/作品集官网-mrhusiling.github.io-0284C7?style=flat-square)](https://mrhusiling.github.io)

> **自动拉取分页 JSON API 数据、校验字段并幂等写入 SQLite（`ON CONFLICT DO UPDATE`），同步导出带样式 Excel（`.xlsx`）与 `utf-8-sig` CSV——哪怕每小时重复跑也不会产生重复订单。**

---

## 执行过程演示与成品预览

![Live Execution Demo](assets/demo.gif)

### 同步前后对比（跨页重叠 JSON → 幂等去重成品 Excel）

![Before and After Preview](assets/preview.png)

> **隐私脱敏说明**：样例订单号（`ORD-70**`）、客户姓名与邮箱已使用 `**` 脱敏处理。

---

## 适用客户与业务痛点

| 客户角色 | 人工痛点 | 自动化收益 |
| :--- | :--- | :--- |
| **SaaS 与独立站运营** | 每次重跑 API 导出都会产生重复订单，或者漏掉状态变更（`paid` → `fulfilled`） | SQLite `ON CONFLICT` 原地更新最新状态，零重复行 |
| **数据运营与 BI 团队** | 每天早上手动把多层分页 JSON 展平贴进 Excel 或 Google Sheets | 自动提取标准化日期与美元金额，直接输出 `.xlsx` + `.csv` |
| **自动化集成团队（n8n）** | 纯无代码工作流遇到分页边界或 `"$1,200.00"` 文本格式就报错 | 稳定的 Python ETL 核心模块，可被定时任务、GitHub Actions 或 n8n 一键调用 |

---

## 核心功能与流程图

```mermaid
flowchart LR
    A["分页 JSON 接口数据 (1..N)"] --> B["字段校验与日期/货币标准化"]
    B --> C["SQLite 幂等 Upsert (ON CONFLICT)"]
    C --> D["去重后数据仓库 (3 条唯一订单)"]
    D --> E["成品 .xlsx + utf-8-sig .csv"]
```

- **幂等 Upsert 防重**：同一笔订单跨页出现（如 `ORD-7012` 从 `paid` 变为 `fulfilled`）自动合并更新为最新状态，绝不重复入库。
- **类型安全清洗**：把 `"$1,200.00"` 文本转为浮点数值，ISO 时间戳截取为 `YYYY-MM-DD`。
- **跨平台连接安全关闭**：使用 `contextlib.closing` 确保 Windows 与 Linux 下 SQLite 文件句柄及时释放。

---

## 核心代码片段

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

## 快速运行与单元测试

```bash
pip install -r requirements.txt
python etl_pipeline.py
python -m unittest discover -s tests -v
```

---

## 需要定制 API 到 Excel / Google Sheets 同步管线？

前往 [mrhusiling.github.io](https://mrhusiling.github.io/#estimator) 发送接口文档或样例 JSON，即可先免费获得 **20 行实测导出样例**。
