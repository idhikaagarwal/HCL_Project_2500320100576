# Data Quality Report

| Check | Count |
|---|---|
| Rows in raw orders file | 3006 |
| Restaurant ids with spaces or lowercase (fixed) | 3 |
| Duplicate orders removed | 6 |
| Orders with unknown restaurant (dropped) | 0 |
| Orders with no rating (kept as NULL) | 360 |
| Delivery times outside 1-180 min (flagged, not deleted) | 10 |

Orders after cleaning: 3000
Restaurants with at least 30 valid orders: 39
Delayed orders (valid only): 760
Low-volume test check: R040 has only 5 valid orders (avg rating 5.00), so it is excluded from the Top 10 list.
