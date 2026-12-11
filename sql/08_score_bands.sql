-- Model score bands on the test set: actual default rate, expected loss and
-- the cumulative share of all defaulters captured from the riskiest band down.
-- Parameter: $lgd (loss given default), passed from Python.
-- Constructs: two CTEs, NTILE, GROUP BY, running total with SUM() OVER (ORDER BY ...).
WITH test AS (
    SELECT
        s.client_id,
        s.pd_score,
        c.default_next_month,
        c.exposure,
        NTILE(10) OVER (ORDER BY s.pd_score DESC) AS risk_band   -- 1 = riskiest 10%
    FROM scores AS s
    JOIN clients AS c USING (client_id)
    WHERE s.split = 'test'
),
bands AS (
    SELECT
        risk_band,
        COUNT(*)                                   AS clients,
        ROUND(MIN(pd_score), 3)                    AS min_pd,
        ROUND(MAX(pd_score), 3)                    AS max_pd,
        ROUND(AVG(pd_score), 4)                    AS avg_predicted_pd,
        ROUND(AVG(default_next_month), 4)          AS actual_default_rate,
        SUM(default_next_month)                    AS defaults,
        ROUND(SUM(pd_score * exposure * $lgd), 0) AS expected_loss
    FROM test
    GROUP BY risk_band
)
SELECT
    *,
    ROUND(SUM(defaults) OVER (ORDER BY risk_band) / SUM(defaults) OVER (), 4) AS cum_share_of_defaults
FROM bands
ORDER BY risk_band;
