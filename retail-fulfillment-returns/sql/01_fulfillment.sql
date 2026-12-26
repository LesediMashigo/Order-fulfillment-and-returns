-- Late delivery rate by warehouse and shipping method (completed orders)
-- Completed orders are Delivered or Returned; lateness is delivery_days > promised_days.
SELECT warehouse_region,
       shipping_method,
       COUNT(*) AS completed_orders,
       ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
       ROUND(100.0 * SUM(CASE WHEN delivery_days > promised_days THEN 1 ELSE 0 END) / COUNT(*), 1) AS late_pct
FROM orders
WHERE order_status IN ('Delivered', 'Returned')
GROUP BY warehouse_region, shipping_method
ORDER BY late_pct DESC;
