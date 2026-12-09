-- ==========================================
-- DIMENSION TABLES
-- ==========================================

-- Users Dimension
CREATE TABLE dim_users AS (
    SELECT DISTINCT user_id
    FROM orders
);

-- Products Dimension
CREATE TABLE dim_products AS (
    SELECT product_id, product_name
    FROM products
);

-- Aisles Dimension
CREATE TABLE dim_aisles AS (
    SELECT aisle_id, aisle
    FROM aisles
);

-- Departments Dimension
CREATE TABLE dim_departments AS (
    SELECT department_id, department
    FROM departments
);

-- Orders Dimension
CREATE TABLE dim_orders AS (
    SELECT
        order_id,
        order_number,
        order_dow,
        order_hour_of_day,
        days_since_prior_order
    FROM orders
);


-- ==========================================
-- DIMENSION PRIMARY KEYS
-- ==========================================

ALTER TABLE dim_users
ADD PRIMARY KEY (user_id);

ALTER TABLE dim_products
ADD PRIMARY KEY (product_id);

ALTER TABLE dim_aisles
ADD PRIMARY KEY (aisle_id);

ALTER TABLE dim_departments
ADD PRIMARY KEY (department_id);

ALTER TABLE dim_orders
ADD PRIMARY KEY (order_id);


-- ==========================================
-- FACT TABLE
-- Grain: One row per product per order
-- ==========================================

CREATE TABLE fact_order_products AS (
    SELECT
        op.order_id,
        op.product_id,
        o.user_id,
        p.department_id,
        p.aisle_id,
        op.add_to_cart_order,
        op.reordered
    FROM order_products op
    JOIN orders o
        ON op.order_id = o.order_id
    JOIN products p
        ON op.product_id = p.product_id
);


-- ==========================================
-- FACT TABLE PRIMARY KEY
-- ==========================================

ALTER TABLE fact_order_products
ADD PRIMARY KEY (order_id, product_id);


-- ==========================================
-- FACT TABLE FOREIGN KEYS
-- ==========================================

ALTER TABLE fact_order_products
ADD FOREIGN KEY (order_id)
REFERENCES dim_orders(order_id),

ADD FOREIGN KEY (product_id)
REFERENCES dim_products(product_id),

ADD FOREIGN KEY (user_id)
REFERENCES dim_users(user_id),

ADD FOREIGN KEY (department_id)
REFERENCES dim_departments(department_id),

ADD FOREIGN KEY (aisle_id)
REFERENCES dim_aisles(aisle_id);