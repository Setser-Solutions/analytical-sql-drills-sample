#!/usr/bin/env python3
"""Run and verify all 5 sample analytical SQL drills against DuckDB."""

from __future__ import annotations

import pathlib
import re
import sys
import duckdb
from seed_sample import seed_all

HERE = pathlib.Path(__file__).resolve().parent
SQL_FILE = HERE / "drills_sample.sql"

EXPECTED_ROWS = {
    "M1_D01": 14,
    "M2_D01": 29,
    "M3_D01": 15,
    "M4_D01": 3,
    "M5_D06": 5,
}


def main() -> int:
    text = SQL_FILE.read_text(encoding="utf-8")
    blocks = re.findall(r"-- DRILL_ID:\s*(M\d+_D\d+)\s*\n(.*?;)", text, re.DOTALL)
    if len(blocks) != len(EXPECTED_ROWS):
        print(f"Expected {len(EXPECTED_ROWS)} drills, found {len(blocks)}", file=sys.stderr)
        return 1

    con = duckdb.connect(":memory:")
    seed_all(con)
    passed = 0
    for drill_id, query in blocks:
        rows = con.execute(query.strip()).fetchall()
        expected = EXPECTED_ROWS[drill_id]
        assert len(rows) == expected, f"{drill_id}: expected {expected} rows, got {len(rows)}"
        print(f"  PASS  {drill_id} ({len(rows)} rows)")
        passed += 1
    con.close()
    print(f"\nVerification complete: {passed}/{len(EXPECTED_ROWS)} sample drills passed (DuckDB {duckdb.__version__}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
