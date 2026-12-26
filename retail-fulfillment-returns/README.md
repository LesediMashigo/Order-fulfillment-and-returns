# Retail Order Fulfillment & Returns Analysis

**A Python, SQL, and dashboard portfolio project by Lesedi Mashigo**

[Live dashboard](https://lesedimashigo.github.io/Order-fulfillment-and-returns/retail-fulfillment-returns/dashboard/index.html) · [Data dictionary](docs/data_dictionary.md) · [Power BI guide](powerbi/dashboard_guide.md)

## 30-second overview

This end-to-end synthetic retail project cleans 500 source orders, validates relationships and metrics with Python and SQLite SQL, summarizes fulfillment and return performance, and publishes an interactive dashboard. Recruiters can open the live dashboard, review the methodology, or reproduce the full pipeline locally.

> **Project status:** complete and reproducible  
> **Data:** synthetic; intentionally includes data-quality issues and designed patterns  
> **Coverage:** November 2024–October 2026

![Dashboard](images/dashboard.png)

## Executive summary

This project examines what can affect customer returns, delivery performance, and inventory health for an online retailer.

After cleaning and deduplicating the source data, the analysis found:

- **488 orders** remained after duplicate removal.
- **461 orders** were completed (delivered or returned).
- **18.7%** of completed orders were returned.
- **20.6%** of completed orders were late.
- Late orders were returned at **38.9%**, compared with **13.4%** for on-time orders.
- **Apparel** had the highest category return rate (**27.3%**).
- **ZA-Gauteng** had the highest warehouse late rate (**34.7%**).
- **Wrong Size/Fit** was the most common recorded return reason (**21 orders**).

These findings are used to demonstrate analytical method and communicate operational hypotheses—not as conclusions about a real retailer.

## Business questions

1. Where and when are orders late?
2. What is associated with higher return rates?
3. Which products require restocking or are overstocked?

## Tools and techniques

- **Python:** pandas for cleaning and analysis
- **SQL:** SQLite queries for fulfillment, returns, and inventory
- **Visualization:** A responsive standalone HTML/CSS/JavaScript dashboard
- **Data quality:** duplicate removal, mixed-date parsing, text standardization, missing-value handling, and referential-integrity checks
- **Documentation:** data dictionary, Power BI dashboard plan, and reproducible scripts

## Project approach

1. Generated 500 synthetic orders plus product and customer reference data.
2. Cleaned and standardized raw CSV files.
3. Calculated completed-order, return, lateness, warehouse, shipping, and inventory metrics.
4. Ran equivalent analyses against SQLite.
5. Built charts and an interactive dashboard with category and warehouse filters.

## Key findings

### Delivery and returns

Late orders were returned nearly three times as often as on-time orders (38.9% vs. 13.4%). This supports investigating whether delivery experience, communication, or the underlying customer/product experience should be monitored more closely.

![Return rate: late vs on-time orders](images/return_rate_by_lateness.png)

### Category performance

Apparel had the highest return rate at 27.3%, followed by Home & Kitchen at 18.5%. Wrong size/fit was the leading recorded reason for returned orders.

![Return rate by category](images/return_rate_by_category.png)

### Warehouse performance

ZA-Gauteng recorded the highest late rate at 34.7%, well above the remaining warehouses (approximately 18–20%). This is an operational lead for further carrier, dispatch, route, and capacity analysis.

![Late delivery rate by warehouse](images/late_rate_by_warehouse.png)

### Inventory

The defined stock rules identified:

- 6 products out of stock
- 16 products below their reorder point
- 5 products with more than 1,000 units in stock

The reorder point used here is an illustrative fixed rule, not a demand forecast.

## Recommendations

| Operational action | Rationale | Suggested measure |
| --- | --- | --- |
| Investigate ZA-Gauteng dispatches and carriers | Highest observed late rate | Late rate by month, carrier, and shipping method |
| Improve apparel size guidance | Highest category return rate and leading size/fit reason | Apparel return rate and size/fit reasons |
| Provide earlier delay warnings | Late orders show a much higher return rate | Return rate by actual and predicted lateness |
| Restock critical items and review overstock | 6 items are out of stock; 5 exceed 1,000 units | Stockouts, reorder breaches, and excess units |

## Dashboard

The dashboard is standalone HTML and includes:

- Orders and completed-order KPIs
- Return and late rates
- Category, warehouse, timing, reason, and shipping-method views
- Monthly order volume
- Inventory alerts
- Category and warehouse filters
- Responsive desktop/mobile layouts

To open the dashboard locally:

```bash
cd retail-fulfillment-returns
python -m http.server 8000
```

Then visit `http://localhost:8000/dashboard/index.html`.

## Run the project

### Windows PowerShell

From `data-portfolio/`:

```bash
py -m venv .venv
. .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cd retail-fulfillment-returns
python scripts\generate_data.py
python scripts\clean.py
python scripts\analysis.py
python scripts\run_sql.py
python scripts\build_dashboard.py
python -m http.server 8000
```

Then open `http://localhost:8000/dashboard/index.html`.

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cd retail-fulfillment-returns
python scripts/generate_data.py
python scripts/clean.py
python scripts/analysis.py
python scripts/run_sql.py
python scripts/build_dashboard.py
python -m http.server 8000
```

The pipeline writes clean CSVs, `analysis_summary.json`, SQL query output, and `dashboard/index.html`.

## Data flow

```text
raw CSV files
  → scripts/generate_data.py
  → scripts/clean.py
  → data/clean/*.csv
  ├→ scripts/analysis.py → analysis_summary.json
  ├→ scripts/run_sql.py → SQLite SQL outputs
  └→ scripts/build_dashboard.py → dashboard/index.html
```

## Repository structure

```text
data/          raw and cleaned CSV data
scripts/       generation, cleaning, analysis, SQL, and dashboard build
sql/           fulfillment, returns, and inventory queries
dashboard/     interactive HTML dashboard
images/        full dashboard screenshot and dashboard-card exports
powerbi/       Power BI/dashboard design guide
docs/          data dictionary
tests/         automated pipeline and output checks
```

## Limitations and integrity notes

- The data is synthetic and deliberately designed to show patterns.
- The findings demonstrate an analytical workflow rather than real business performance.
- Relationships are associative, not causal.
- Some warehouse/category groups are small.
- Recent orders may have had less time to be returned.
- The inventory reorder rule is illustrative and should not replace forecasting or supplier lead-time analysis.

## Next improvements

- Build the planned Power BI dashboard.
- Compare warehouse and category results across time.
- Expand inventory analysis to demand, lead time, and safety stock.
