
import pandas as pd

from clean import clean_gl_data

# Load and clean the data
gl = pd.read_csv("input_data/gl_journal_lines.csv")
companies = pd.read_csv("input_data/company_codes.csv")

cleaned_gl, duplicates = clean_gl_data(gl, companies)

# Recalculate journal-level differences
journal_tb = (
    cleaned_gl.groupby(
        ["journal_id", "company_code", "fiscal_period"],
        as_index=False
    )
    .agg(
        total_debits=("debit_amount", "sum"),
        total_credits=("credit_amount", "sum")
    )
)

# Round differences to currency precision
journal_tb["difference"] = (
    journal_tb["total_debits"]
    - journal_tb["total_credits"]
).round(2)

journal_tb["abs_difference"] = journal_tb["difference"].abs()

# Categorise journal exceptions
journal_tb["exception_type"] = "Balanced"

journal_tb.loc[
    journal_tb["abs_difference"] == 0.01,
    "exception_type"
] = "One-cent difference"

journal_tb.loc[
    journal_tb["abs_difference"] > 0.01,
    "exception_type"
] = "Material imbalance"

print("\n===== JOURNAL EXCEPTION BREAKDOWN =====")
print(journal_tb["exception_type"].value_counts())

print("\n===== MATERIAL JOURNAL IMBALANCES =====")
material = journal_tb[
    journal_tb["exception_type"] == "Material imbalance"
]

print("Number of material journals:", len(material))
print(
    material.sort_values(
        "abs_difference", ascending=False
    ).head(30).to_string(index=False)
)

# Monthly reconciliation
monthly_tb = (
    cleaned_gl.groupby(
        ["company_code", "fiscal_period"],
        as_index=False
    )
    .agg(
        total_debits=("debit_amount", "sum"),
        total_credits=("credit_amount", "sum")
    )
)

monthly_tb["difference"] = (
    monthly_tb["total_debits"]
    - monthly_tb["total_credits"]
).round(2)

print("\n===== MONTHLY MATERIAL IMBALANCES =====")
print(
    monthly_tb[
        monthly_tb["difference"].abs() > 0.01
    ].sort_values(
        "difference",
        key=lambda x: x.abs(),
        ascending=False
    ).to_string(index=False)
)

# Identify journals contributing to major exceptions
print("\n===== JOURNALS IN MATERIAL COMPANY-MONTHS =====")

major_months = monthly_tb[
    monthly_tb["difference"].abs() > 0.01
][["company_code", "fiscal_period"]]

details = material.merge(
    major_months,
    on=["company_code", "fiscal_period"],
    how="inner"
)

print(
    details.sort_values(
        ["company_code", "fiscal_period", "abs_difference"],
        ascending=[True, True, False]
    ).to_string(index=False)
)
