INSERT INTO customers (id, name, email, city) VALUES
(1, 'Aarav Mehta', 'aarav@example.com', 'Delhi'),
(2, 'Priya Sharma', 'priya@example.com', 'Mumbai'),
(3, 'Rohan Das', 'rohan@example.com', 'Bengaluru');

INSERT INTO orders (id, customer_id, order_date, status, amount) VALUES
(101, 1, '2026-04-01', 'shipped', 4200.00),
(102, 2, '2026-04-02', 'processing', 1800.00),
(103, 1, '2026-04-05', 'delivered', 950.00),
(104, 3, '2026-04-08', 'shipped', 2750.00);

INSERT INTO products (id, name, category, price) VALUES
(201, 'Wireless Mouse', 'Electronics', 850.00),
(202, 'Mechanical Keyboard', 'Electronics', 2350.00),
(203, 'Notebook Set', 'Stationery', 300.00),
(204, 'Desk Lamp', 'Home', 1200.00);

INSERT INTO order_items (id, order_id, product_id, quantity, unit_price) VALUES
(301, 101, 202, 1, 2350.00),
(302, 101, 204, 1, 1200.00),
(303, 102, 201, 2, 850.00),
(304, 103, 203, 3, 300.00),
(305, 104, 204, 1, 1200.00),
(306, 104, 201, 1, 850.00);
