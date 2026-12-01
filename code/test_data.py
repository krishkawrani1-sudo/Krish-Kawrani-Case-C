import pandas as pd 

gl = pd.read_csv("input_data/gl_journal_lines.csv")

print("\nFIRST 5 ROWS OF THE DATASET")
print(gl.head())

print("\nDataset Dimension")
print(gl.shape)

print("\nDATASET INFORMATION")
print(gl.info())

print("\nMisising Values")
print(gl.isnull().sum())

print("\nDuplicate Rows")
print("extract Duplicate Rows: ", gl.duplicated().sum())
