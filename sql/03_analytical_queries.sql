-- ==========================================
-- 1. Total products ordered per department
-- ==========================================

SELECT
    d.department,
    COUNT(*) AS total_products_ordered
FROM fact_order_products fop
JOIN dim_departments d
    ON fop.department_id = d.department_id
GROUP BY d.department
ORDER BY total_products_ordered DESC;


-- ==========================================
-- 2. Top 5 aisles with the most reorders
-- ==========================================

SELECT
    a.aisle,
    COUNT(*) AS total_reordered
FROM fact_order_products fop
JOIN dim_aisles a
    ON fop.aisle_id = a.aisle_id
WHERE fop.reordered = 1
GROUP BY a.aisle
ORDER BY total_reordered DESC
LIMIT 5;


-- ==========================================
-- 3. Average basket size by day of the week
-- ==========================================

WITH basket_size AS (
    SELECT
        order_id,
        COUNT(*) AS total_products
    FROM fact_order_products
    GROUP BY order_id
)
SELECT
    o.order_dow,
    ROUND(AVG(b.total_products), 2) 
        AS avg_products_per_order
FROM basket_size b
JOIN dim_orders o
    ON b.order_id = o.order_id
GROUP BY o.order_dow
ORDER BY o.order_dow;


-- ==========================================
-- 4. Top 10 users by unique products ordered
-- ==========================================

SELECT
    u.user_id,
    COUNT(DISTINCT fop.product_id)
        AS unique_products_ordered
FROM fact_order_products fop
JOIN dim_users u
    ON fop.user_id = u.user_id
GROUP BY u.user_id
ORDER BY unique_products_ordered DESC
LIMIT 10;