-- Uzbekistan banking system: NPL ratio by month and its change over 12 months.
-- Constructs: CTE, window function LAG.
WITH system AS (
    SELECT
        as_of,
        loans_bn_uzs,
        npl_bn_uzs,
        npl_bn_uzs / loans_bn_uzs AS npl_ratio
    FROM cbu_npl
    WHERE bank = 'TOTAL'
)
SELECT
    as_of,
    ROUND(loans_bn_uzs, 0)                                         AS loans_bn_uzs,
    ROUND(npl_bn_uzs, 0)                                           AS npl_bn_uzs,
    ROUND(npl_ratio, 4)                                            AS npl_ratio,
    ROUND(npl_ratio - LAG(npl_ratio, 12) OVER (ORDER BY as_of), 4) AS npl_ratio_change_12m,
    ROUND(loans_bn_uzs / LAG(loans_bn_uzs, 12) OVER (ORDER BY as_of) - 1, 4) AS loan_growth_12m
FROM system
ORDER BY as_of;
