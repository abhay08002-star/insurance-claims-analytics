-- Monthly claim volume with month-over-month change and a 3-month rolling average (window functions).
WITH monthly AS (
    SELECT strftime('%Y-%m', claim_date) AS month,
           COUNT(*)                      AS claims,
           ROUND(SUM(claim_amount), 0)   AS total_amount
    FROM claims_clean
    GROUP BY month
)
SELECT month,
       claims,
       total_amount,
       claims - LAG(claims) OVER (ORDER BY month)                         AS mom_change,
       ROUND(AVG(claims) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1) AS rolling_3m_avg
FROM monthly
ORDER BY month;
