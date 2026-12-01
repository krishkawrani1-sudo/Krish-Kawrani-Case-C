# Finance Data Engineering – Case C: GL Margin Analysis

## Project Overview

This project builds a repeatable data pipeline to clean and analyse six months of General Ledger (GL) data (January–June 2026).

The objective is to assess the reliability of financial reporting by checking journal balances, analysing gross margin across business segments, reviewing month-end close quality, and identifying data-quality and foreign-exchange (FX) issues.

The solution uses **Python, SQL and SQLite** to transform the source data, run financial checks and generate analysis outputs.

## Technology Stack

- **Python:** Data cleaning, transformation, validation and pipeline orchestration
- **Pandas:** Data manipulation and reporting
- **SQLite:** Storage of cleaned data and analytical tables
- **SQL:** Trial balance, gross margin and close-quality calculations
- **Excel:** Final reporting, KPI analysis and visualisation

## Repository Structure

```text
Krish-Kawrani-Case-C/
│
├── code/
│   ├── clean.py
│   ├── database.py
│   ├── pipeline.py
│   ├── validate.py
│   ├── run_sql.py
│   ├── run_gross_margin.py
│   ├── check_fx.py
│   ├── diagnose_imbalances.py
│   ├── inspect_masters.py
│   ├── profile_issues.py
│   └── test_*.py
│
├── sql/
│   ├── gross_margin.sql
│   └── trial_balance.sql
│
├── requirements.txt
├── .gitignore
└── README.md
```

The source CSV files and generated output files are not included in this public repository. They should be placed in the appropriate local folders when running the project.

## Data Inputs

The pipeline expects the following CSV files inside an `input_data/` directory:

| File | Description |
|---|---|
| `gl_journal_lines.csv` | General Ledger journal-line transactions |
| `chart_of_accounts.csv` | GL account classifications |
| `company_codes.csv` | Company and segment master data |
| `cost_centers.csv` | Cost-centre master data |
| `fx_rates.csv` | Monthly currency conversion rates |

The source dataset covers 10 group companies and six fiscal periods from January to June 2026.

## Pipeline Workflow

The pipeline follows these stages:

1. **Data ingestion:** Reads the source CSV files and records input row counts.
2. **Data cleaning:** Standardises GL account codes, handles missing currency values using company master data, converts date fields and identifies exact duplicate records.
3. **Data validation:** Checks data consistency and identifies exceptions requiring review.
4. **Database loading:** Loads cleaned transactions and master data into a SQLite database.
5. **Financial analysis:** Executes SQL queries for journal-level and monthly trial balances, gross margin and close-quality metrics.
6. **Output generation:** Exports the analytical results and exception reports as CSV files.

### Data Cleaning Summary

| Metric | Result |
|---|---:|
| Raw GL rows | 11,239 |
| Cleaned GL rows | 11,229 |
| Exact duplicate rows identified | 10 |
| Missing currency values imputed | 10 |

Duplicate records are retained in a separate exception report rather than being silently discarded. Currency imputation uses the corresponding company's local currency.

## Financial Checks and Analysis

### 1. Trial Balance

The pipeline checks whether total debits equal total credits:

- At individual journal level.
- At company and fiscal-period level.

The journal-level analysis identified 4 materially imbalanced journals. The monthly analysis also identified 4 materially imbalanced company-periods.

Small differences are separately classified as rounding variances. The reporting tolerance used for monthly checks is documented in the SQL logic and should not be interpreted as a replacement for the company's accounting policy.

### 2. Gross Margin Analysis

Gross margin is calculated using:

**Gross Margin % = (Revenue − Cost of Sales) / Revenue × 100**

The account classification is obtained from the chart of accounts. Intercompany accounts are excluded from segment gross margin calculations.

The sign convention is:

- Revenue = Credit − Debit
- Cost of Sales = Debit − Credit

Local-currency amounts are converted into USD using the monthly FX rate.

Where FX data is missing or conflicting, affected segment-month results are flagged rather than presented as reliable consolidated USD figures.

### 3. Month-End Close Quality

Close quality is assessed using:

- Manual journal percentage.
- Number of late journals.
- Late journal percentage.

A journal is classified as manual when its source is `MANUAL`.

A journal is classified as late when its entry timestamp falls on or after the fifth calendar day of the month following its fiscal period.

## Key Findings

- The cleaning process identified 10 exact duplicate GL rows and 10 missing currency values that could be imputed using company master data.
- Four journals were identified with material debit-credit differences.
- Four company-period trial balance checks showed material imbalances.
- FX data-quality issues affected the reliability of selected segment-month gross margin results, including conflicting EUR rates and an anomalous April INR rate.
- The available eMobility gross margin results show a decline through March followed by a recovery through June. The March local-currency calculation is included in the accompanying analysis.
- The April INR revenue for company IN01 does not show an extraordinary increase compared with the other months.

These findings are subject to the data-quality limitations and exception treatments documented in the analysis workbook.

## How to Run the Project

### Prerequisites

- Python 3.10 or later
- Git
- Visual Studio Code or another Python-compatible editor

### 1. Clone the repository

```bash
git clone https://github.com/krishkawrani1-sudo/Krish-Kawrani-Case-C.git
cd Krish-Kawrani-Case-C
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Add the source data

Create an `input_data/` folder in the project root and place the five required CSV files inside it.

### 5. Execute the complete pipeline

From the project root, run:

```bash
python code/pipeline.py
```

The pipeline performs the cleaning, database loading, SQL analysis and report generation in one execution.

## Generated Outputs

The pipeline creates an `output/` directory containing:

| Output | Purpose |
|---|---|
| `finance_case_c.db` | SQLite database containing cleaned data and analytical tables |
| `pipeline_row_counts.csv` | Input and output row-count summary |
| `duplicate_gl_rows.csv` | Duplicate GL records identified during cleaning |
| `journal_trial_balance.csv` | Journal-level debit-credit checks |
| `monthly_trial_balance.csv` | Company and month-level trial balance checks |
| `gross_margin_monthly.csv` | Monthly segment gross margin analysis |
| `fx_rate_exceptions.csv` | FX rate-quality exceptions |
| `close_quality_monthly.csv` | Manual and late journal analysis |

## Final Submission

The accompanying `Case_C_Results.xlsx` workbook contains the executive recommendation, financial analysis, KPI outputs, data-quality findings and AI declaration.

The workbook should be read alongside the pipeline code and generated exception reports to understand the calculations, assumptions and limitations.

## Data and Reproducibility Note

The source data for this assessment is fictitious and was provided for the case study. It is intentionally excluded from this public code repository. Users must obtain the source files separately and place them in `input_data/` before running the pipeline.

All cleaning and transformation steps are performed through code rather than manual modification of the source CSV files.