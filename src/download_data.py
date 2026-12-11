"""Download the raw data used in the project.

Two sources:
1. UCI "Default of Credit Card Clients" (CC BY 4.0) — client-level data, Taiwan, 2005.
2. Central Bank of Uzbekistan (cbu.uz) — monthly banking statistics:
   non-performing loans (NPL) and loan portfolio by loan type.
   The list of CBU pages is stored in data/raw/cbu_sources.csv.

Files are cached: an existing file is not downloaded again.
Run from the project root:  python -m src.download_data
"""

from __future__ import annotations

import io
import re
import time
import zipfile
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CBU_DIR = RAW / "cbu"

UCI_URL = "https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip"
UCI_FILE = RAW / "default_of_credit_card_clients.xls"

CBU_BASE = "https://cbu.uz"
CBU_PAGE = CBU_BASE + "/en/statistics/bankstats/{page_id}/"
HEADERS = {"User-Agent": "Mozilla/5.0 (portfolio-data-project)"}


def download_uci() -> Path:
    """Download and unzip the UCI credit card default dataset."""
    if UCI_FILE.exists():
        print(f"[skip] {UCI_FILE.name} already exists")
        return UCI_FILE
    print("[get] UCI default of credit card clients")
    resp = requests.get(UCI_URL, headers=HEADERS, timeout=120)
    resp.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        xls_name = next(n for n in zf.namelist() if n.endswith(".xls"))
        UCI_FILE.write_bytes(zf.read(xls_name))
    return UCI_FILE


def download_cbu(sleep_seconds: float = 1.0) -> list[Path]:
    """Download every CBU xlsx listed in data/raw/cbu_sources.csv."""
    CBU_DIR.mkdir(parents=True, exist_ok=True)
    sources = pd.read_csv(RAW / "cbu_sources.csv", dtype={"page_id": str})
    saved = []
    for row in sources.itertuples():
        target = CBU_DIR / f"{row.kind}_{row.page_id}.xlsx"
        if target.exists():
            saved.append(target)
            continue
        page = requests.get(CBU_PAGE.format(page_id=row.page_id), headers=HEADERS, timeout=60)
        page.raise_for_status()
        match = re.search(r'href="(/upload/[^"]+\.xlsx?)"', page.text)
        if not match:
            print(f"[warn] no Excel link on page {row.page_id}")
            continue
        file_resp = requests.get(CBU_BASE + match.group(1), headers=HEADERS, timeout=60)
        file_resp.raise_for_status()
        target.write_bytes(file_resp.content)
        saved.append(target)
        print(f"[get] {target.name}")
        time.sleep(sleep_seconds)  # be polite to the CBU server
    return saved


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    download_uci()
    files = download_cbu()
    print(f"Done: UCI file + {len(files)} CBU files in {RAW}")
