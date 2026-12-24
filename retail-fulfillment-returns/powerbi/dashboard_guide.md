# Power BI dashboard plan

The dashboard is not built yet. This is the plan.

## Model

1. Import the three files in `data/clean` and name the tables `orders`, `products` and `customers`.
2. Relate `products[product_id]` and `customers[customer_id]` to `orders` (one to many, single direction).
3. Add a date table and relate it to `orders[order_date]`.

## DAX measures

```DAX
Completed Orders =
CALCULATE ( COUNTROWS ( orders ), orders[order_status] IN { "Delivered", "Returned" } )

Return Rate =
DIVIDE (
    CALCULATE ( COUNTROWS ( orders ), orders[order_status] = "Returned" ),
    [Completed Orders]
)

Late Rate =
DIVIDE (
    CALCULATE ( [Completed Orders], orders[is_late] = TRUE () ),
    [Completed Orders]
)

Delivered Net Revenue =
SUMX (
    FILTER ( orders, orders[order_status] = "Delivered" ),
    orders[quantity_ordered] * orders[unit_price] * ( 1 - orders[discount_applied] )
)

Products Below Reorder Point =
COUNTROWS (
    FILTER (
        products,
        NOT ISBLANK ( products[stock_quantity] )
            && products[stock_quantity] < products[reorder_point]
    )
)
```

With no filters, expect 461 completed orders, an 18.7% return rate, a 20.6% late rate and 16 products below reorder point.

## Pages

| Page | Visuals |
| --- | --- |
| Fulfillment | Late rate card, late rate by warehouse and shipping method, monthly trend |
| Returns | Return rate card, return rate by category, return reasons, late vs on time |
| Inventory | Out-of-stock and overstock table, stock against reorder point |
