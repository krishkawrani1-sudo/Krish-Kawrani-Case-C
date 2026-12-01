
DROP TABLE IF EXISTS journal_trial_balance;
DROP TABLE IF EXISTS monthly_trial_balance;


-- 1. Journal-level reconciliation
CREATE TABLE journal_trial_balance AS
SELECT
    journal_id,
    company_code,
    fiscal_period,
    SUM(debit_amount) AS total_debits,
    SUM(credit_amount) AS total_credits,

    ROUND(
        SUM(debit_amount) - SUM(credit_amount), 2
    ) AS difference,

    COUNT(*) AS line_count,

    CASE
        WHEN ROUND(
            SUM(debit_amount) - SUM(credit_amount), 2
        ) = 0 THEN 'Balanced'

        WHEN ABS(ROUND(
            SUM(debit_amount) - SUM(credit_amount), 2
        )) <= 0.01 THEN 'Rounding variance'

        ELSE 'Material imbalance'
    END AS reconciliation_status

FROM gl_cleaned
GROUP BY journal_id, company_code, fiscal_period;


-- 2. Company-month reconciliation
CREATE TABLE monthly_trial_balance AS
SELECT
    company_code,
    fiscal_period,
    SUM(debit_amount) AS total_debits,
    SUM(credit_amount) AS total_credits,

    ROUND(
        SUM(debit_amount) - SUM(credit_amount), 2
    ) AS difference,

    CASE
        WHEN ROUND(
            SUM(debit_amount) - SUM(credit_amount), 2
        ) = 0 THEN 'Balanced'

       WHEN ABS(ROUND(
    SUM(debit_amount) - SUM(credit_amount), 2
)) <= 0.10 THEN 'Rounding variance'

        ELSE 'Material imbalance'
    END AS reconciliation_status

FROM gl_cleaned
GROUP BY company_code, fiscal_period;
