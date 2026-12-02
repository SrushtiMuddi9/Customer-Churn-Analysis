-- 1. Overall churn KPIs
SELECT COUNT(*) AS total_customers,
       SUM(churned) AS churned_customers,
       ROUND(100.0 * SUM(churned) / COUNT(*), 2) AS churn_rate_pct
FROM customers;

-- 2. Churn by tenure group
SELECT tenure_group, COUNT(*) AS customers,
       SUM(churned) AS churned_customers,
       ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct
FROM customers
GROUP BY tenure_group
ORDER BY churn_rate_pct DESC;

-- 3. Churn by recency
SELECT recency_group, COUNT(*) AS customers,
       ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct
FROM customers
GROUP BY recency_group
ORDER BY churn_rate_pct DESC;

-- 4. High-risk customers for retention follow-up
SELECT customer_id, tenure_months, recency_days, support_tickets,
       satisfaction_score, churn_probability, risk_band
FROM customers
WHERE risk_band = 'High'
ORDER BY churn_probability DESC
LIMIT 100;

-- 5. Customer value vs churn
SELECT customer_value_band, COUNT(*) AS customers,
       ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct,
       ROUND(AVG(monetary_value), 2) AS avg_customer_value
FROM customers
GROUP BY customer_value_band
ORDER BY avg_customer_value DESC;

-- 6. Potential operational drivers
SELECT
  CASE WHEN support_tickets >= 3 THEN '3+ tickets' ELSE '0-2 tickets' END AS ticket_group,
  COUNT(*) AS customers,
  ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct
FROM customers
GROUP BY ticket_group;

-- 7. Data quality check: duplicates
SELECT customer_id, COUNT(*) AS record_count
FROM customers
GROUP BY customer_id
HAVING COUNT(*) > 1;

-- 8. Compare retained and churned customer behavior
SELECT churn_status,
       ROUND(AVG(tenure_months),2) AS avg_tenure,
       ROUND(AVG(recency_days),2) AS avg_recency,
       ROUND(AVG(satisfaction_score),2) AS avg_satisfaction,
       ROUND(AVG(support_tickets),2) AS avg_support_tickets,
       ROUND(AVG(monetary_value),2) AS avg_value
FROM customers
GROUP BY churn_status;
