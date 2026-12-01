
import pandas as pd


def validate_journals(gl):
    """
    Check whether total debits equal total credits
    for every journal.
    """

    journal_tb = (
        gl.groupby(
            ["journal_id", "company_code", "fiscal_period"],
            as_index=False
        )
        .agg(
            total_debits=("debit_amount", "sum"),
            total_credits=("credit_amount", "sum"),
            line_count=("line_no", "count")
        )
    )

    journal_tb["difference"] = (
        journal_tb["total_debits"]
        - journal_tb["total_credits"]
    )

    journal_tb["is_balanced"] = (
        journal_tb["difference"].abs() <= 0.01
    )

    return journal_tb


def validate_monthly_balance(gl):
    """
    Check whether total debits equal total credits
    for each company in each fiscal month.
    """

    monthly_tb = (
        gl.groupby(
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
    )

    monthly_tb["is_balanced"] = (
        monthly_tb["difference"].abs() <= 0.01
    )

    return monthly_tb
