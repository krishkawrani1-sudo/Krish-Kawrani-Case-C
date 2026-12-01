
import pandas as pd


def clean_gl_data(gl, company_codes):
    """
    Apply documented cleaning rules to the GL dataset.
    The original input DataFrame is not modified.
    """

    gl = gl.copy()

    # Preserve source row number for auditability
    gl["source_row_id"] = range(1, len(gl) + 1)

    # Standardise GL account codes
    gl["gl_account"] = (
        gl["gl_account"]
        .astype("string")
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
    )

    # 1. Identify exact duplicate rows
    duplicate_mask = gl.duplicated(
        subset=[
            col for col in gl.columns
            if col != "source_row_id"
        ],
        keep="first"
    )

    duplicate_rows = gl[duplicate_mask].copy()
    gl = gl[~duplicate_mask].copy()

    # 2. Impute missing currencies from company master
    gl = gl.merge(
        company_codes[["company_code", "local_currency"]],
        on="company_code",
        how="left",
        validate="many_to_one"
    )

    gl["currency_imputed"] = gl["currency"].isna()

    gl["currency"] = gl["currency"].fillna(
        gl["local_currency"]
    )

    # 3. Flag currency mismatches
    gl["currency_mismatch"] = (
        gl["currency"] != gl["local_currency"]
    )

    # 4. Convert date fields
    gl["posting_date"] = pd.to_datetime(
        gl["posting_date"], errors="coerce"
    )

    gl["entry_timestamp"] = pd.to_datetime(
        gl["entry_timestamp"], errors="coerce"
    )

    # 5. Convert GL account to a clean identifier
    gl["gl_account"] = gl["gl_account"].str.zfill(6)

    # 6. Flag missing cost centres
    gl["missing_cost_center"] = gl["cost_center"].isna()

    # 7. Calculate signed amount
    gl["signed_amount"] = (
        gl["debit_amount"] - gl["credit_amount"]
    )

    return gl, duplicate_rows
