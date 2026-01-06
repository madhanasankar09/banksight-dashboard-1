-- Q1: Customers per city and average account balance
SELECT
    c.city,
    COUNT(DISTINCT c.customer_id) AS total_customers,
    ROUND(AVG(a.account_balance), 2) AS avg_account_balance
FROM customers c
JOIN accounts a
ON c.customer_id = a.customer_id
GROUP BY c.city;
