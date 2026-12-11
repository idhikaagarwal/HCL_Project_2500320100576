# Power BI & Local Dashboard Notes

Because `.pbix` files are binary and built inside Power BI Desktop, this folder contains the DAX measures and layout plan used for the report.

If Oracle is running, connect Power BI Desktop to `v_restaurant_summary`, `v_top10_restaurants`, `v_delay_causes`, `v_monthly_summary`, `orders`, and `restaurant`. Otherwise import the CSV files from `data/clean/`.

## Relationship

- `restaurant[restaurant_id]` (1) -> `orders[restaurant_id]` (*)

## DAX Measures

```DAX
Total Orders = COUNTROWS(orders)
Valid Orders = CALCULATE(COUNTROWS(orders), orders[IS_OUTLIER] = "N")
Avg Delivery Min = CALCULATE(AVERAGE(orders[DELIVERY_MIN]), orders[IS_OUTLIER] = "N")
Avg Rating = AVERAGE(orders[RATING])
Delayed % = DIVIDE(CALCULATE(COUNTROWS(orders), orders[IS_OUTLIER] = "N", orders[IS_DELAYED] = "Y"), [Valid Orders])
Unrated Orders = CALCULATE(COUNTROWS(orders), ISBLANK(orders[RATING]))
```

## Report Pages

1. **Overview**: KPI cards (Total Orders, Avg Delivery Min, Avg Rating, Delayed %), slicers for city, cuisine, and month, plus monthly trend line chart.
2. **Restaurant Ranking**: Top 10 table (`valid_orders >= 30`) with average rating bar chart and delivery-time vs rating scatter plot.
3. **Delay Causes**: Delayed orders and average delay minutes by cause, with drill-down from cause to restaurant.
4. **Data Quality**: Audit counts from `docs/data_quality_report.md` (duplicates removed, outliers flagged, missing ratings, R040 check).

An interactive local web version of these 4 pages is also included in `app.py` (`http://127.0.0.1:5000`).
