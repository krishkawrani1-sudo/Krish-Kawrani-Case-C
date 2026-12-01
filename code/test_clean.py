
import pandas as pd
from clean import clean_gl_data

# Load original data
gl = pd.read_csv(
    "input_data/gl_journal_lines.csv"
)

companies = pd.read_csv(
    "input_data/company_codes.csv"
)

# Run cleaning
cleaned_gl, duplicates = clean_gl_data(
    gl, companies
)

# Print results
print("Original GL rows:", len(gl))
print("Cleaned GL rows:", len(cleaned_gl))
print("Duplicate rows identified:", len(duplicates))

print(
    "Missing currencies after cleaning:",
    cleaned_gl["currency"].isna().sum()
)

print(
    "Currencies imputed:",
    cleaned_gl["currency_imputed"].sum()
)

print(
    "Currency mismatches:",
    cleaned_gl["currency_mismatch"].sum()
)

print("\nFirst five cleaned records:")
print(cleaned_gl.head())
