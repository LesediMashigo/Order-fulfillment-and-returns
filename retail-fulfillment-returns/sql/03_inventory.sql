-- Products that need restocking or look overstocked
SELECT product_id,
       product_name,
       category,
       stock_quantity,
       reorder_point,
       CASE
           WHEN stock_quantity = 0 THEN 'Out of stock'
           WHEN stock_quantity < reorder_point THEN 'Restock'
           ELSE 'Overstock'
       END AS stock_flag
FROM products
WHERE stock_quantity < reorder_point OR stock_quantity > 1000
ORDER BY stock_quantity;
