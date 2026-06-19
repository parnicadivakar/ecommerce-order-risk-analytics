CREATE SCHEMA ecommerce;

CREATE TABLE ecommerce.customers (
    customer_id VARCHAR(50),
    customer_unique_id VARCHAR(50),
    customer_zip_code_prefix INT,
    customer_city VARCHAR(100),
    customer_state VARCHAR(10)
);

CREATE TABLE ecommerce.orders (
    order_id VARCHAR(50),
    customer_id VARCHAR(50),
    order_status VARCHAR(30),
    order_purchase_timestamp TIMESTAMP,
    order_approved_at TIMESTAMP,
    order_delivered_carrier_date TIMESTAMP,
    order_delivered_customer_date TIMESTAMP,
    order_estimated_delivery_date TIMESTAMP
);

CREATE TABLE ecommerce.reviews (
    review_id VARCHAR(50),
    order_id VARCHAR(50),
    review_score INT,
    review_comment_title TEXT,
    review_comment_message TEXT,
    review_creation_date DATE,
    review_answer_timestamp TIMESTAMP
);

CREATE TABLE ecommerce.sellers (
    seller_id VARCHAR(50),
    seller_zip_code_prefix INT,
    seller_city VARCHAR(100),
    seller_state VARCHAR(10)
);

CREATE TABLE ecommerce.products (
    product_id VARCHAR(50),
    product_category_name VARCHAR(100),
    product_name_lenght FLOAT,
    product_description_lenght FLOAT,
    product_photos_qty FLOAT,
    product_weight_g FLOAT,
    product_length_cm FLOAT,
    product_height_cm FLOAT,
    product_width_cm FLOAT
);

CREATE TABLE ecommerce.order_items (
    order_id VARCHAR(50),
    order_item_id INT,
    product_id VARCHAR(50),
    seller_id VARCHAR(50),
    shipping_limit_date TIMESTAMP,
    price NUMERIC(10,2),
    freight_value NUMERIC(10,2)
);

SELECT table_name
FROM information_schema.tables
WHERE table_schema='ecommerce';


SELECT 'customers' AS table_name, COUNT(*) FROM ecommerce.customers
UNION ALL
SELECT 'orders', COUNT(*) FROM ecommerce.orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM ecommerce.order_items
UNION ALL
SELECT 'products', COUNT(*) FROM ecommerce.products
UNION ALL
SELECT 'sellers', COUNT(*) FROM ecommerce.sellers
UNION ALL
SELECT 'reviews', COUNT(*) FROM ecommerce.reviews;

--Identify Primary Keys
--customers
SELECT COUNT(*) AS total_rows,
COUNT(DISTINCT customer_id) AS unique_customer_ids
FROM ecommerce.customers;

--orders
SELECT COUNT(*) AS total_rows,
COUNT(DISTINCT order_id) AS unique_order_ids
FROM ecommerce.orders;

--products
SELECT COUNT(*) AS total_rows,
COUNT(DISTINCT product_id) AS unique_product_ids
FROM ecommerce.products;

--sellers
SELECT COUNT(*) AS total_rows,
COUNT(DISTINCT seller_id) AS unique_seller_ids
FROM ecommerce.sellers;

--reviews
SELECT COUNT(*) AS total_rows,
COUNT(DISTINCT review_id) AS unique_review_ids
FROM ecommerce.reviews;

--orders->customer
SELECT COUNT(*)
FROM ecommerce.orders o
LEFT JOIN ecommerce.customers c
ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL;

--reviews->orders
SELECT COUNT(*)
FROM ecommerce.reviews r
LEFT JOIN ecommerce.orders o
ON r.order_id = o.order_id
WHERE o.order_id IS NULL;

--order item->order
SELECT COUNT(*)
FROM ecommerce.order_items oi
LEFT JOIN ecommerce.orders o
ON oi.order_id = o.order_id
WHERE o.order_id IS NULL;

--order item->product
SELECT COUNT(*)
FROM ecommerce.order_items oi
LEFT JOIN ecommerce.products p
ON oi.product_id = p.product_id
WHERE p.product_id IS NULL;

--order items->seller
SELECT COUNT(*)
FROM ecommerce.order_items oi
LEFT JOIN ecommerce.sellers s
ON oi.seller_id = s.seller_id
WHERE s.seller_id IS NULL;


--master order risk view data
CREATE OR REPLACE VIEW ecommerce.master_order_risk_view AS

