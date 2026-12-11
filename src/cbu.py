"""Parse Central Bank of Uzbekistan (CBU) Excel reports into tidy tables.

Each monthly CBU report is a small Excel file with a human-friendly layout
(titles, merged cells). The functions below find the needed rows by their
labels, so they work across the 2019–2026 layout changes.
"""

from __future__ import annotations

import re
import warnings
from pathlib import Path

import pandas as pd

AS_OF_RE = re.compile(r"as of\s+([A-Za-z]+\s+\d{1,2},\s*\d{4})")
MONTHS = "january|february|march|april|may|june|july|august|september|october|november|december"


def _parse_date(value) -> pd.Timestamp | None:
    """Parse header cells like 'January 1, 2026', '1st May, 2023' or a real date."""
    if isinstance(value, (pd.Timestamp,)) or hasattr(value, "year") and hasattr(value, "month"):
        return pd.Timestamp(value)
    text = _clean_label(value)
    if not re.search(MONTHS, text, re.I) or not re.search(r"\b(19|20)\d{2}\b", text):
        return None
    text = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", text)
    text = re.sub(r"as of", "", text, flags=re.I).strip()
    try:
        return pd.Timestamp(pd.to_datetime(text))
    except (ValueError, TypeError):
        return None


def _read_sheets(path: Path) -> dict[str, pd.DataFrame]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return pd.read_excel(path, header=None, sheet_name=None)


def _find_sheet(sheets: dict[str, pd.DataFrame], title_start: str) -> pd.DataFrame | None:
    for df in sheets.values():
        if str(df.iloc[0, 0]).strip().lower().startswith(title_start.lower()):
            return df
    return None


def _clean_label(value) -> str:
    text = re.sub(r"\s+", " ", str(value)).strip()
    text = text.replace("Сonsumer", "Consumer")  # one CBU file uses a Cyrillic "С"
    return text.rstrip("*").strip()  # footnote marks like "Microloans*"


def parse_npl(path: Path) -> pd.DataFrame:
    """Return one row per bank (plus system totals) for an NPL report.

    Columns: as_of, bank, group, loans_bn_uzs, npl_bn_uzs.
    """
    sheets = _read_sheets(path)
    df = _find_sheet(sheets, "Information on Non-performing loans")
    if df is None:
        raise ValueError(f"NPL sheet not found in {path.name}")
    match = AS_OF_RE.search(str(df.iloc[0, 0]))
    if not match:
        raise ValueError(f"No 'as of' date in {path.name}")
    as_of = pd.to_datetime(match.group(1), format="%B %d, %Y")

    rows = []
    group = None
    for _, r in df.iterrows():
        first, name = _clean_label(r[0]), _clean_label(r[1])
        loans, npl = pd.to_numeric(r[2], errors="coerce"), pd.to_numeric(r[3], errors="coerce")
        if pd.isna(loans):
            continue
        if first.lower() in {"total", "banking system"}:
            rows.append((as_of, "TOTAL", "system", loans, npl))
        elif first.lower().startswith("banks with state"):
            group = "state"
            rows.append((as_of, "STATE_BANKS", "group", loans, npl))
        elif first.lower().startswith("other banks"):
            group = "private"
            rows.append((as_of, "OTHER_BANKS", "group", loans, npl))
        elif first.replace(".", "").isdigit() and name not in {"", "nan"}:
            rows.append((as_of, name, group, loans, npl))
    out = pd.DataFrame(rows, columns=["as_of", "bank", "group", "loans_bn_uzs", "npl_bn_uzs"])
    return out


def parse_loan_types(path: Path) -> pd.DataFrame:
    """Return loan portfolio by loan type for the latest date in the report.

    Columns: as_of, loan_type, amount_bn_uzs.
    """
    sheets = _read_sheets(path)
    df = _find_sheet(sheets, "Information on the types of loans")
    if df is None:
        df = _find_sheet(sheets, "Information on the loan portfolio")
    if df is None:
        raise ValueError(f"Loan types sheet not found in {path.name}")

    # Find the header row: the row that contains dates like "January 1, 2026".
    header_idx, date_cols = None, []
    for idx in range(min(len(df), 8)):
        cols = [c for c in df.columns if _parse_date(df.iat[idx, c]) is not None]
        if cols:
            header_idx, date_cols = idx, cols
            break
    if header_idx is None:
        # Older layout: one value column, the date is in the title ("... as of January 1, 2020").
        match = AS_OF_RE.search(_clean_label(df.iat[0, 0]))
        if not match:
            raise ValueError(f"No date found in {path.name}")
        as_of = _parse_date(match.group(1))
        header_idx, last_col = 2, 1
    else:
        last_col = date_cols[-1]
        as_of = _parse_date(df.iat[header_idx, last_col])

    rows = []
    parent = None
    for idx in range(header_idx + 1, len(df)):
        label = _clean_label(df.iat[idx, 0])
        value = pd.to_numeric(df.iat[idx, last_col], errors="coerce")
        if label in {"", "nan"} or pd.isna(value):
            continue
        low = label.lower()
        if low.startswith("total loans") or low.startswith("loans to individuals") \
                or low.startswith("loans to legal entities"):
            parent = label
            rows.append((as_of, label, label, value))
        else:
            rows.append((as_of, parent, label, value))
    return pd.DataFrame(rows, columns=["as_of", "parent", "loan_type", "amount_bn_uzs"])


# Known errors in CBU files, checked by hand.
# loan_types_4784641 (published 26 Oct 2026): the column header says "September 1, 2026",
# but the total (659,087 bn UZS) equals the October 1, 2026 total in the NPL report,
# while the real September report shows 648,947 bn UZS. So the true date is October 1.
DATE_FIXES = {"loan_types_4784641": pd.Timestamp("2026-10-01")}


def build_cbu_tables(raw_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Parse all downloaded CBU files: (npl_by_bank, loan_types)."""
    def by_page_id(path: Path) -> int:  # newer CBU pages have larger ids
        return int(path.stem.split("_")[-1])

    npl = [parse_npl(p) for p in sorted(raw_dir.glob("npl_*.xlsx"), key=by_page_id)]
    loans = []
    for p in sorted(raw_dir.glob("loan_types_*.xlsx"), key=by_page_id):
        table = parse_loan_types(p)
        if p.stem in DATE_FIXES:
            table["as_of"] = DATE_FIXES[p.stem]
        loans.append(table)
    npl_df = (pd.concat(npl).drop_duplicates(["as_of", "bank"], keep="last")
              .sort_values(["as_of", "bank"]).reset_index(drop=True))
    loans_df = (pd.concat(loans).drop_duplicates(["as_of", "parent", "loan_type"], keep="last")
                .sort_values(["as_of", "parent", "loan_type"]).reset_index(drop=True))
    return npl_df, loans_df
