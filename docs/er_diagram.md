# Entity-Relationship Diagram

One restaurant can have many orders (`restaurant.restaurant_id` -> `orders.restaurant_id`, 1:N).

```mermaid
erDiagram
    RESTAURANT ||--o{ ORDERS : receives
    RESTAURANT {
        VARCHAR2_10 restaurant_id PK
        VARCHAR2_100 restaurant_name
        VARCHAR2_40 cuisine
        VARCHAR2_40 city
    }
    ORDERS {
        VARCHAR2_12 order_id PK
        VARCHAR2_10 restaurant_id FK
        DATE order_date
        NUMBER_4_1 distance_km
        NUMBER_3 promised_min
        NUMBER_5 delivery_min
        NUMBER_1 rating
        VARCHAR2_30 delay_cause
        CHAR_1 is_outlier
        CHAR_1 is_delayed
    }
```

Notes:
- `orders.restaurant_id` is indexed (`ix_orders_rest`) and references `restaurant(restaurant_id)`.
- `rating` allows `NULL` for unrated orders.
- `is_outlier` and `is_delayed` are constrained to `'Y'` or `'N'`.