SELECT
    o.order_id,
    o.customer_id,
    c.customer_state,
    c.customer_city,

    o.order_status,
    o.order_purchase_timestamp,
    o.order_estimated_delivery_date,
    o.order_delivered_customer_date,

    r.review_score,

    oi.order_item_id,
    oi.price,
    oi.freight_value,

    p.product_id,
    p.product_category_name,
    p.product_weight_g,
    p.product_length_cm,
    p.product_height_cm,
    p.product_width_cm,

    s.seller_id,
    s.seller_state,

    CASE
        WHEN o.order_delivered_customer_date IS NOT NULL
        THEN DATE_PART(
                'day',
                o.order_delivered_customer_date -
                o.order_estimated_delivery_date
             )
        ELSE NULL
    END AS delivery_delay_days

FROM ecommerce.orders o

LEFT JOIN ecommerce.customers c
ON o.customer_id = c.customer_id

LEFT JOIN ecommerce.reviews r
ON o.order_id = r.order_id

LEFT JOIN ecommerce.order_items oi
ON o.order_id = oi.order_id

LEFT JOIN ecommerce.products p
ON oi.product_id = p.product_id

LEFT JOIN ecommerce.sellers s
ON oi.seller_id = s.seller_id;

SELECT *
FROM ecommerce.master_order_risk_view
LIMIT 10;

SELECT COUNT(*)
FROM ecommerce.master_order_risk_view;

---Create Enhanced Analytics View

CREATE OR REPLACE VIEW ecommerce.master_order_risk_enhanced AS

SELECT *,
    
    (price + freight_value) AS order_value,

    CASE
        WHEN delivery_delay_days > 7 THEN 'High Delay'
        WHEN delivery_delay_days BETWEEN 1 AND 7 THEN 'Medium Delay'
        WHEN delivery_delay_days <= 0 THEN 'On Time'
        ELSE 'Unknown'
    END AS delivery_status,

    CASE
        WHEN review_score >= 4 THEN 'Satisfied'
        WHEN review_score = 3 THEN 'Neutral'
        WHEN review_score <= 2 THEN 'Dissatisfied'
        ELSE 'No Review'
    END AS customer_satisfaction,

    CASE
        WHEN order_status = 'canceled'
             OR review_score <= 2
             OR delivery_delay_days > 7
        THEN 'High Risk'

        WHEN delivery_delay_days BETWEEN 1 AND 7
             OR review_score = 3
        THEN 'Medium Risk'

        ELSE 'Low Risk'
    END AS risk_level

FROM ecommerce.master_order_risk_view;

SELECT *
FROM ecommerce.master_order_risk_enhanced
LIMIT 10;

SELECT
    order_value,
    delivery_status,
    customer_satisfaction,
    risk_level
FROM ecommerce.master_order_risk_enhanced
LIMIT 10;

--Create KPI Queries
--KPI 1: Total Orders
SELECT COUNT(DISTINCT order_id) AS total_orders
FROM ecommerce.master_order_risk_enhanced;

--KPI 2: Total Revenue
SELECT ROUND(SUM(order_value),2) AS total_revenue
FROM ecommerce.master_order_risk_enhanced;

--KPI 3: Average Review Score
SELECT ROUND(AVG(review_score),2) AS avg_review_score
FROM ecommerce.master_order_risk_enhanced;

--KPI 4: Total Customers
SELECT COUNT(DISTINCT customer_id) AS total_customers
FROM ecommerce.master_order_risk_enhanced;

--KPI 5: Total Sellers
SELECT COUNT(DISTINCT seller_id) AS total_sellers
FROM ecommerce.master_order_risk_enhanced;

--Dashboard 2: Risk Analytics KPIs

--High Risk Orders
SELECT COUNT(DISTINCT order_id) AS high_risk_orders
FROM ecommerce.master_order_risk_enhanced
WHERE risk_level = 'High Risk';

--Medium Risk Orders
SELECT COUNT(DISTINCT order_id) AS medium_risk_orders
FROM ecommerce.master_order_risk_enhanced
WHERE risk_level = 'Medium Risk';

--Low Risk Orders
SELECT COUNT(DISTINCT order_id) AS low_risk_orders
FROM ecommerce.master_order_risk_enhanced
WHERE risk_level = 'Low Risk';

--Dashboard 3: Delivery Analytics

--Average Delivery Delay
SELECT ROUND(AVG(delivery_delay_days),2)
AS avg_delivery_delay
FROM ecommerce.master_order_risk_enhanced;

