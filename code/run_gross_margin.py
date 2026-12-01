
import sqlite3
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent.parent

db_path = root / "output" / "finance_case_c.db"
sql_path = root / "sql" / "gross_margin.sql"

with sqlite3.connect(db_path) as conn:

    # Execute gross margin SQL
    conn.executescript(
        sql_path.read_text(encoding="utf-8")
    )

    # Read gross margin results
    gm = pd.read_sql_query(
        "SELECT * FROM gross_margin_monthly "
        "ORDER BY segment, fiscal_period",
        conn
    )

    # Calculate GM percentage
    gm["gross_margin_pct"] = (
        gm["gross_profit_usd"]
        / gm["revenue_usd"].replace(0, pd.NA)
    ) * 100

    # Read FX exceptions
    fx_quality = pd.read_sql_query(
        "SELECT * FROM fx_rate_quality "
        "WHERE rate_status != 'Unique rate'",
        conn
    )

    print("\n===== MONTHLY GROSS MARGIN =====")
    print(gm.to_string(index=False))

    print("\n===== FX RATE EXCEPTIONS =====")
    print(fx_quality.to_string(index=False))

    # Save results
    gm.to_csv(
        root / "output" / "gross_margin_monthly.csv",
        index=False
    )

    fx_quality.to_csv(
        root / "output" / "fx_rate_exceptions.csv",
        index=False
    )

    print("\nGross margin reports exported successfully.")
