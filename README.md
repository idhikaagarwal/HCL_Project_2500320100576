# Food Delivery Analysis

Project 19 from the II Year Data Analyst project list (domain: Travel, transport and food).
Tools: Python, Oracle SQL, Power BI (plus a local Flask dashboard preview).

## What the project is about

A food delivery company wants to know which restaurants deliver fast and get good ratings, and what
usually causes late deliveries. The data is orders with delivery time, rating and delay cause.
It is cleaned in Python, stored in Oracle, queried with SQL views, and visualised in Power BI / local web dashboard.

Scope:

- Python cleaning, SQL queries for ratings and delivery time, Power BI restaurant ranking
- Verify average delivery time for 5 restaurants by hand
- Test cases: missing ratings, very long delivery times, duplicate orders, low-volume restaurant (`R040`), messy IDs
- Done when: average delivery time and rating per restaurant are correct, top 10 restaurants are listed,
  and delay causes are summarised

## Rules used across Python, SQL, and Dashboard

1. Delivery time is in minutes, from order placed to order delivered.
2. A delivery time is valid only if it is between 1 and 180 minutes. Anything else (zero, negative, over 180)
   is flagged as an outlier. Outlier orders stay in the database but are left out of delivery-time averages.
3. A missing rating is `NULL`. It is not 0, and it is left out of the average rating.
4. An order is delayed if delivery time is more than the promised time (`delay_min = delivery_min - promised_min`).
5. If an order is not delayed its delay cause is `"None"`. If it is delayed but no cause was written, the cause is `"Not recorded"`.
6. Duplicate orders are rows with the same `order_id`. Keep the first one and drop the rest.
7. Top 10 restaurants = highest average rating first, and faster average delivery time wins a tie.
   A restaurant needs at least 30 valid orders to be in the list, otherwise one lucky 5-star order would put it on top.

## Folder structure

```
food-delivery-analysis/
├── README.md
├── app.py
├── config.py
├── requirements.txt
├── data/
│   ├── raw/
│   └── clean/
├── python/
│   ├── generate_data.py
│   ├── clean_data.py
│   └── load_to_oracle.py
├── sql/
│   ├── 01_ddl.sql
│   └── 02_views.sql
├── verification/
│   ├── handcheck.py
│   ├── handcheck_5_restaurants.csv
│   ├── handcheck_orders.csv
│   └── reconcile.py
├── powerbi/
│   └── README.md
├── docs/
│   ├── data_quality_report.md
│   ├── er_diagram.md
│   ├── insights_summary.md
│   └── kpi_definitions.md
└── demo/
```

## Setup and running

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install pandas numpy flask python-oracledb
```

Note: `python-oracledb` requires Python 3.9-3.13 (or a wheel/build matching your Python version) when loading into Oracle. If Oracle is not installed locally, the cleaned CSV pipeline and local dashboard still run directly from `data/clean/`.

### 1. Generate and clean data

```bash
python python/generate_data.py
python python/clean_data.py
```

### 2. Load into Oracle and create views (optional if Oracle XE/PDB is running)

Set environment variables (`ORA_USER`, `ORA_PASSWORD`, `ORA_DSN`, e.g. `localhost:1521/XEPDB1`), run `sql/01_ddl.sql`, load the CSVs, and create views with `sql/02_views.sql`:

```bash
python python/load_to_oracle.py
```

### 3. Verify results

```bash
python verification/handcheck.py
python verification/reconcile.py    # checks Python vs Oracle views
```

### 4. Launch local dashboard

```bash
python app.py
```

Then open `http://127.0.0.1:5000` in your browser. It mirrors the 4 Power BI pages (Overview, Restaurant Ranking, Delay Causes with restaurant drill-down, and Data Quality) with interactive city, cuisine, and month filters.

## Test cases

| Test case | What was put in the data | Expected behaviour |
|---|---|---|
| Missing ratings | ~12% of ratings blank | Stay `NULL`, excluded from average rating |
| Very long delivery times | 8 orders of 240-600 min and 2 negative (`-10`) | Flagged as outliers (`is_outlier = 'Y'`), excluded from averages |
| Duplicate orders | 6 repeated rows | Removed during cleaning (6 logged) |
| Few orders | `R040` has only 5 orders, all 5 stars | Excluded from Top 10 (`valid_orders < 30`) |
| Messy IDs | 3 restaurant IDs with spaces/lowercase | Trimmed and uppercased before loading |

## Notes / limitations

- The data is synthetic (`SEED = 19` in `config.py`), so the insights show how the pipeline works rather than real restaurants.
- The 180-minute outlier cutoff and 30-order minimum are configured in `config.py`.
- If two restaurants have the exact same average rating and average delivery time after rounding, they share a rank.
