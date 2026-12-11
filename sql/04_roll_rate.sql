-- Roll rate: how the repayment status changed from August to September,
-- and how this change predicts default in October.
-- Constructs: CTE, CASE, GROUP BY, window function (share inside the August bucket).
WITH buckets AS (
    SELECT
        CASE WHEN pay_status_2 <= 0 THEN '0: no delay'
             WHEN pay_status_2 = 1  THEN '1: 1 month'
             ELSE '2+: 2+ months' END              AS aug_bucket,
        CASE WHEN pay_status_1 <= 0 THEN '0: no delay'
             WHEN pay_status_1 = 1  THEN '1: 1 month'
             ELSE '2+: 2+ months' END              AS sep_bucket,
        default_next_month
    FROM clients
)
SELECT
    aug_bucket,
    sep_bucket,
    COUNT(*)                                                         AS clients,
    ROUND(COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY aug_bucket), 4) AS share_of_aug_bucket,
    ROUND(AVG(default_next_month), 4)                                AS default_rate
FROM buckets
GROUP BY aug_bucket, sep_bucket
ORDER BY aug_bucket, sep_bucket;
