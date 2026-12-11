-- Default rate by education level.
-- Constructs: JOIN with a dimension table, GROUP BY, HAVING.
SELECT
    e.label                              AS education,
    COUNT(*)                             AS clients,
    SUM(c.default_next_month)            AS defaults,
    ROUND(AVG(c.default_next_month), 4)  AS default_rate,
    ROUND(AVG(c.limit_bal), 0)           AS avg_limit
FROM clients AS c
JOIN dim_education AS e
    ON c.education = e.code
GROUP BY e.label
HAVING COUNT(*) >= 100          -- ignore tiny groups
ORDER BY default_rate DESC;
