-- Loss ratio (settled claim cost / premium) and claim frequency by product.
WITH premium AS (
    SELECT product, COUNT(*) AS policies, SUM(annual_premium) AS total_premium
    FROM policies
    GROUP BY product
),
paid AS (
    SELECT p.product,
           COUNT(*)            AS settled_claims,
           SUM(c.claim_amount) AS total_paid
    FROM claims_clean c
    JOIN policies p ON p.policy_id = c.policy_id
    WHERE c.status = 'Settled'
    GROUP BY p.product
)
SELECT pr.product,
       pr.policies,
       COALESCE(pa.settled_claims, 0)                              AS settled_claims,
       ROUND(1.0 * COALESCE(pa.settled_claims, 0) / pr.policies, 3) AS claim_frequency,
       ROUND(pr.total_premium, 0)                                  AS total_premium,
       ROUND(COALESCE(pa.total_paid, 0), 0)                        AS total_paid,
       ROUND(COALESCE(pa.total_paid, 0) / pr.total_premium, 3)     AS loss_ratio
FROM premium pr
LEFT JOIN paid pa ON pa.product = pr.product
ORDER BY loss_ratio DESC;
