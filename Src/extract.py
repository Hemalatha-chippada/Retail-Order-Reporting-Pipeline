import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / 'data' / 'raw'
PROCESSED_DIR = BASE_DIR / 'data' / 'processed'
SQL_DIR = BASE_DIR / 'sql'
REPORTS_DIR = BASE_DIR / 'reports'

def extract_data():
    raw_file = RAW_DIR / 'Retail_Order_Lines.csv'
    raw = pd.read_csv(raw_file, dtype=str, keep_default_na=False)
    print('Input shape:', raw.shape)
    raw.insert(0, 'source_row', range(1, len(raw) + 1))
    df = raw.copy()
    for col in df.columns[1:]:
        df[col] = df[col].str.strip().str.upper()
    # The timestamp format requires an uppercase literal T in the source.
    df['updated_at'] = raw['updated_at'].str.strip()
    print('File bytes:', raw_file.stat().st_size)
    print('Raw empty fields:', raw.iloc[:, 1:].eq('').sum().to_dict())
    print('Blank fields after trimming:', df.iloc[:, 1:].eq('').sum().to_dict())
    print('ISO dates:', df.order_date.str.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}').sum())
    print('DD/MM/YYYY dates:', df.order_date.str.fullmatch(r'[0-9]{2}/[0-9]{2}/[0-9]{4}').sum())
    ids = df.loc[df.line_id != '', 'line_id'].value_counts()
    print('Repeated IDs:', (ids > 1).sum(), 'Extra occurrences:', (ids - 1).sum())
    return raw, df

if __name__ == "__main__":
    extract_data()
