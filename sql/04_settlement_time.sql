-- Average and slowest settlement times by product, flagging products slower than the overall average.
WITH settled AS (
    SELECT p.product, c.days_to_settle
    FROM claims_clean c
    JOIN policies p ON p.policy_id = c.policy_id
    WHERE c.status = 'Settled' AND c.days_to_settle IS NOT NULL
),
overall AS (
    SELECT AVG(days_to_settle) AS overall_avg FROM settled
)
SELECT s.product,
       COUNT(*)                          AS settled_claims,
       ROUND(AVG(s.days_to_settle), 1)   AS avg_days,
       MAX(s.days_to_settle)             AS max_days,
       CASE WHEN AVG(s.days_to_settle) > o.overall_avg THEN 'Slower than average' ELSE 'On or below average' END AS flag
FROM settled s
CROSS JOIN overall o
GROUP BY s.product
ORDER BY avg_days DESC;
