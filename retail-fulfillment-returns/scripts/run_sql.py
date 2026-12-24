"""Load the clean CSVs into an in-memory SQLite database and run every query."""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
con = sqlite3.connect(":memory:")
for name in ["orders", "products", "customers"]:
    pd.read_csv(ROOT / "data" / "clean" / f"{name}_clean.csv").to_sql(name, con, index=False)

for query in sorted((ROOT / "sql").glob("*.sql")):
    print(f"\n== {query.name} ==")
    print(pd.read_sql(query.read_text(), con).to_string(index=False))
