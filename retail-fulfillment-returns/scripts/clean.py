"""Clean the raw CSVs. Reads data/raw and writes data/clean: python scripts/clean.py"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
RAW, CLEAN = DATA / "raw", DATA / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

orders = pd.read_csv(RAW / "orders.csv")
products = pd.read_csv(RAW / "products.csv")
customers = pd.read_csv(RAW / "customers.csv")


def tidy(s):
    return s.str.strip().str.replace(r"\s+", " ", regex=True)


def canonical(s, values):
    lookup = {v.lower(): v for v in values}
    return tidy(s).str.lower().map(lookup)


def parse_date(s):
    if "/" in s:
        return pd.to_datetime(s, format="%d/%m/%Y")
    if "-" in s:
        return pd.to_datetime(s, format="%Y-%m-%d")
    return pd.to_datetime(s, format="%b %d, %Y")


# Orders
orders = orders.drop_duplicates().reset_index(drop=True)
orders["order_date"] = orders["order_date"].map(parse_date)
for col in ["ship_date", "delivery_date", "return_date"]:
    orders[col] = pd.to_datetime(orders[col])
orders["order_status"] = canonical(
    orders["order_status"],
    ["Delivered", "Returned", "Cancelled", "Shipped", "Processing"])
orders["payment_method"] = canonical(
    orders["payment_method"],
    ["Credit Card", "Debit Card", "PayPal", "Buy Now Pay Later",
     "Gift Card", "Bank Transfer"]).fillna("Unknown")
orders["delivery_days"] = orders["delivery_days"].fillna(
    (orders["delivery_date"] - orders["order_date"]).dt.days).astype("Int64")
orders.loc[(orders["is_returned"] == 1) & orders["return_reason"].isna(),
           "return_reason"] = "Not Recorded"
orders["is_late"] = (orders["delivery_days"] > orders["promised_days"]).astype("boolean")
orders.loc[orders["delivery_days"].isna(), "is_late"] = pd.NA
orders["flag_bulk"] = orders["quantity_ordered"] >= 15
orders["flag_extreme_delay"] = (orders["delivery_days"] >= 25).fillna(False)
orders["flag_discount_over_40"] = orders["discount_applied"] > 0.40
orders["flag_shipping_outlier"] = orders["shipping_cost"] >= 90

# Products
products["category"] = canonical(
    products["category"],
    ["Electronics", "Apparel", "Home & Kitchen", "Beauty",
     "Sports & Outdoors", "Toys & Games"])
products["supplier_id"] = products["supplier_id"].astype("Int64")
products["stock_quantity"] = products["stock_quantity"].astype("Int64")

# Customers
country_map = {
    "united states": "United States", "usa": "United States", "u.s.": "United States",
    "united kingdom": "United Kingdom", "uk": "United Kingdom",
    "south africa": "South Africa", "rsa": "South Africa",
    "canada": "Canada", "australia": "Australia", "aus": "Australia"}
customers["country"] = tidy(customers["country"]).str.lower().map(country_map)
customers[["state", "age_group"]] = customers[["state", "age_group"]].fillna("Unknown")

# Checks
assert orders["order_id"].is_unique
assert orders["product_id"].isin(products["product_id"]).all()
assert orders["customer_id"].isin(customers["customer_id"]).all()
assert orders["order_status"].notna().all()
assert products["category"].notna().all()
assert customers["country"].notna().all()

orders.to_csv(CLEAN / "orders_clean.csv", index=False, date_format="%Y-%m-%d")
products.to_csv(CLEAN / "products_clean.csv", index=False)
customers.to_csv(CLEAN / "customers_clean.csv", index=False)
print(len(orders), "orders,", len(products), "products,", len(customers), "customers")
