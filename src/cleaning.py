"""Cleaning of the UCI "Default of Credit Card Clients" dataset.

Every decision is explained in notebooks/01_data_cleaning.ipynb.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

MONTHS = ["sep", "aug", "jul", "jun", "may", "apr"]  # month 1 = September 2005 (latest)

EDUCATION_LABELS = {1: "graduate_school", 2: "university", 3: "high_school", 4: "other"}
MARRIAGE_LABELS = {1: "married", 2: "single", 3: "other"}
SEX_LABELS = {1: "male", 2: "female"}


def load_raw(path: Path) -> pd.DataFrame:
    """Read the original .xls file (the first row is a second header, so header=1)."""
    return pd.read_excel(path, header=1)


def rename_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Give the columns clear names: PAY_0 -> pay_status_1 (September), etc."""
    mapping = {
        "ID": "client_id",
        "LIMIT_BAL": "limit_bal",
        "SEX": "sex",
        "EDUCATION": "education",
        "MARRIAGE": "marriage",
        "AGE": "age",
        "default payment next month": "default_next_month",
        "PAY_0": "pay_status_1",  # the original file skips PAY_1
    }
    for i in range(2, 7):
        mapping[f"PAY_{i}"] = f"pay_status_{i}"
    for i in range(1, 7):
        mapping[f"BILL_AMT{i}"] = f"bill_amt_{i}"
        mapping[f"PAY_AMT{i}"] = f"pay_amt_{i}"
    return df.rename(columns=mapping)


def fix_categories(df: pd.DataFrame) -> pd.DataFrame:
    """Merge undocumented category codes into the documented "other" group.

    EDUCATION: codes 0, 5, 6 are not described by the dataset authors -> 4 (other).
    MARRIAGE: code 0 is not described -> 3 (other).
    """
    out = df.copy()
    out["education"] = out["education"].replace({0: 4, 5: 4, 6: 4})
    out["marriage"] = out["marriage"].replace({0: 3})
    out["education_label"] = out["education"].map(EDUCATION_LABELS)
    out["marriage_label"] = out["marriage"].map(MARRIAGE_LABELS)
    out["sex_label"] = out["sex"].map(SEX_LABELS)
    return out


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add simple, explainable features used in EDA, SQL and the model."""
    out = df.copy()
    pay_cols = [f"pay_status_{i}" for i in range(1, 7)]
    bill_cols = [f"bill_amt_{i}" for i in range(1, 7)]
    paid_cols = [f"pay_amt_{i}" for i in range(1, 7)]

    # Months delay: codes -2 (no use), -1 (paid in full), 0 (revolving) mean "no delay".
    delays = out[pay_cols].clip(lower=0)
    out["max_delay_6m"] = delays.max(axis=1)
    out["months_delayed_6m"] = (delays > 0).sum(axis=1)

    # Exposure: the latest statement balance; a negative balance (overpayment) means no exposure.
    out["exposure"] = out["bill_amt_1"].clip(lower=0)
    out["utilization"] = (out["exposure"] / out["limit_bal"]).clip(upper=2.0)
    out["avg_bill_6m"] = out[bill_cols].mean(axis=1)
    out["avg_payment_6m"] = out[paid_cols].mean(axis=1)

    # Share of the bill paid in the latest month (payment in Sep vs bill of Aug).
    prev_bill = out["bill_amt_2"].clip(lower=0)
    out["payment_ratio_1"] = (out["pay_amt_1"] / prev_bill.where(prev_bill > 0)).clip(upper=1.0)
    out["payment_ratio_1"] = out["payment_ratio_1"].fillna(1.0)  # nothing to pay -> fully paid

    out["age_group"] = pd.cut(out["age"], bins=[20, 25, 30, 35, 40, 50, 60, 80],
                              labels=["21-25", "26-30", "31-35", "36-40", "41-50", "51-60", "61+"])
    return out


def clean(path: Path) -> pd.DataFrame:
    """Full cleaning pipeline: raw .xls -> analysis-ready table."""
    df = load_raw(path)
    df = rename_columns(df)
    df = fix_categories(df)
    df = add_features(df)
    return df
