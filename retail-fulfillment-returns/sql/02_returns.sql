-- Return rate by category, split by late vs on-time delivery
-- Completed orders are Delivered or Returned; lateness is delivery_days > promised_days.
SELECT p.category,
       CASE WHEN o.delivery_days > o.promised_days THEN 'Late' ELSE 'On time' END AS delivery,
       COUNT(*) AS completed_orders,
       ROUND(100.0 * SUM(o.is_returned) / COUNT(*), 1) AS return_pct
FROM orders AS o
JOIN products AS p ON p.product_id = o.product_id
WHERE o.order_status IN ('Delivered', 'Returned')
GROUP BY p.category, delivery
ORDER BY p.category, delivery;
