import pandas as pd
import re
from datetime import datetime
try:
    from .extract import PROCESSED_DIR, extract_data
except ImportError:
    from extract import PROCESSED_DIR, extract_data

required = 'line_id order_id customer_id sku category payment_method warehouse_code'.split()

def parse_date(value, pattern, fmt):
    if not re.fullmatch(pattern, value):
        return None
    try:
        return datetime.strptime(value, fmt)
    except ValueError:
        return None

def order_date(value):
    return (parse_date(value, r'[0-9]{4}-[0-9]{2}-[0-9]{2}', '%Y-%m-%d')
            or parse_date(value, r'[0-9]{2}/[0-9]{2}/[0-9]{4}', '%d/%m/%Y'))

def updated_at(value):
    return parse_date(value, r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}', '%Y-%m-%dT%H:%M:%S')

def number_ok(value, low, high):
    digits = value.lstrip('0') or '0'
    return bool(re.fullmatch(r'[0-9]+', value)) and len(digits) <= 3 and low <= int(digits) <= high

def validate(row):
    if any(row[c] == '' for c in required): return 'MISSING_REQUIRED'
    if not order_date(row.order_date): return 'INVALID_ORDER_DATE'
    if not updated_at(row.updated_at): return 'INVALID_UPDATED_AT'
    if not number_ok(row.quantity, 1, 100): return 'INVALID_QUANTITY'
    if not re.fullmatch(r'[0-9]{1,7}\.[0-9]{2}', row.unit_price) or int(row.unit_price.replace('.', '')) == 0: return 'INVALID_PRICE'
    if not number_ok(row.discount_pct or '0', 0, 100): return 'INVALID_DISCOUNT'
    if row.region not in ['EAST', 'NORTH', 'SOUTH', 'WEST']: return 'INVALID_REGION'
    if row.sales_channel not in ['APP', 'STORE', 'WEB']: return 'INVALID_SALES_CHANNEL'
    if row.order_status not in ['DELIVERED', 'SHIPPED', 'CANCELLED', 'RETURNED']: return 'INVALID_ORDER_STATUS'
    return ''


def transform_data():
    raw, df = extract_data()
    reasons = df.apply(validate, axis=1)
    valid = df[reasons == ''].copy()
    valid['order_date'] = valid.order_date.map(lambda x: order_date(x).date().isoformat())
    valid['updated_at'] = valid.updated_at.map(lambda x: updated_at(x).isoformat(sep=' '))

    # 3. Keep latest valid version, then audit the remaining source rows
    valid = valid.sort_values(['updated_at', 'source_row'])
    clean = valid.drop_duplicates('line_id', keep='last').copy()
    duplicates = valid[valid.duplicated('line_id', keep='last')]
    reasons.loc[duplicates.index] = 'DUPLICATE_SUPERSEDED'
    audit = raw[reasons != ''].copy()
    audit.insert(1, 'reason', reasons.loc[audit.index])

    # 4. Calculate amounts using integer paise
    clean['quantity'] = clean.quantity.map(lambda x: int(x.lstrip('0') or '0'))
    clean['discount_pct'] = clean.discount_pct.replace('', '0').map(lambda x: int(x.lstrip('0') or '0'))
    clean['unit_price'] = clean.unit_price.str.replace('.', '', regex=False).astype('int64')
    clean = clean.rename(columns={'unit_price': 'unit_price_paise'})
    clean['gross_paise'] = clean.quantity * clean.unit_price_paise
    clean['net_paise'] = (clean.gross_paise * (100 - clean.discount_pct) + 50) // 100
    clean['recognized_sales_paise'] = clean.net_paise.where(clean.order_status == 'DELIVERED', 0)
    clean['order_month'] = clean.order_date.str[:7]

    # 5. Monthly sales summary
    summary = clean.assign(delivered_lines=(clean.order_status == 'DELIVERED').astype(int))
    summary['delivered_units'] = summary.quantity * summary.delivered_lines
    monthly = summary.groupby(['order_month', 'region', 'sales_channel'], as_index=False).agg(
        line_count=('line_id', 'size'), delivered_lines=('delivered_lines', 'sum'),
        delivered_units=('delivered_units', 'sum'), net_sales_paise=('recognized_sales_paise', 'sum'))
    clean = clean.sort_values('line_id')
    audit = audit.sort_values('source_row')
    assert sorted(pd.concat([clean.source_row, audit.source_row])) == list(range(1, len(raw)+1))
    tables = {'clean_order_lines': clean, 'row_audit': audit, 'monthly_sales': monthly}
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(PROCESSED_DIR / f'{name}.csv', index=False)
        print(name, len(table))
    print(audit.reason.value_counts())
    print(monthly.iloc[:, 3:].sum())
    print('January EAST APP:', monthly.query("order_month == '2026-01' and region == 'EAST' and sales_channel == 'APP'").to_string(index=False))
    print('Region sales (paise):', monthly.groupby('region').net_sales_paise.sum().sort_values(ascending=False))
    return tables

if __name__ == "__main__":
    transform_data()
