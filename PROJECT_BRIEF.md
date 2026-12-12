# Project Brief: Credit Card Default Risk and Approval Cut-off

**Repo:** https://github.com/dimamee/Python_project  
**Live dashboard:** https://credit-card-cutoff-uz.streamlit.app

## What it is
A banking analytics portfolio project for a Junior Data Analyst role at a bank in Uzbekistan. It answers one business question:
**Which clients should keep their credit-card limit, and which should have it frozen, so that the portfolio earns the most money?**

## Why this topic
- Loans to individuals in Uzbekistan grew from 19% to 37% of all bank loans (2020–2026). The Central Bank names retail credit risk as a key risk.
- I reviewed 16 bank analyst vacancies on hh.uz: all ask for SQL, 10 ask for Python, and 10 mention risk work. One NBU vacancy describes this exact task: choosing cut-offs and measuring their effect on approval, defaults and profit.

## Data
| Source | What | Used for |
|---|---|---|
| UCI "Default of Credit Card Clients" (Taiwan, 2005) | 30,000 clients, 6 months of payment history | Default-risk model and cut-off |
| Central Bank of Uzbekistan (cbu.uz) | 165 monthly Excel reports | Bad-loan (NPL) and loan-type trends in Uzbekistan |

The client data is **not Uzbek**: no open client-level data exists for Uzbekistan. The project says this everywhere.

## How it works
1. **Cleaning** (notebook 01): fix category codes and build features (delays, credit-line usage, payments).
2. **EDA + SQL** (notebook 02, 8 DuckDB queries): default rates by segment, transitions between overdue statuses, and Uzbek NPL trends and a bank ranking.
3. **Model + business** (notebook 03):
   - A logistic regression predicts the probability of default (PD).
   - Profit per client = margin × debt if the client repays, minus loss rate × debt if they default (assumed 15% margin, 60% loss rate).
   - The cut-off with the highest total profit is chosen: freeze the limit if PD ≥ 0.20.
   - Statistical tests and sensitivity checks on the assumptions.
4. **Dashboard** (`app.py`, Streamlit): move the margin and loss-rate sliders to see the best cut-off and the profit.

## Key results (test set, 9,000 clients)
- Model quality: ROC-AUC **0.758** (1.0 is perfect, 0.5 is guessing).
- Clients kept: **70.6%**. Default rate among them fell from 22.1% to **12.6%**.
- Portfolio profit: from **−1.3%** of debt (keep everyone) to **+4.7%**, i.e. +27.6M NT$.
- A simple rule ("freeze if the client is late now") is almost as good. The model adds only +0.2%, up to +2.3% in bad conditions. The project states this openly.
- Uzbekistan: bad loans are 3.93% (Nov 2026). State banks hold 64.5% of all loans.

## Limitations
- Taiwanese data from 2005, not Uzbek.
- Profit figures depend on the assumed margin and loss rate. The model beats keeping everyone in all 25 combinations tested.
- "Default" here means being late on next month's payment, not a final loss.

## Stack
Python (pandas, NumPy, scikit-learn, statsmodels, SciPy), SQL (DuckDB), Matplotlib/Seaborn, Streamlit, Jupyter, Git/GitHub.

## Where to look
`README.md` → `BUSINESS.md` → `notebooks/03_analysis.ipynb` → `TECHNICAL.md` (15 interview questions with answers).
