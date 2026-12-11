-- Credit limit deciles: is a higher limit linked to lower risk?
-- Constructs: CTE, window function NTILE, GROUP BY.
WITH ranked AS (
    SELECT
        client_id,
        limit_bal,
        utilization,
        default_next_month,
        NTILE(10) OVER (ORDER BY limit_bal) AS limit_decile
    FROM clients
)
SELECT
    limit_decile,
    MIN(limit_bal)                       AS min_limit,
    MAX(limit_bal)                       AS max_limit,
    COUNT(*)                             AS clients,
    ROUND(AVG(utilization), 3)           AS avg_utilization,
    ROUND(AVG(default_next_month), 4)    AS default_rate
FROM ranked
GROUP BY limit_decile
ORDER BY limit_decile;
