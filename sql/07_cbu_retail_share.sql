-- Uzbekistan: share of loans to individuals in the total loan portfolio, on January 1 of each year
-- and on the latest available date.
-- Constructs: conditional aggregation (FILTER), GROUP BY, HAVING.
SELECT
    as_of,
    SUM(amount_bn_uzs) FILTER (WHERE loan_type = 'Total loans')          AS total_loans_bn_uzs,
    SUM(amount_bn_uzs) FILTER (WHERE loan_type = 'Loans to individuals') AS individuals_bn_uzs,
    SUM(amount_bn_uzs) FILTER (WHERE loan_type = 'Mortgage loans')       AS mortgage_bn_uzs,
    SUM(amount_bn_uzs) FILTER (WHERE loan_type = 'Microloans')           AS microloans_bn_uzs,
    ROUND(SUM(amount_bn_uzs) FILTER (WHERE loan_type = 'Loans to individuals')
        / SUM(amount_bn_uzs) FILTER (WHERE loan_type = 'Total loans'), 4) AS individuals_share
FROM cbu_loan_types
GROUP BY as_of
HAVING EXTRACT(month FROM as_of) = 1
    OR as_of = (SELECT MAX(as_of) FROM cbu_loan_types)
ORDER BY as_of;
