"""One place for chart style and saving, so all figures look the same."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "reports" / "figures"

MAIN = "#1f5fa8"     # main series
ACCENT = "#d1495b"   # defaults / losses
GREY = "#8a8f98"


def set_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update({"figure.figsize": (9, 5), "figure.dpi": 100,
                         "axes.titleweight": "bold", "axes.titlesize": 13})


def save(fig, name: str) -> Path:
    """Save a figure to reports/figures/<name>.png."""
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / f"{name}.png"
    fig.savefig(path, dpi=120, bbox_inches="tight")
    return path
