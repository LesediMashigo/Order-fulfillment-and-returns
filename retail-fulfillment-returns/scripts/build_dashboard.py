"""Embed the clean data in the dashboard template: writes dashboard/index.html."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
orders = pd.read_csv(CLEAN / "orders_clean.csv", parse_dates=["order_date"])
products = pd.read_csv(CLEAN / "products_clean.csv")

m = orders.merge(products[["product_id", "category"]], on="product_id")
rows = pd.DataFrame({
    "category": m["category"], "warehouse": m["warehouse_region"],
    "method": m["shipping_method"], "status": m["order_status"],
    "month": m["order_date"].dt.month, "returned": m["is_returned"],
    "late": m["is_late"].fillna(False).astype(int),
    "reason": m["return_reason"].fillna(""),
})

s = products[(products["stock_quantity"] < products["reorder_point"])
             | (products["stock_quantity"] > 1000)].sort_values("stock_quantity")
stock = [{"name": p.product_name, "category": p.category,
          "stock": int(p.stock_quantity), "reorder": int(p.reorder_point),
          "flag": "Out of stock" if p.stock_quantity == 0
          else "Restock" if p.stock_quantity < p.reorder_point else "Overstock"}
         for p in s.itertuples()]

data = json.dumps({"orders": rows.to_dict("records"), "stock": stock})
html = (ROOT / "scripts" / "dashboard_template.html").read_text(encoding="utf-8")
(ROOT / "dashboard").mkdir(exist_ok=True)
(ROOT / "dashboard" / "index.html").write_text(html.replace("__DATA__", data), encoding="utf-8")
print("Wrote dashboard/index.html")
