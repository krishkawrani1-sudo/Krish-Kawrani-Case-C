

import sqlite3
from pathlib import Path

import pandas as pd

from database import build_database


def run_pipeline():

    # -------------------------------------------------
    # 1. Locate project folders
    # -------------------------------------------------

    root = Path(__file__).resolve().parent.parent

    input_dir = root / "input_data"
    output_dir = root / "output"
    sql_dir = root / "sql"

    output_dir.mkdir(exist_ok=True)

    db_path = output_dir / "finance_case_c.db"

    print("\n======================================")
    print(" FINANCE CASE C - DATA ENGINEERING PIPELINE")
    print("======================================")

    # -------------------------------------------------
    # 2. Record source row counts
    # -------------------------------------------------

    print("\n[1/5] Reading source data...")

    source_rows = {}

    for file in input_dir.glob("*.csv"):
        source_rows[file.stem] = len(
            pd.read_csv(file)
        )

    gl_source_rows = source_rows.get(
        "gl_journal_lines", 0
    )

    print(f"Raw GL rows: {gl_source_rows:,}")

    # -------------------------------------------------
    # 3. Clean data and build SQLite database
    # -------------------------------------------------

    print("\n[2/5] Cleaning data and building database...")

    build_database()

    with sqlite3.connect(db_path) as conn:

        cleaned_rows = pd.read_sql_query(
            "SELECT COUNT(*) AS total FROM gl_cleaned",
            conn
        ).iloc[0]["total"]

        duplicate_file = output_dir / "duplicate_gl_rows.csv"

        duplicate_rows = (
        len(pd.read_csv(duplicate_file))
        if duplicate_file.exists()
        else 0
        )

        currency_imputed = pd.read_sql_query("""
            SELECT COUNT(*) AS total
            FROM gl_cleaned
            WHERE currency_imputed = 1
        """, conn).iloc[0]["total"]

        print("\n===== ETL ROW COUNT SUMMARY =====")
        print(f"Raw GL rows:       {gl_source_rows:,}")
        print(f"Cleaned GL rows:   {cleaned_rows:,}")
        print(f"Duplicate rows:    {duplicate_rows:,}")
        print(f"Currency imputed:  {currency_imputed:,}")

        # Save a pipeline execution summary
        pd.DataFrame([
            {
                "source": "gl_journal_lines.csv",
                "input_rows": gl_source_rows,
                "output_rows": cleaned_rows,
                "duplicate_rows_flagged": duplicate_rows
            }
        ]).to_csv(
            output_dir / "pipeline_row_counts.csv",
            index=False
        )

        # -------------------------------------------------
        # 4. Execute trial balance SQL
        # -------------------------------------------------

        print("\n[3/5] Running trial balance reconciliation...")

        trial_balance_sql = (
            sql_dir / "trial_balance.sql"
        ).read_text(encoding="utf-8")

        conn.executescript(trial_balance_sql)

        journal = pd.read_sql_query(
            """
            SELECT *
            FROM journal_trial_balance
            ORDER BY company_code, fiscal_period, journal_id
            """,
            conn
        )

        monthly = pd.read_sql_query(
            """
            SELECT *
            FROM monthly_trial_balance
            ORDER BY company_code, fiscal_period
            """,
            conn
        )

        journal.to_csv(
            output_dir / "journal_trial_balance.csv",
            index=False
        )

        monthly.to_csv(
            output_dir / "monthly_trial_balance.csv",
            index=False
        )

        print("\nJournal reconciliation:")
        print(journal["reconciliation_status"].value_counts())

        print("\nMonthly reconciliation:")
        print(monthly["reconciliation_status"].value_counts())

        # -------------------------------------------------
        # 5. Execute gross margin SQL
        # -------------------------------------------------

        print("\n[4/5] Running gross margin and FX analysis...")

        gross_margin_sql = (
            sql_dir / "gross_margin.sql"
        ).read_text(encoding="utf-8")

        conn.executescript(gross_margin_sql)

        gm = pd.read_sql_query(
            """
            SELECT *
            FROM gross_margin_monthly
            ORDER BY segment, fiscal_period
            """,
            conn
        )

        gm["gross_margin_pct"] = (
            gm["gross_profit_usd"]
            / gm["revenue_usd"].where(
                gm["revenue_usd"].ne(0)
            )
        ) * 100

        fx_quality = pd.read_sql_query(
            """
            SELECT *
            FROM fx_rate_quality
            WHERE rate_status != 'Unique rate'
            """,
            conn
        )

        gm.to_csv(
            output_dir / "gross_margin_monthly.csv",
            index=False
        )

        fx_quality.to_csv(
            output_dir / "fx_rate_exceptions.csv",
            index=False
        )

        print("\nGross margin results:")
        print(gm.to_string(index=False))

        print("\nFX exceptions:")
        print(fx_quality.to_string(index=False))

        # -------------------------------------------------
        # 6. Calculate close quality
        # -------------------------------------------------

        print("\n[5/5] Calculating month-end close quality...")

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

        close_quality.to_csv(
            output_dir / "close_quality_monthly.csv",
            index=False
        )

        print("\nMonth-end close quality:")
        print(close_quality.to_string(index=False))

    # -------------------------------------------------
    # 7. Pipeline completion
    # -------------------------------------------------

    print("\n======================================")
    print(" PIPELINE EXECUTION COMPLETED")
    print("======================================")

    print("\nGenerated reports:")
    print("- pipeline_row_counts.csv")
    print("- duplicate_gl_rows.csv")
    print("- journal_trial_balance.csv")
    print("- monthly_trial_balance.csv")
    print("- gross_margin_monthly.csv")
    print("- fx_rate_exceptions.csv")
    print("- close_quality_monthly.csv")

    print("\nDatabase:")
    print(db_path)


if __name__ == "__main__":
    run_pipeline()
