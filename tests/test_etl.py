import tempfile
import unittest
from pathlib import Path

from etl_pipeline import export_outputs, load_paginated_json, normalize_record, upsert_sqlite


class TestApiEtlPipeline(unittest.TestCase):
    def test_idempotent_sqlite_upsert_and_exports(self) -> None:
        base = Path(__file__).resolve().parent.parent / "sample_data"
        raw = load_paginated_json(base)
        clean = [r for item in raw if (r := normalize_record(item)) is not None]
        self.assertEqual(len(clean), 4)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            db = tmp_dir / "warehouse.db"
            count = upsert_sqlite(clean, db)
            # ORD-7012 appears in both pages, so idempotent upsert yields 3 unique rows
            self.assertEqual(count, 3)
            rows = export_outputs(db, tmp_dir / "out.csv", tmp_dir / "out.xlsx")
            self.assertEqual(rows[1]["status"], "fulfilled")
            self.assertTrue((tmp_dir / "out.xlsx").exists())


if __name__ == "__main__":
    unittest.main()
