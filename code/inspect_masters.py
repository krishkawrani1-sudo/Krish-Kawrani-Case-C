
import pandas as pd

files = [
    "company_codes.csv",
    "chart_of_accounts.csv",
    "fx_rates.csv"
]

for file in files:
    df = pd.read_csv("input_data/" + file)

    print("\n==========", file, "==========")
    print("Columns:", df.columns.tolist())
    print("\nSample records:")
    print(df.head(5).to_string(index=False))
