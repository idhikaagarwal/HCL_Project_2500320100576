# KPI Definitions

All calculations in Python, Oracle SQL, and the dashboard follow these rules.

| KPI / Rule | Definition & Formula |
|---|---|
| Delivery time | Minutes elapsed from order placed to order delivered (`delivery_min`). |
| Valid delivery window | `1 <= delivery_min <= 180`. Orders outside this range (0, negative, or > 180 min) get `is_outlier = 'Y'`. They stay in the database for auditability, but are excluded from delivery-time and delay averages. |
| Missing rating | Stored as `NULL` (not `0`). Excluded from `AVG(rating)` and counted separately under `rated_orders` / unrated count. |
| Delayed order | `is_delayed = 'Y'` when `delivery_min > promised_min`, else `'N'`. |
| Delay minutes | `delay_min = delivery_min - promised_min` for delayed orders, `0` otherwise. |
| Delay cause | `"None"` when `is_delayed = 'N'`. `"Not recorded"` when `is_delayed = 'Y'` and raw `delay_cause` is blank. |
| Duplicate orders | Same `order_id`. Keep the first row and drop subsequent duplicates. |
| Total orders | Count of all cleaned orders for a restaurant. |
| Valid orders | Count of cleaned orders where `is_outlier = 'N'`. |
| Avg delivery time | `AVG(delivery_min)` across orders with `is_outlier = 'N'`, rounded to 2 decimal places. |
| Avg rating | `AVG(rating)` across all non-null ratings for the restaurant, rounded to 2 decimal places. |
| Delayed % | `100 * (count of valid orders with is_delayed = 'Y') / valid_orders`, rounded to 2 decimal places. |
| Top 10 ranking | Eligible restaurants must have `valid_orders >= 30` and a non-null `avg_rating`. Ranked by `avg_rating DESC`, then `avg_delivery_min ASC` to break ties. |
| Delay cause share % | `100 * delayed_orders_for_cause / total_valid_delayed_orders`, rounded to 2 decimal places. |
