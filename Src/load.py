try:
    from .db_config import get_connection
    from .extract import SQL_DIR
    from .transform import transform_data
except ImportError:
    from db_config import get_connection
    from extract import SQL_DIR
    from transform import transform_data

def load_data():
    tables = transform_data()
    conn = get_connection()
    cursor = conn.cursor()
    try:
        for sql in (SQL_DIR / 'schema.sql').read_text().split(';'):
            if sql.strip():
                cursor.execute(sql)
        conn.commit()
        conn.start_transaction()
        for name, table in tables.items():
            cursor.execute(f'DELETE FROM {name}')
            cols = ','.join(table.columns)
            marks = ','.join(['%s'] * len(table.columns))
            query = f'INSERT INTO {name} ({cols}) VALUES ({marks})'
            rows = list(table.itertuples(index=False, name=None))
            for i in range(0, len(rows), 1000):
                cursor.executemany(query, rows[i:i+1000])
            print(name, len(rows), 'rows loaded')
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    load_data()