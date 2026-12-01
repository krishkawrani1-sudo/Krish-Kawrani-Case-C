
import sqlite3
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent.parent
db_path = root / "output" / "finance_case_c.db"

with sqlite3.connect(db_path) as conn:

    for month in ["2026-03", "2026-04", "2026-05"]:
        print(f"\n========== FX RATES: {month} ==========")

        df = pd.read_sql_query("""
            SELECT rate_month, from_currency,
                   to_currency, avg_rate
            FROM fx_rates_raw
            WHERE rate_month = ?
              AND to_currency = 'USD'
            ORDER BY from_currency
        """, conn, params=(month,))

        print(df.to_string(index=False))

    print("\n========== MISSING FX LINES ==========")

    df = pd.read_sql_query("""
        SELECT
            g.fiscal_period,
            c.segment,
            g.currency,
            COUNT(*) AS missing_lines
        FROM gl_cleaned g
        JOIN company_codes c
          ON g.company_code = c.company_code
        LEFT JOIN fx_rates_raw f
          ON g.fiscal_period = f.rate_month
         AND g.currency = f.from_currency
         AND f.to_currency = 'USD'
        WHERE g.currency != 'USD'
          AND f.from_currency IS NULL
        GROUP BY g.fiscal_period, c.segment, g.currency
        ORDER BY g.fiscal_period, c.segment
    """, conn)

    print(df.to_string(index=False))


with sqlite3.connect(db_path) as conn:

    print("\n========== FINANCIAL IMPACT OF FX EXCEPTIONS ==========")

    impact = pd.read_sql_query("""
        WITH account_map AS (
            SELECT
                gl_account,
                MAX(UPPER(TRIM(fs_line))) AS fs_line
            FROM chart_of_accounts_raw
            GROUP BY gl_account
        )
        SELECT
            g.fiscal_period,
            c.segment,
            g.currency,
            a.fs_line,
            COUNT(*) AS affected_lines,
            ROUND(SUM(g.debit_amount), 2) AS local_debits,
            ROUND(SUM(g.credit_amount), 2) AS local_credits,
            ROUND(SUM(g.credit_amount - g.debit_amount), 2)
                AS local_net_amount
        FROM gl_cleaned g
        JOIN company_codes c
          ON g.company_code = c.company_code
        JOIN account_map a
          ON g.gl_account = a.gl_account
        WHERE
            (g.fiscal_period = '2026-04'
             AND g.currency = 'INR')
            OR
            (g.fiscal_period = '2026-03'
             AND g.currency = 'EUR')
            OR
            (g.fiscal_period = '2026-05'
             AND g.currency = 'BRL')
        GROUP BY
            g.fiscal_period, c.segment, g.currency, a.fs_line
        ORDER BY
            g.fiscal_period, c.segment, a.fs_line
    """, conn)

    print(impact.to_string(index=False))
