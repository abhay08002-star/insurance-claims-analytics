-- Top 3 highest-value claims in each region (CTE + RANK window function).
WITH ranked AS (
    SELECT p.region,
           c.claim_id,
           p.product,
           c.claim_amount,
           RANK() OVER (PARTITION BY p.region ORDER BY c.claim_amount DESC) AS rank_in_region
    FROM claims_clean c
    JOIN policies p ON p.policy_id = c.policy_id
)
SELECT region, rank_in_region, claim_id, product, claim_amount
FROM ranked
WHERE rank_in_region <= 3
ORDER BY region, rank_in_region;
