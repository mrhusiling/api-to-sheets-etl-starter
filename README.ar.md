[English](README.md) | [简体中文](README.zh-CN.md) | [العربية](README.ar.md)

<div dir="rtl">

# أداة مزامنة JSON API إلى SQLite و Excel (ETL)

</div>

[![CI](https://github.com/mrhusiling/api-to-sheets-etl-starter/actions/workflows/ci.yml/badge.svg)](https://github.com/mrhusiling/api-to-sheets-etl-starter/actions/workflows/ci.yml)
[![Portfolio](https://img.shields.io/badge/Portfolio-mrhusiling.github.io-0284C7?style=flat-square)](https://mrhusiling.github.io)

<div dir="rtl">

> **اسحب صفحات JSON API متعددة الصفحات، وصحّح تنسيق الحقول، وحدّث قاعدة بيانات SQLite دون تكرار (`ON CONFLICT DO UPDATE`)، وصدّر تقارير Excel (`.xlsx`) و CSV نظيفة حتى عند التشغيل المتكرر كل ساعة.**

---

## عرض التنفيذ الحي ومعاينة النتائج

</div>

![Live Execution Demo](assets/demo.gif)

<div dir="rtl">

### قبل المعالجة (صفحات JSON متداخلة) ← بعد المعالجة (قاعدة SQLite وملف Excel موحد)

</div>

![Before and After Preview](assets/preview.png)

<div dir="rtl">

> **ملاحظة الخصوصية:** تم إخفاء أرقام الطلبات (`ORD-70**`) وأسماء العملاء وعناوين البريد الإلكتروني بالرمز `**`.

---

## لمن هذا الحل وما المشكلات التي يعالجها؟

| الفئة المستهدفة | المشكلة اليدوية | النتيجة المؤتمتة |
| :--- | :--- | :--- |
| **عمليات SaaS والتجارة الإلكترونية** | تكرار سحب البيانات يؤدي لتكرار الطلبات أو فوات تحديث الحالة (`paid` ← `fulfilled`) | تحديث ذكي في مكانه عبر SQLite `ON CONFLICT` دون أي صفوف مكررة |
| **فرق العمليات والتحليلات** | تحويل JSON متداخل يومياً إلى Excel أو Google Sheets يدوياً | توحيد التواريخ والمبالغ وتصدير ملف `.xlsx` + `.csv` مباشرة |
| **وكالات الأتمتة (n8n)** | تعطل الحلقات البسيطة عند تغيّر تنسيق العملات أو ترقيم الصفحات | سكربت Python مستقر يسهل تشغيله عبر Cron أو GitHub Actions أو n8n |

---

## المزايا ومخطط سير العمل

</div>

```mermaid
flowchart LR
    A["Paginated JSON Pages (1..N)"] --> B["Schema Normalizer (ISO Date + USD)"]
    B --> C["SQLite Upsert (ON CONFLICT DO UPDATE)"]
    C --> D["Deduplicated Warehouse (3 Unique Orders)"]
    D --> E["Styled .xlsx + utf-8-sig .csv"]
```

<div dir="rtl">

- **تحديث آمن دون تكرار (Idempotent Upsert):** عند تغيّر حالة طلب مثل `ORD-7012` من `paid` إلى `fulfilled` يتم تحديث السجل دون تكراره.
- **توحيد أنواع البيانات:** تحويل النصوص المالية مثل `"$1,200.00"` إلى أرقام، وتقصير التواريخ إلى `YYYY-MM-DD`.
- **إغلاق آمن لاتصالات SQLite:** استخدام `contextlib.closing` لضمان إغلاق الملفات على Windows و Linux.

---

## مقتطف من الكود الأساسي

</div>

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

<div dir="rtl">

---

## التشغيل السريع والاختبارات

</div>

```bash
pip install -r requirements.txt
python etl_pipeline.py
python -m unittest discover -s tests -v
```

<div dir="rtl">

---

## هل تحتاج إلى ربط API بملفات Excel أو Google Sheets؟

شاركنا توثيق الـ API أو عينة JSON عبر [mrhusiling.github.io](https://mrhusiling.github.io/#estimator) لتحصل على **نموذج أولي مجاني من 20 صفاً**.

</div>
