-- Default rate by repayment status in the latest month (September 2005).
-- Constructs: LEFT JOIN with a dimension table, GROUP BY, window function (share of all clients).
SELECT
    c.pay_status_1                                   AS status_code,
    COALESCE(p.description, 'delay ' || c.pay_status_1 || ' months') AS status,
    COUNT(*)                                         AS clients,
    ROUND(COUNT(*) / SUM(COUNT(*)) OVER (), 4)       AS share_of_clients,
    ROUND(AVG(c.default_next_month), 4)              AS default_rate
FROM clients AS c
LEFT JOIN dim_pay_status AS p
    ON c.pay_status_1 = p.code
GROUP BY c.pay_status_1, p.description
ORDER BY c.pay_status_1;
