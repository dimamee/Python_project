"""Features and model for the probability of default (PD).

The model is a logistic regression: every coefficient can be read as
"how much the odds of default change when the feature grows by 1".
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

TARGET = "default_next_month"

FEATURE_DESCRIPTIONS = {
    "log_limit": "log of the credit limit",
    "age": "age, years",
    "edu_university": "education: university (base: graduate school)",
    "edu_high_school": "education: high school",
    "edu_other": "education: other / unknown",
    "delay_1": "months of delay in the latest month (September)",
    "months_delayed_6m": "number of months with a delay in the last 6",
    "paid_full_1": "paid the full balance in September (status -1)",
    "no_use_1": "did not use the card in September (status -2)",
    "utilization": "debt / credit limit (capped at 2)",
    "log_pay_amt_1": "log of the payment amount in September",
}
FEATURES = list(FEATURE_DESCRIPTIONS)

# Not used on purpose: sex and marital status. Using them in a credit decision
# is discrimination and is restricted by regulators; see TECHNICAL.md.


def make_features(df: pd.DataFrame) -> pd.DataFrame:
    """Build the model feature table from the cleaned client table."""
    X = pd.DataFrame(index=df.index)
    X["log_limit"] = np.log(df["limit_bal"])
    X["age"] = df["age"]
    for level in ["university", "high_school", "other"]:
        X[f"edu_{level}"] = (df["education_label"] == level).astype(int)
    X["delay_1"] = df["pay_status_1"].clip(lower=0)
    X["months_delayed_6m"] = df["months_delayed_6m"]
    X["paid_full_1"] = (df["pay_status_1"] == -1).astype(int)
    X["no_use_1"] = (df["pay_status_1"] == -2).astype(int)
    X["utilization"] = df["utilization"]
    X["log_pay_amt_1"] = np.log1p(df["pay_amt_1"])
    return X[FEATURES]


def make_model(random_state: int = 42) -> Pipeline:
    """Standardise features, then fit a logistic regression."""
    return Pipeline([
        ("scale", StandardScaler()),
        ("logreg", LogisticRegression(max_iter=2000, random_state=random_state)),
    ])
