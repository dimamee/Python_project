-- Banks of Uzbekistan on the latest date: NPL ratio, rank and market share.
-- Constructs: CTE, subquery, window functions RANK and SUM() OVER.
WITH latest AS (
    SELECT *
    FROM cbu_npl
    WHERE as_of = (SELECT MAX(as_of) FROM cbu_npl)
      AND "group" IN ('state', 'private')
)
SELECT
    bank,
    "group"                                                    AS ownership,
    ROUND(loans_bn_uzs, 0)                                     AS loans_bn_uzs,
    ROUND(loans_bn_uzs / SUM(loans_bn_uzs) OVER (), 4)         AS loan_market_share,
    ROUND(npl_bn_uzs / loans_bn_uzs, 4)                        AS npl_ratio,
    RANK() OVER (ORDER BY npl_bn_uzs / loans_bn_uzs DESC)      AS npl_rank
FROM latest
WHERE loans_bn_uzs >= 1000      -- banks with at least 1 trillion UZS of loans
ORDER BY npl_rank;
