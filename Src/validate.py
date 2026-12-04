import argparse
import pandas as pd

try:
    from .extract import PROCESSED_DIR, REPORTS_DIR, SQL_DIR
except ImportError:
    from extract import PROCESSED_DIR, REPORTS_DIR, SQL_DIR

def validate_data(use_mysql=False, run='1'):
    names = ['clean_order_lines', 'row_audit', 'monthly_sales']
    if use_mysql:
        try:
            from .db_config import get_connection
        except ImportError:
            from db_config import get_connection
        conn = get_connection()
        cur = conn.cursor()
        cur.execute('USE retail_etl')
        tables = []
        for name in names:
            cur.execute(f'SELECT * FROM {name}')
            tables.append(pd.DataFrame(cur.fetchall(), columns=cur.column_names))
        sql = '\n'.join(x for x in (SQL_DIR / 'verification.sql').read_text().splitlines() if not x.startswith('--'))
        results = []
        for query in sql.split(';'):
            if query.strip():
                cur.execute(query)
                if cur.with_rows:
                    results.append(str(cur.column_names) + '\n' + '\n'.join(map(str,cur.fetchall())))
        cur.close()
        conn.close()
    else:
        tables = [pd.read_csv(PROCESSED_DIR / f'{name}.csv', keep_default_na=False) for name in names]
    clean, audit, monthly = tables
    jan = monthly.query("order_month == '2026-01' and region == 'EAST' and sales_channel == 'APP'")
    checks = {
        'Clean rows': (len(clean), 49000),
        'Invalid rows': (int((audit.reason != 'DUPLICATE_SUPERSEDED').sum()), 400),
        'Superseded rows': (int((audit.reason == 'DUPLICATE_SUPERSEDED').sum()), 600),
        'All source rows exactly once': (sorted(list(clean.source_row)+list(audit.source_row)) == list(range(1,50001)), True),
        'Unique line IDs': (clean.line_id.nunique(), 49000),
        'Monthly groups': (len(monthly), 72),
        'Summary lines': (monthly.line_count.sum(), 49000),
        'Delivered lines': (monthly.delivered_lines.sum(), 36159),
        'Delivered units': (monthly.delivered_units.sum(), 163075),
        'Sales paise': (monthly.net_sales_paise.sum(), 14431580863),
        'January EAST APP': (tuple(jan[['line_count','delivered_lines','delivered_units','net_sales_paise']].iloc[0]), (705,521,2441,216191668))
    }
    lines = ['RETAIL ETL VALIDATION REPORT', 'Source: '+('MySQL' if use_mysql else 'Python output CSVs (not MySQL)')]
    for name,(actual,expected) in checks.items():
        lines.append(f"{'PASS' if actual == expected else 'FAIL'}: {name} - {actual}")
    lines.append(f"Passed: {sum(a==b for a,b in checks.values())}/{len(checks)}")
    lines.append('Region sales (paise): '+str(monthly.groupby('region').net_sales_paise.sum().sort_values(ascending=False).to_dict()))
    if use_mysql:
        lines.extend(results)
    report = '\n'.join(lines)+'\n'
    print(report)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    filename = f'mysql_run{run}.txt' if use_mysql else 'validation_report.txt'
    (REPORTS_DIR / filename).write_text(report)
    assert all(a==b for a,b in checks.values())

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Validate retail ETL outputs.')
    parser.add_argument('--mysql', action='store_true', help='Validate MySQL tables instead of CSV outputs')
    parser.add_argument('run', nargs='?', default='1', help='Run number for MySQL validation report')
    args = parser.parse_args()
    validate_data(args.mysql, args.run)
