
import sqlite3
from pathlib import Path
import pandas as pd

from clean import clean_gl_data


def build_database():

    # Project root
    root = Path(__file__).resolve().parent.parent

    input_dir = root / "input_data"
    output_dir = root / "output"

    output_dir.mkdir(exist_ok=True)

    db_path = output_dir / "finance_case_c.db"

    # Load source data
    gl = pd.read_csv(input_dir / "gl_journal_lines.csv")
    companies = pd.read_csv(input_dir / "company_codes.csv")

    coa = pd.read_csv(
        input_dir / "chart_of_accounts.csv",
        dtype={"gl_account": "string"}
    )

    cost_centers = pd.read_csv(input_dir / "cost_centers.csv")
    fx_rates = pd.read_csv(input_dir / "fx_rates.csv")

    #added edit:

    coa["gl_account"] = (
    coa["gl_account"]
    .astype("string")
    .str.strip()
    .str.replace(r"\.0$", "", regex=True)
    .str.zfill(6)
)

    # Clean the GL data
    cleaned_gl, duplicates = clean_gl_data(gl, companies)

    # Save duplicate exceptions for audit
    duplicates.to_csv(
        output_dir / "duplicate_gl_rows.csv",
        index=False
    )

    # Connect to SQLite
    with sqlite3.connect(db_path) as conn:

        # Load analytical GL table
        cleaned_gl.to_sql(
            "gl_cleaned",
            conn,
            if_exists="replace",
            index=False
        )

        # Preserve source master data
        companies.to_sql(
            "company_codes",
            conn,
            if_exists="replace",
            index=False
        )

        coa.to_sql(
            "chart_of_accounts_raw",
            conn,
            if_exists="replace",
            index=False
        )

        cost_centers.to_sql(
            "cost_centers",
            conn,
            if_exists="replace",
            index=False
        )

        fx_rates.to_sql(
            "fx_rates_raw",
            conn,
            if_exists="replace",
            index=False
        )

        # Verify table row counts
        tables = [
            "gl_cleaned",
            "company_codes",
            "chart_of_accounts_raw",
            "cost_centers",
            "fx_rates_raw"
        ]

        print("\n===== DATABASE LOAD SUMMARY =====")

        for table in tables:
            count = pd.read_sql_query(
                f"SELECT COUNT(*) AS row_count FROM {table}",
                conn
            ).iloc[0]["row_count"]

            print(f"{table}: {count} rows")

    print("\nDatabase created:", db_path)


if __name__ == "__main__":
    build_database()
