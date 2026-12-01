

import pandas as pd

from clean import clean_gl_data
from validate import (
    validate_journals,
    validate_monthly_balance
)

# Load source data
gl = pd.read_csv("input_data/gl_journal_lines.csv")
companies = pd.read_csv("input_data/company_codes.csv")

# Clean GL data
cleaned_gl, duplicates = clean_gl_data(gl, companies)

# Perform journal-level validation
journal_tb = validate_journals(cleaned_gl)

# Perform monthly company-level validation
monthly_tb = validate_monthly_balance(cleaned_gl)

# Print journal results
print("\n========== JOURNAL TRIAL BALANCE ==========")

print("Total journals:", len(journal_tb))

print(
    "Balanced journals:",
    journal_tb["is_balanced"].sum()
)

print(
    "Unbalanced journals:",
    (~journal_tb["is_balanced"]).sum()
)

# Print monthly results
print("\n========== MONTHLY TRIAL BALANCE ==========")

print("Total company-months:", len(monthly_tb))

print(
    "Balanced company-months:",
    monthly_tb["is_balanced"].sum()
)

print(
    "Unbalanced company-months:",
    (~monthly_tb["is_balanced"]).sum()
)

# Show unbalanced journals
print("\n========== UNBALANCED JOURNALS ==========")
print(
    journal_tb[
        ~journal_tb["is_balanced"]
    ].head(10).to_string(index=False)
)

# Show unbalanced company-months
print("\n========== UNBALANCED COMPANY-MONTHS ==========")
print(
    monthly_tb[
        ~monthly_tb["is_balanced"]
    ].to_string(index=False)
)

# Save outputs
journal_tb.to_csv(
    "output/journal_trial_balance.csv",
    index=False
)

monthly_tb.to_csv(
    "output/monthly_trial_balance.csv",
    index=False
)

print("\nTrial balance reports saved in output/")