--Delayed Orders
SELECT COUNT(DISTINCT order_id)
FROM ecommerce.master_order_risk_enhanced
WHERE delivery_delay_days > 0;

--Dashboard 4: Customer Satisfaction
SELECT
customer_satisfaction,
COUNT(*) AS total_orders
FROM ecommerce.master_order_risk_enhanced
GROUP BY customer_satisfaction;

--Dashboard 5: Risk by State
SELECT
customer_state,
risk_level,
COUNT(*) AS total_orders
FROM ecommerce.master_order_risk_enhanced
GROUP BY customer_state,risk_level
ORDER BY total_orders DESC;

--View 1: Seller Performance View

CREATE OR REPLACE VIEW ecommerce.seller_performance_view AS

SELECT
    seller_id,
    seller_state,

    COUNT(DISTINCT order_id) AS total_orders,

    ROUND(SUM(order_value),2) AS total_revenue,

    ROUND(AVG(review_score),2) AS avg_review_score,

    ROUND(AVG(delivery_delay_days)::numeric,2) AS avg_delay

FROM ecommerce.master_order_risk_enhanced

GROUP BY seller_id,seller_state;

SELECT *
FROM ecommerce.seller_performance_view
LIMIT 10;

--View 2: Product Risk View
CREATE OR REPLACE VIEW ecommerce.product_risk_view AS

SELECT
    product_category_name,

    COUNT(*) AS total_orders,

    ROUND(AVG(review_score),2) AS avg_review_score,

    ROUND(AVG(delivery_delay_days)::numeric,2) AS avg_delay,

    ROUND(SUM(order_value),2) AS revenue

FROM ecommerce.master_order_risk_enhanced

GROUP BY product_category_name;

SELECT *
FROM ecommerce.product_risk_view
LIMIT 10;

--View 3: Customer Risk View

CREATE OR REPLACE VIEW ecommerce.customer_risk_view AS

SELECT
    customer_state,

    COUNT(*) AS total_orders,

    ROUND(AVG(review_score),2) AS avg_review_score,

    ROUND(AVG(delivery_delay_days)::numeric,2) AS avg_delay,

    ROUND(SUM(order_value),2) AS revenue

FROM ecommerce.master_order_risk_enhanced

GROUP BY customer_state;

SELECT *
FROM ecommerce.customer_risk_view
LIMIT 10;

/* =====================================================
   STREAMLIT ANALYTICS SUPPORT VIEWS
   ===================================================== */

/* 1. Order Revenue View */

CREATE OR REPLACE VIEW ecommerce.order_revenue_view AS

SELECT
    order_id,
    ROUND(SUM(price + freight_value), 2) AS total_order_value
FROM ecommerce.order_items
GROUP BY order_id;


/* 2. Monthly Risk Trend View */

CREATE OR REPLACE VIEW ecommerce.monthly_risk_trend AS

SELECT
    DATE_TRUNC('month', order_purchase_timestamp) AS month,
    risk_level,
    COUNT(*) AS total_orders

FROM ecommerce.master_order_risk_enhanced

GROUP BY
    DATE_TRUNC('month', order_purchase_timestamp),
    risk_level

ORDER BY month;


/* 3. Revenue At Risk View */

CREATE OR REPLACE VIEW ecommerce.revenue_at_risk AS

SELECT
    risk_level,
    ROUND(SUM(order_value), 2) AS revenue

FROM (
    SELECT DISTINCT
        order_id,
        risk_level,
        order_value
    FROM ecommerce.master_order_risk_enhanced
) t

GROUP BY risk_level;


/* 4. High Risk Orders View */

CREATE OR REPLACE VIEW ecommerce.high_risk_orders AS

SELECT
    order_id,
    customer_state,
    seller_state,
    order_value,
    delivery_delay_days,
    review_score,
    customer_satisfaction

FROM ecommerce.master_order_risk_enhanced

WHERE risk_level = 'High Risk';

/* 5.. state_risk_summary */

CREATE OR REPLACE VIEW ecommerce.state_risk_summary AS

SELECT
    customer_state,
    risk_level,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(order_value),2) AS revenue

FROM ecommerce.master_order_risk_enhanced

GROUP BY
    customer_state,
    risk_level;


/* =====================================================
   QUICK CHECKS
   ===================================================== */

SELECT *
FROM ecommerce.monthly_risk_trend
LIMIT 10;

SELECT *
FROM ecommerce.revenue_at_risk;

SELECT *
FROM ecommerce.high_risk_orders
LIMIT 10;