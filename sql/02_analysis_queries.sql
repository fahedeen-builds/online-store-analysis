USE online_store;

-- Net revenue = orders that were not cancelled or returned (IsRevenue = 1).
-- Pending orders are still counted, change IsRevenue in the Python script if you want to drop them.

-- 1. Overall KPIs
SELECT
    COUNT(*)                                        AS total_orders,
    COUNT(DISTINCT CustomerID)                      AS unique_customers,
    ROUND(SUM(TotalPrice), 2)                       AS gross_sales,
    ROUND(SUM(NetRevenue), 2)                       AS net_revenue,
    ROUND(SUM(NetRevenue) / SUM(IsRevenue), 2)      AS avg_order_value,
    ROUND(100 * SUM(OrderStatus = 'Cancelled') / COUNT(*), 1) AS cancel_rate_pct,
    ROUND(100 * SUM(OrderStatus = 'Returned')  / COUNT(*), 1) AS return_rate_pct
FROM orders;

-- 2. Orders and revenue by status
SELECT
    OrderStatus,
    COUNT(*)                                  AS orders,
    ROUND(SUM(TotalPrice), 2)                 AS order_value,
    ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_orders
FROM orders
GROUP BY OrderStatus
ORDER BY orders DESC;

-- 3. Monthly net revenue with month-over-month growth
WITH monthly AS (
    SELECT YearMonth, ROUND(SUM(NetRevenue), 2) AS revenue
    FROM orders
    GROUP BY YearMonth
)
SELECT
    YearMonth,
    revenue,
    LAG(revenue) OVER (ORDER BY YearMonth) AS prev_month,
    ROUND(100 * (revenue - LAG(revenue) OVER (ORDER BY YearMonth))
          / LAG(revenue) OVER (ORDER BY YearMonth), 1) AS mom_growth_pct
FROM monthly
ORDER BY YearMonth;

-- 4. Jan-Jun comparison across years (2025 data stops at June, so a full-year compare is unfair)
SELECT
    Year,
    COUNT(*)                    AS orders,
    ROUND(SUM(NetRevenue), 2)   AS net_revenue
FROM orders
WHERE Month <= 6
GROUP BY Year
ORDER BY Year;

-- 5. Running total of net revenue
SELECT
    YearMonth,
    ROUND(SUM(NetRevenue), 2) AS revenue,
    ROUND(SUM(SUM(NetRevenue)) OVER (ORDER BY YearMonth), 2) AS running_total
FROM orders
GROUP BY YearMonth
ORDER BY YearMonth;

-- 6. Product ranking with cancel / return rates
SELECT
    Product,
    COUNT(*)                                       AS orders,
    SUM(Quantity)                                  AS units_sold,
    ROUND(SUM(NetRevenue), 2)                      AS net_revenue,
    RANK() OVER (ORDER BY SUM(NetRevenue) DESC)    AS revenue_rank,
    ROUND(100 * SUM(OrderStatus = 'Cancelled') / COUNT(*), 1) AS cancel_pct,
    ROUND(100 * SUM(OrderStatus = 'Returned')  / COUNT(*), 1) AS return_pct
FROM orders
GROUP BY Product
ORDER BY net_revenue DESC;

-- 7. Referral source performance
SELECT
    ReferralSource,
    COUNT(*)                                         AS orders,
    ROUND(SUM(NetRevenue), 2)                        AS net_revenue,
    ROUND(SUM(NetRevenue) / NULLIF(SUM(IsRevenue),0), 2) AS avg_order_value,
    ROUND(100 * SUM(IsRevenue) / COUNT(*), 1)        AS success_rate_pct
FROM orders
GROUP BY ReferralSource
ORDER BY net_revenue DESC;

-- 8. Coupon usage
SELECT
    CouponCode,
    COUNT(*)                                         AS orders,
    ROUND(AVG(TotalPrice), 2)                        AS avg_order_value,
    ROUND(AVG(ItemsInCart), 1)                       AS avg_items_in_cart,
    ROUND(100 * SUM(OrderStatus = 'Cancelled') / COUNT(*), 1) AS cancel_pct
FROM orders
GROUP BY CouponCode
ORDER BY orders DESC;

-- 9. Payment method vs order outcome
SELECT
    PaymentMethod,
    COUNT(*)                                         AS orders,
    ROUND(SUM(NetRevenue), 2)                        AS net_revenue,
    ROUND(100 * SUM(OrderStatus = 'Cancelled') / COUNT(*), 1) AS cancel_pct,
    ROUND(100 * SUM(OrderStatus = 'Returned')  / COUNT(*), 1) AS return_pct
FROM orders
GROUP BY PaymentMethod
ORDER BY orders DESC;

-- 10. Top 10 customers by net revenue
SELECT
    CustomerID,
    COUNT(*)                  AS orders,
    ROUND(SUM(NetRevenue), 2) AS net_revenue,
    DENSE_RANK() OVER (ORDER BY SUM(NetRevenue) DESC) AS spend_rank
FROM orders
GROUP BY CustomerID
ORDER BY net_revenue DESC
LIMIT 10;

-- 11. Repeat customers (placed more than one order)
SELECT
    CustomerID,
    COUNT(*)    AS orders,
    MIN(Date)   AS first_order,
    MAX(Date)   AS last_order,
    DATEDIFF(MAX(Date), MIN(Date)) AS days_between
FROM orders
GROUP BY CustomerID
HAVING COUNT(*) > 1
ORDER BY orders DESC, days_between DESC;

-- 12. RFM segmentation
-- Recency is measured against the last date in the data, not today's date.
WITH rfm_base AS (
    SELECT
        CustomerID,
        DATEDIFF((SELECT MAX(Date) FROM orders), MAX(Date)) AS recency_days,
        COUNT(*)                  AS frequency,
        ROUND(SUM(NetRevenue), 2) AS monetary
    FROM orders
    GROUP BY CustomerID
),
rfm_score AS (
    SELECT
        *,
        NTILE(4) OVER (ORDER BY recency_days DESC) AS r_score,   -- 4 = most recent
        NTILE(4) OVER (ORDER BY frequency)         AS f_score,
        NTILE(4) OVER (ORDER BY monetary)          AS m_score
    FROM rfm_base
)
SELECT
    CASE
        WHEN r_score >= 3 AND m_score >= 3 THEN 'Champions'
        WHEN r_score >= 3                  THEN 'Recent / low spend'
        WHEN m_score >= 3                  THEN 'Big spender, drifting away'
        ELSE 'Low value'
    END AS segment,
    COUNT(*)                AS customers,
    ROUND(AVG(monetary), 2) AS avg_spend
FROM rfm_score
GROUP BY segment
ORDER BY customers DESC;

-- 13. Orders by day of week
SELECT
    DAYNAME(Date)            AS weekday,
    COUNT(*)                 AS orders,
    ROUND(SUM(NetRevenue),2) AS net_revenue
FROM orders
GROUP BY DAYNAME(Date), DAYOFWEEK(Date)
ORDER BY DAYOFWEEK(Date);
