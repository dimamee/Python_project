"""One-page dashboard: choose the PD cut-off for keeping a credit-card line open.

Run from the project root:

    streamlit run app.py

If data/processed/clients_clean.parquet is missing (e.g. on Streamlit Community
Cloud), the app downloads the UCI file and runs the same cleaning as
notebooks/01_data_cleaning.ipynb.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split

from src.cleaning import clean
from src.download_data import download_uci
from src.metrics import best_cutoff, break_even_pd, client_profit, profit_by_cutoff
from src.model import TARGET, make_features, make_model
from src.plots import ACCENT, GREY, MAIN

ROOT = Path(__file__).resolve().parent
PROCESSED = ROOT / "data" / "processed"
RANDOM_STATE = 42


def load_clients() -> pd.DataFrame:
    path = PROCESSED / "clients_clean.parquet"
    if path.exists():
        return pd.read_parquet(path)
    return clean(download_uci()).reset_index(drop=True)


@st.cache_data
def load_and_score():
    """Same split and model as notebooks/03_analysis.ipynb."""
    clients = load_clients()
    X, y = make_features(clients), clients[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, stratify=y, random_state=RANDOM_STATE)
    model = make_model(RANDOM_STATE)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    pd_train = cross_val_predict(model, X_train, y_train, cv=cv, method="predict_proba")[:, 1]
    model.fit(X_train, y_train)
    pd_test = model.predict_proba(X_test)[:, 1]
    return {
        "y_train": y_train.values, "pd_train": pd_train, "exp_train": clients.loc[X_train.index, "exposure"].values,
        "y_test": y_test.values, "pd_test": pd_test, "exp_test": clients.loc[X_test.index, "exposure"].values,
        "rule_keep": X_test["delay_1"].values == 0,
    }


@st.cache_data
def load_npl():
    npl = pd.read_csv(PROCESSED / "cbu_npl_by_bank.csv", parse_dates=["as_of"])
    system = npl[npl["bank"] == "TOTAL"].set_index("as_of").sort_index()
    return system["npl_bn_uzs"] / system["loans_bn_uzs"]


st.set_page_config(page_title="Порог одобрения по кредитным картам", layout="wide")
st.title("Какой порог PD максимизирует прибыль портфеля кредитных карт?")
st.caption("Клиентские данные: UCI Default of Credit Card Clients (Тайвань, 2005, CC BY 4.0) — не узбекские. "
           "Контекст: статистика ЦБ Узбекистана. Подробности — в README.md и BUSINESS.md.")

with st.sidebar:
    st.header("Допущения")
    margin = st.slider("Годовая маржа на долг", 0.05, 0.30, 0.15, 0.01,
                       help="Процентный доход + комиссии − стоимость фондирования, доля от суммы долга")
    lgd = st.slider("LGD — доля потерь при дефолте", 0.30, 0.90, 0.60, 0.05)
    st.write(f"Порог безубыточности: **PD = {break_even_pd(margin, lgd):.1%}**")

data = load_and_score()
cutoff = float(best_cutoff(profit_by_cutoff(data["y_train"], data["pd_train"], data["exp_train"],
                                            margin=margin, lgd=lgd))["cutoff"])
curve = profit_by_cutoff(data["y_test"], data["pd_test"], data["exp_test"], margin=margin, lgd=lgd)
row = curve.loc[np.isclose(curve["cutoff"], cutoff)].iloc[0]
base = curve.iloc[-1]
rule_profit = client_profit(data["y_test"], data["exp_test"], margin, lgd)[data["rule_keep"]].sum()
total_exposure = data["exp_test"].sum()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Оптимальный порог PD", f"{cutoff:.2f}")
c2.metric("Доля одобренных", f"{row['approval_rate']:.0%}")
c3.metric("Дефолты среди одобренных", f"{row['default_rate_approved']:.1%}",
          delta=f"{(row['default_rate_approved'] - base['default_rate_approved']) * 100:.1f} п.п.", delta_color="inverse")
c4.metric("Прирост прибыли vs «всем»", f"{(row['profit'] - base['profit']) / 1e6:+.1f} млн NT$",
          delta=f"{(row['profit'] - base['profit']) / total_exposure:+.1%} от долга")

left, right = st.columns(2)
with left:
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot(curve["cutoff"], curve["profit"] / 1e6, color=MAIN, lw=2, label="Модель")
    ax.axhline(base["profit"] / 1e6, color=GREY, ls="--", label="Сохранить линию всем")
    ax.axhline(rule_profit / 1e6, color=GREY, ls=":", label="Правило «просрочка»")
    ax.axvline(cutoff, color=ACCENT)
    ax.set_title("Прибыль тестового портфеля (9 000 клиентов) по порогу PD")
    ax.set_xlabel("Порог PD")
    ax.set_ylabel("Прибыль за 12 мес., млн NT$")
    ax.legend(fontsize=8)
    st.pyplot(fig)
with right:
    npl_ratio = load_npl()
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot(npl_ratio.index, npl_ratio * 100, color=ACCENT, lw=2)
    ax.set_title("Узбекистан: доля NPL в банковской системе, %")
    ax.set_xlabel("Дата")
    ax.set_ylabel("NPL, % от кредитов")
    ax.set_ylim(0, None)
    st.pyplot(fig)
    st.caption("Источник: ЦБ Республики Узбекистан.")

st.subheader("Сравнение стратегий на тестовой выборке")
table = pd.DataFrame({
    "Стратегия": ["Сохранить линию всем", "Правило: просрочка в последнем месяце", f"Модель, PD < {cutoff:.2f}"],
    "Прибыль, млн NT$": [base["profit"] / 1e6, rule_profit / 1e6, row["profit"] / 1e6],
    "Прибыль, % от долга": [base["profit"] / total_exposure, rule_profit / total_exposure, row["profit"] / total_exposure],
})
st.dataframe(table.style.format({"Прибыль, млн NT$": "{:.1f}", "Прибыль, % от долга": "{:.1%}"}), hide_index=True)
