"""Compare EXPLAIN output before and after index ix_appointments_patient_date.

Uses PostgreSQL EXPLAIN ANALYZE when DATABASE_URL is set to a postgres:// or
postgresql:// URL, and falls back to SQLite EXPLAIN QUERY PLAN otherwise.
"""
import os
import sqlite3

DATABASE_URL = os.environ.get('DATABASE_URL', '')
QUERY = "SELECT id, time FROM appointments WHERE patient_id = 1 AND date >= '2026-01-01'"


def run_postgres(url: str):
    import psycopg2

    conn = psycopg2.connect(url)
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute('DROP TABLE IF EXISTS explain_appointments')
    cur.execute(
        'CREATE TABLE explain_appointments ('
        'id SERIAL PRIMARY KEY, patient_id INTEGER NOT NULL, '
        'doctor_id INTEGER NOT NULL, date DATE NOT NULL, '
        'time VARCHAR(10) NOT NULL, status VARCHAR(20) NOT NULL)'
    )
    # Seed 10,000 rows so the PostgreSQL planner chooses Index Scan over Seq Scan
    cur.execute(
        "INSERT INTO explain_appointments (patient_id, doctor_id, date, time, status) "
        "SELECT (g % 200) + 1, (g % 50) + 1, DATE '2026-01-01' + (g % 365), '10:00', 'Booked' "
        "FROM generate_series(1, 10000) AS g"
    )
    cur.execute('ANALYZE explain_appointments')

    pg_query = "EXPLAIN ANALYZE SELECT id, time FROM explain_appointments WHERE patient_id = 1 AND date >= '2026-01-01'"
    cur.execute(pg_query)
    before = [r[0] for r in cur.fetchall()]

    cur.execute('CREATE INDEX ix_explain_patient_date ON explain_appointments (patient_id, date)')
    cur.execute('ANALYZE explain_appointments')
    cur.execute(pg_query)
    after = [r[0] for r in cur.fetchall()]

    cur.execute('DROP TABLE IF EXISTS explain_appointments')
    cur.close()
    conn.close()

    print('=== PostgreSQL EXPLAIN ANALYZE (10,000 rows) ===')
    print('BEFORE index:')
    for line in before:
        print(' ', line)
    print('AFTER index:')
    for line in after:
        print(' ', line)


def run_sqlite():
    conn = sqlite3.connect(':memory:')
    conn.execute(
        'CREATE TABLE appointments ('
        'id INTEGER PRIMARY KEY, patient_id INTEGER, doctor_id INTEGER, '
        'date DATE, time TEXT, status TEXT)'
    )
    q = f'EXPLAIN QUERY PLAN {QUERY}'
    before_rows = conn.execute(q).fetchall()
    conn.execute('CREATE INDEX ix_appointments_patient_date ON appointments (patient_id, date)')
    after_rows = conn.execute(q).fetchall()
    print('=== SQLite EXPLAIN QUERY PLAN ===')
    print('BEFORE index:', before_rows)
    print('AFTER  index:', after_rows)


if __name__ == '__main__':
    if DATABASE_URL.startswith(('postgres://', 'postgresql://')):
        run_postgres(DATABASE_URL)
    else:
        run_sqlite()
