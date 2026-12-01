
import pandas as pd

# Load source files
gl = pd.read_csv(
    "input_data/gl_journal_lines.csv",
    dtype={"gl_account": "string"}
)

coa = pd.read_csv(
    "input_data/chart_of_accounts.csv",
    dtype={"gl_account": "string"}
)

fx = pd.read_csv("input_data/fx_rates.csv")

# Standardise account codes
for df in [gl, coa]:
    df["gl_account"] = (
        df["gl_account"]
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
        .str.zfill(6)
    )

# 1. Investigate duplicate journal lines
print("\n===== DUPLICATE JOURNAL LINE KEYS =====")
duplicate_keys = gl[
    gl.duplicated(["journal_id", "line_no"], keep=False)
]
print(duplicate_keys.sort_values(
    ["journal_id", "line_no"]
).to_string(index=False))

# 2. Investigate missing currencies
print("\n===== MISSING CURRENCIES =====")
print(gl[gl["currency"].isna()].to_string(index=False))

# 3. Investigate missing cost centres
print("\n===== MISSING COST CENTRES BY ACCOUNT TYPE =====")
gl["account_prefix"] = gl["gl_account"].str[0]
print(
    gl[gl["cost_center"].isna()]
    .groupby("account_prefix")
    .size()
)

# 4. Investigate duplicate chart-of-account keys
print("\n===== DUPLICATE ACCOUNT MASTER KEYS =====")
print(
    coa[coa.duplicated("gl_account", keep=False)]
    .sort_values("gl_account")
    .to_string(index=False)
)

# 5. Investigate duplicate FX keys
print("\n===== DUPLICATE FX KEYS =====")
print(
    fx[fx.duplicated(
        ["rate_month", "from_currency", "to_currency"],
        keep=False
    )].sort_values(
        ["rate_month", "from_currency"]
    ).to_string(index=False)
)

# 6. Check account codes missing from the master
print("\n===== GL ACCOUNTS NOT IN CHART OF ACCOUNTS =====")
missing_accounts = gl[
    ~gl["gl_account"].isin(coa["gl_account"])
]
print(missing_accounts["gl_account"].value_counts())
