
import sqlite3
from pathlib import Path
import pandas as pd

# Locate project folders
root = Path(__file__).resolve().parent.parent

db_path = root / "output" / "finance_case_c.db"
sql_path = root / "sql" / "trial_balance.sql"

# Connect to SQLite
with sqlite3.connect(db_path) as conn:

    # Read and execute the SQL file
    sql_script = sql_path.read_text(encoding="utf-8")
    conn.executescript(sql_script)

    print("\n===== SQL EXECUTION SUCCESSFUL =====")

    
# Check journal-level results
journal = pd.read_sql_query(
    "SELECT * FROM journal_trial_balance",
    conn
)

print("\n===== JOURNAL TRIAL BALANCE =====")
print("Total journals:", len(journal))
print(journal["reconciliation_status"].value_counts())

# Check monthly results
monthly = pd.read_sql_query(
    "SELECT * FROM monthly_trial_balance",
    conn
)

print("\n===== MONTHLY TRIAL BALANCE =====")
print("Total company-months:", len(monthly))
print(monthly["reconciliation_status"].value_counts())

# Export SQL results
journal.to_csv(
    root / "output" / "journal_trial_balance_sql.csv",
    index=False
)

monthly.to_csv(
    root / "output" / "monthly_trial_balance_sql.csv",
    index=False
)

print("\nSQL results exported successfully.")


# =====================================================
# CLOSE QUALITY: MANUAL AND LATE JOURNALS
# =====================================================

import sqlite3
import pandas as pd
from pathlib import Path

root = Path(__file__).resolve().parent.parent
db_path = root / "output" / "finance_case_c.db"
output_dir = root / "output"
output_dir.mkdir(exist_ok=True)

with sqlite3.connect(db_path) as conn:

    close_quality = pd.read_sql_query("""
        WITH journal_flags AS (

            SELECT
                company_code,
                fiscal_period,
                journal_id,

                MAX(
                    CASE
                        WHEN UPPER(TRIM(source)) = 'MANUAL'
                        THEN 1 ELSE 0
                    END
                ) AS is_manual,

                MAX(
                    CASE
                        WHEN date(entry_timestamp) >=
                             date(
                                 fiscal_period || '-01',
                                 '+1 month',
                                 '+4 days'
                             )
                        THEN 1 ELSE 0
                    END
                ) AS is_late

            FROM gl_cleaned

            GROUP BY
                company_code,
                fiscal_period,
                journal_id
        )

        SELECT
            fiscal_period,

            COUNT(*) AS total_journals,

            SUM(is_manual) AS manual_journals,

            ROUND(
                100.0 * SUM(is_manual) / COUNT(*),
                2
            ) AS manual_journal_pct,

            SUM(is_late) AS late_journals,

            ROUND(
                100.0 * SUM(is_late) / COUNT(*),
                2
            ) AS late_journal_pct,

            SUM(
                CASE
                    WHEN is_manual = 1 AND is_late = 1
                    THEN 1 ELSE 0
                END
            ) AS manual_and_late_journals

        FROM journal_flags

        GROUP BY fiscal_period
        ORDER BY fiscal_period
    """, conn)

    print("\n===== MONTH-END CLOSE QUALITY =====")
    print(close_quality.to_string(index=False))

    close_quality.to_csv(
        output_dir / "close_quality_monthly.csv",
        index=False
    )

print("\nClose quality analysis exported successfully.")
