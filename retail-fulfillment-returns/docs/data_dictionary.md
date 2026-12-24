# Data dictionary

## orders

| Column | Meaning |
| --- | --- |
| order_id | Order identifier (unique after cleaning) |
| customer_id | Links to customers |
| product_id | Links to products |
| order_date | Date placed (mixed formats in the raw file) |
| quantity_ordered | Units; 15 or more is a bulk order |
| unit_price | Price per unit before discount, USD |
| discount_applied | Fraction off (0.15 = 15%) |
| shipping_cost | Shipping fee, USD; 0 = free |
| order_status | Delivered, Returned, Cancelled, Shipped or Processing |
| payment_method | How the customer paid |
| delivery_days | Days from order to delivery |
| sales_channel | Website, Mobile App or Marketplace |
| warehouse_region | Fulfilling warehouse |
| shipping_method | Express, Standard or Economy |
| promised_days | Promised delivery time |
| ship_date | Date dispatched |
| delivery_date | Date received |
| is_returned | 1 = returned |
| return_date | Date returned |
| return_reason | Reason for return |
| customer_rating | 1 to 5 |
| is_late | Clean file only: delivery_days exceeds promised_days |
| flag_bulk | Clean file only: quantity of 15 or more |
| flag_extreme_delay | Clean file only: 25 days or more |
| flag_discount_over_40 | Clean file only: discount above 40% |
| flag_shipping_outlier | Clean file only: fee of 90 USD or more |

## products

| Column | Meaning |
| --- | --- |
| product_id | Product identifier |
| product_name | Invented name |
| category | Product category |
| subcategory | Group within the category |
| unit_cost | Cost per unit, USD |
| list_price | Standard selling price, USD |
| supplier_id | Supplier identifier |
| launch_date | Date first sold |
| stock_quantity | Units on hand on 1 November 2026 |
| reorder_point | Illustrative threshold: 20 + 1.5 × units ordered, excluding cancellations |

## customers

| Column | Meaning |
| --- | --- |
| customer_id | Customer identifier |
| signup_date | Account creation date |
| customer_segment | Consumer, Small Business, Corporate or VIP |
| country | Country |
| state | State, province or nation |
| age_group | Age band |
| lifetime_value_tier | By net revenue: Platinum top 5%, Gold next 15%, Silver next 30%, Bronze the rest |
