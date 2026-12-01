
DROP TABLE IF EXISTS gross_margin_monthly;
DROP TABLE IF EXISTS fx_rate_quality;

-- 1. Identify FX quality issues.
CREATE TABLE fx_rate_quality AS
SELECT
    rate_month,
    from_currency,
    to_currency,
    COUNT(*) AS rate_rows,
    COUNT(DISTINCT avg_rate) AS distinct_rates,
    MIN(avg_rate) AS minimum_rate,
    MAX(avg_rate) AS maximum_rate,
    CASE
        WHEN COUNT(DISTINCT avg_rate) > 1
            THEN 'Conflicting rates'
        WHEN COUNT(*) > 1
            THEN 'Duplicate identical rates'
        ELSE 'Unique rate'
    END AS rate_status
FROM fx_rates_raw
WHERE to_currency = 'USD'
GROUP BY rate_month, from_currency, to_currency;


-- 2. Create the gross margin table using a CTE.
CREATE TABLE gross_margin_monthly AS

WITH account_map AS (
    SELECT
        gl_account,
        MAX(UPPER(TRIM(fs_line))) AS fs_line,
        MAX(is_intercompany) AS is_intercompany
    FROM chart_of_accounts_raw
    GROUP BY gl_account
),

valid_fx AS (
    SELECT
        rate_month,
        from_currency,
        to_currency,
        MIN(avg_rate) AS avg_rate
    FROM fx_rates_raw
    WHERE to_currency = 'USD'
      AND NOT (
          rate_month = '2026-04'
          AND from_currency = 'INR'
      )
    GROUP BY rate_month, from_currency, to_currency
    HAVING COUNT(*) = 1
       AND COUNT(DISTINCT avg_rate) = 1
),

classified_gl AS (
    SELECT
        g.journal_id,
        g.company_code,
        g.fiscal_period,
        c.segment,
        g.currency,
        a.fs_line,
        g.debit_amount,
        g.credit_amount,

        CASE
            WHEN g.currency = 'USD' THEN 1.0
            ELSE f.avg_rate
        END AS usd_rate

    FROM gl_cleaned g
    JOIN company_codes c
      ON g.company_code = c.company_code
    JOIN account_map a
      ON g.gl_account = a.gl_account
    LEFT JOIN valid_fx f
      ON g.fiscal_period = f.rate_month
     AND g.currency = f.from_currency

    WHERE a.is_intercompany = 'N'
      AND a.fs_line IN ('REVENUE', 'COST OF SALES')
),

monthly AS (
    SELECT
        segment,
        fiscal_period,

        SUM(
            CASE
                WHEN fs_line = 'REVENUE'
                 AND usd_rate IS NOT NULL
                THEN (credit_amount - debit_amount) * usd_rate
                ELSE 0
            END
        ) AS partial_revenue_usd,

        SUM(
            CASE
                WHEN fs_line = 'COST OF SALES'
                 AND usd_rate IS NOT NULL
                THEN (debit_amount - credit_amount) * usd_rate
                ELSE 0
            END
        ) AS partial_cost_of_sales_usd,

        COUNT(*) AS classified_gl_lines,

        SUM(
            CASE WHEN usd_rate IS NULL THEN 1 ELSE 0 END
        ) AS lines_without_valid_fx

    FROM classified_gl
    GROUP BY segment, fiscal_period
)

SELECT
    segment,
    fiscal_period,

    CASE
        WHEN lines_without_valid_fx > 0 THEN NULL
        ELSE partial_revenue_usd
    END AS revenue_usd,

    CASE
        WHEN lines_without_valid_fx > 0 THEN NULL
        ELSE partial_cost_of_sales_usd
    END AS cost_of_sales_usd,

    CASE
        WHEN lines_without_valid_fx > 0 THEN NULL
        ELSE partial_revenue_usd - partial_cost_of_sales_usd
    END AS gross_profit_usd,

    classified_gl_lines,
    lines_without_valid_fx,

    CASE
        WHEN lines_without_valid_fx > 0
            THEN 'Incomplete - FX exception'
        ELSE 'Complete'
    END AS fx_validation_status

FROM monthly;
