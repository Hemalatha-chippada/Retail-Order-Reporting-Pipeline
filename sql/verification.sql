USE retail_etl;
-- 1. Reconcile all source records.
SELECT (SELECT COUNT(*) FROM clean_order_lines) AS clean_rows,
 (SELECT COUNT(*) FROM row_audit WHERE reason <> 'DUPLICATE_SUPERSEDED') AS validation_failures,
 (SELECT COUNT(*) FROM row_audit WHERE reason = 'DUPLICATE_SUPERSEDED') AS superseded,
 (SELECT COUNT(*) FROM clean_order_lines)+(SELECT COUNT(*) FROM row_audit) AS accounted_rows;
-- 2. Every source row is represented exactly once.
SELECT COUNT(*) AS total_rows, COUNT(DISTINCT source_row) AS unique_source_rows,
 MIN(source_row) AS first_row, MAX(source_row) AS last_row
FROM (SELECT source_row FROM clean_order_lines UNION ALL SELECT source_row FROM row_audit) AS routed;
-- 3. Audit reasons.
SELECT reason, COUNT(*) AS row_count FROM row_audit GROUP BY reason ORDER BY reason;
-- 4. Overall summary.
SELECT COUNT(*) AS groups_count, SUM(line_count) AS total_lines,
 SUM(delivered_lines) AS delivered_lines, SUM(delivered_units) AS delivered_units,
 SUM(net_sales_paise) AS net_sales_paise, SUM(net_sales_paise)/100.00 AS net_sales_inr FROM monthly_sales;
-- 5. Specific acceptance check.
SELECT *, net_sales_paise/100.00 AS net_sales_inr FROM monthly_sales
WHERE order_month='2026-01' AND region='EAST' AND sales_channel='APP';
-- 6. Highest sales region (first result).
SELECT region, SUM(line_count) AS total_lines, SUM(delivered_lines) AS delivered_lines,
 SUM(delivered_units) AS delivered_units, SUM(net_sales_paise)/100.00 AS net_sales_inr
FROM monthly_sales GROUP BY region ORDER BY SUM(net_sales_paise) DESC, region;
-- 7. Compare the source of the summary with summary totals; values must match.
SELECT COUNT(*) AS total_lines, SUM(order_status='DELIVERED') AS delivered_lines,
 SUM(CASE WHEN order_status='DELIVERED' THEN quantity ELSE 0 END) AS delivered_units,
 SUM(recognized_sales_paise) AS net_sales_paise FROM clean_order_lines;
-- 8. Check each group for differences (expect zero rows).
WITH actual AS (
 SELECT order_month,region,sales_channel,COUNT(*) AS line_count,
 SUM(order_status='DELIVERED') AS delivered_lines,
 SUM(CASE WHEN order_status='DELIVERED' THEN quantity ELSE 0 END) AS delivered_units,
 SUM(recognized_sales_paise) AS net_sales_paise FROM clean_order_lines
 GROUP BY order_month,region,sales_channel
)
SELECT a.order_month,a.region,a.sales_channel FROM actual a LEFT JOIN monthly_sales m
 USING(order_month,region,sales_channel)
 WHERE m.order_month IS NULL OR a.line_count<>m.line_count OR a.delivered_lines<>m.delivered_lines
 OR a.delivered_units<>m.delivered_units OR a.net_sales_paise<>m.net_sales_paise
UNION ALL
SELECT m.order_month,m.region,m.sales_channel FROM monthly_sales m LEFT JOIN actual a
 USING(order_month,region,sales_channel) WHERE a.order_month IS NULL;
