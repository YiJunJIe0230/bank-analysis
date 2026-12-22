-- 4.按 银行 + 指标 计算同比 / 百分点变化
SELECT
    bank,
    metric,
    year,
    prev_year,
    value,
    prev_value,
    CASE
        WHEN metric IN ('revenue', 'net_profit')
        THEN ROUND((value - prev_value) / prev_value * 100, 2)
    END AS yoy_pct,
    CASE
        WHEN metric IN ('npl_ratio', 'provision_coverage')
        THEN ROUND(value - prev_value, 2)
    END AS pp_change
FROM (
    SELECT
        bank,
        metric,
        year,
        value,
        LAG(year)  OVER (PARTITION BY bank, metric ORDER BY year) AS prev_year,
        LAG(value) OVER (PARTITION BY bank, metric ORDER BY year) AS prev_value
    FROM metrics
) AS t
WHERE prev_year IS NOT NULL
ORDER BY metric, bank, year;
