"""Business metrics for the credit-limit decision: expected loss and portfolio profit.

Simple unit economics for one credit-card client over a 12-month horizon
(the assumptions are discussed in BUSINESS.md and TECHNICAL.md):

* a "good" client (no default) brings  margin * exposure  (net interest + fees - funding);
* a "bad" client (default) costs       lgd * exposure      (the part of the balance that is lost).

The bank keeps the credit line open only for clients whose predicted
probability of default (PD) is below a cut-off. Clients above the cut-off
are "declined": the line is frozen, so the bank gets neither the margin nor the loss.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

DEFAULT_MARGIN = 0.15  # annual net margin on the balance, share of exposure (assumption)
DEFAULT_LGD = 0.60     # loss given default for unsecured card debt (assumption)


def client_profit(y_true, exposure, margin: float = DEFAULT_MARGIN, lgd: float = DEFAULT_LGD) -> np.ndarray:
    """Realised profit for each client if the bank keeps the line open."""
    y_true = np.asarray(y_true)
    exposure = np.asarray(exposure, dtype=float)
    return np.where(y_true == 1, -lgd * exposure, margin * exposure)


def expected_loss(pd_score, exposure, lgd: float = DEFAULT_LGD) -> np.ndarray:
    """Expected loss EL = PD * LGD * EAD for each client."""
    return np.asarray(pd_score) * lgd * np.asarray(exposure, dtype=float)


def break_even_pd(margin: float = DEFAULT_MARGIN, lgd: float = DEFAULT_LGD) -> float:
    """PD at which expected profit is zero: (1-PD)*margin = PD*lgd."""
    return margin / (margin + lgd)


def profit_by_cutoff(y_true, pd_score, exposure, cutoffs=None,
                     margin: float = DEFAULT_MARGIN, lgd: float = DEFAULT_LGD) -> pd.DataFrame:
    """Portfolio results for each cut-off: approval rate, default rate, profit."""
    if cutoffs is None:
        cutoffs = np.round(np.arange(0.02, 1.0001, 0.01), 2)
    y_true = np.asarray(y_true)
    pd_score = np.asarray(pd_score)
    exposure = np.asarray(exposure, dtype=float)
    profit = client_profit(y_true, exposure, margin, lgd)

    rows = []
    for cut in cutoffs:
        keep = pd_score < cut
        rows.append({
            "cutoff": cut,
            "approval_rate": keep.mean(),
            "default_rate_approved": y_true[keep].mean() if keep.any() else np.nan,
            "exposure_approved": exposure[keep].sum(),
            "profit": profit[keep].sum(),
            "bad_clients_declined": int(((~keep) & (y_true == 1)).sum()),
            "good_clients_declined": int(((~keep) & (y_true == 0)).sum()),
        })
    return pd.DataFrame(rows)


def best_cutoff(table: pd.DataFrame) -> pd.Series:
    """Row of profit_by_cutoff() with the highest profit."""
    return table.loc[table["profit"].idxmax()]
