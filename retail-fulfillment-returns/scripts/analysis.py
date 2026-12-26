"""Summarise delivery, return and inventory results."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"

orders = pd.read_csv(CLEAN / "orders_clean.csv", parse_dates=["order_date"])
products = pd.read_csv(CLEAN / "products_clean.csv")

# Rates use completed orders: delivered or returned
done = orders[orders["order_status"].isin(["Delivered", "Returned"])].merge(
    products[["product_id", "category", "supplier_id"]], on="product_id")
done["is_late"] = done["is_late"].astype(bool)

print("\nReturn rate: late vs on-time orders")
print(done.groupby(done["is_late"].map({False: "On time", True: "Late"}))["is_returned"].agg(["mean", "size"]))
print("\nReturn rate by category")
print(done.groupby("category")["is_returned"].agg(["mean", "size"]).sort_values("mean"))
print("\nLate delivery rate by warehouse")
print(done.groupby("warehouse_region")["is_late"].agg(["mean", "size"]).sort_values("mean"))
print("\nCompleted orders:", len(done))
print("Return rate:", round(done["is_returned"].mean(), 3))
print("Late rate:", round(done["is_late"].mean(), 3))
print("Return reasons:\n", done.loc[done["is_returned"] == 1, "return_reason"].value_counts())
print("Supplier 507:\n", done.groupby(done["supplier_id"] == 507)["is_returned"].agg(["mean", "size"]))
print("Out of stock:", (products["stock_quantity"] == 0).sum())
print("Below reorder point:", (products["stock_quantity"] < products["reorder_point"]).sum())
print("Stock over 1000:", (products["stock_quantity"] > 1000).sum())

summary = {
    "orders": int(len(orders)),
    "completed_orders": int(len(done)),
    "return_rate": round(float(done["is_returned"].mean()), 3),
    "late_rate": round(float(done["is_late"].mean()), 3),
    "inventory": {
        "out_of_stock": int((products["stock_quantity"] == 0).sum()),
        "below_reorder_point": int((products["stock_quantity"] < products["reorder_point"]).sum()),
        "over_1000": int((products["stock_quantity"] > 1000).sum()),
    },
}
(ROOT / "analysis_summary.json").write_text(
    json.dumps(summary, indent=2) + "\n", encoding="utf-8")
print("\nWrote analysis_summary.json")
