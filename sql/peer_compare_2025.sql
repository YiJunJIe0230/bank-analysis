-- 4.2025 年招商银行 vs 平安银行 指标对照
SELECT
    metric,
    SUM(CASE WHEN bank = '招商银行' THEN value END) AS "招商银行",
    SUM(CASE WHEN bank = '平安银行' THEN value END) AS "平安银行",
    ROUND(
        SUM(CASE WHEN bank = '招商银行' THEN value END)
        - SUM(CASE WHEN bank = '平安银行' THEN value END),
        2
    ) AS "差值_招行减平安"
FROM metrics
WHERE year = 2025
GROUP BY metric
ORDER BY CASE metric
    WHEN 'revenue' THEN 1
    WHEN 'net_profit' THEN 2
    WHEN 'npl_ratio' THEN 3
    WHEN 'provision_coverage' THEN 4
END;
