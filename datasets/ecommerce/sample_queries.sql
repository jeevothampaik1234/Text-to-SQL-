SELECT c.name, o.id AS order_id, o.amount
FROM customers c
JOIN orders o ON c.id = o.customer_id;

SELECT p.name, oi.quantity, oi.unit_price
FROM products p
JOIN order_items oi ON p.id = oi.product_id;

SELECT c.name, p.name AS product_name, oi.quantity
FROM customers c
JOIN orders o ON c.id = o.customer_id
JOIN order_items oi ON o.id = oi.order_id
JOIN products p ON oi.product_id = p.id;
