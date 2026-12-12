# Скоринг кредитных карт: какой порог PD максимизирует прибыль портфеля

**Задача:** помочь руководителю розничного кредитования выбрать, каким клиентам сохранять кредитную линию по карте, чтобы прибыль портфеля с учётом потерь от дефолтов была максимальной. Контекст — банковский сектор Узбекистана (данные ЦБ).

**Живой дашборд:** https://credit-card-cutoff-uz.streamlit.app (первое открытие после простоя может занять ~1 минуту).

> **English summary.** Live dashboard: https://credit-card-cutoff-uz.streamlit.app. A credit-risk analytics project for the retail banking context of Uzbekistan. Client-level data are the open UCI "Default of Credit Card Clients" dataset (Taiwan, 2005, CC BY 4.0) because Uzbek bank client data are not public; the Uzbek context comes from 80+ monthly Central Bank of Uzbekistan reports (NPL by bank, loans by type, 2019–2026). I cleaned the data in pandas, answered business questions with 8 SQL queries in DuckDB, tested segment differences (z-test, chi-square), and built an interpretable logistic-regression PD model (test ROC-AUC 0.758, well calibrated). Choosing the profit-maximising PD cut-off (0.20) turns a loss-making portfolio (−1.3% of exposure) into a profitable one (+4.7%) on the hold-out set; an honest finding is that a simple "freeze on current delinquency" rule captures most of this gain, and the model adds the most when margins are thin and losses are high.

## Ключевые результаты

*Клиентские результаты получены на тайваньском датасете (не узбекском) при допущениях: маржа 15% годовых, LGD 60% (см. [BUSINESS.md](BUSINESS.md)). Все числа — на тестовой выборке из 9 000 клиентов, которую модель не видела.*

- **Без отбора портфель убыточен:** доля дефолтов 22,1% выше порога безубыточности 20% → −5,8 млн NT$ (−1,3% от суммы долга) за год.
- **Модель PD (логистическая регрессия) с порогом PD < 0,20** сохраняет линию 71% клиентов, снижает долю дефолтов среди них до **12,6%** и даёт **+21,8 млн NT$ (+4,7% от долга)** — прирост **27,6 млн NT$, или 6,0 п.п. от суммы долга**; отсекает 60% будущих дефолтов.
- **Качество модели:** ROC-AUC 0,758 на тесте (0,771 ± 0,007 на кросс-валидации), прогноз PD хорошо откалиброван; 30% самых рискованных клиентов дают 61% дефолтов.
- **Главный драйвер риска — текущая просрочка:** каждый месяц просрочки увеличивает шансы дефолта в 2,1 раза; при просрочке на 2 месяца доля дефолтов 69% против 13% у клиентов без просрочки.
- **Честный вывод:** простое правило «заморозить линию при текущей просрочке» даёт почти тот же эффект (+21,0 млн NT$). Модель выигрывает у правила до **+2,3% от долга**, когда маржа низкая, а потери высокие, и позволяет пересчитать порог под любую экономику продукта (оптимум от 0,10 до 0,33).
- **Контекст Узбекистана (ЦБ):** доля кредитов физлицам выросла с 18,9% (01.2020) до 37,4% (11.2026), NPL банковской системы — 3,9% на 01.11.2026.

![Прибыль портфеля в зависимости от порога PD](reports/figures/profit_by_cutoff.png)

![Кредиты физическим лицам в Узбекистане](reports/figures/uz_retail_loans.png)

## Стек

Python 3.11+ · pandas · NumPy · DuckDB (SQL) · Matplotlib · Seaborn · SciPy · statsmodels · scikit-learn · Streamlit · Jupyter · Git

## Как запустить

```bash
git clone https://github.com/dimamee/Python_project.git && cd Python_project
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python -m src.download_data          # скачать данные UCI и ЦБ (~10 МБ, ~7 минут)
jupyter nbconvert --to notebook --execute --inplace notebooks/01_data_cleaning.ipynb notebooks/02_eda.ipynb notebooks/03_analysis.ipynb
streamlit run app.py                 # дашборд (необязательно)
```

Ноутбуки можно открыть и в Jupyter (`jupyter lab`) и выполнить по порядку: 01 → 02 → 03.

## Структура репозитория

```
README.md            — эта страница
BUSINESS.md          — бизнес-описание: контекст, выводы, рекомендации, риски
TECHNICAL.md         — техническое описание: пайплайн, технологии, SQL, модель, вопросы к собеседованию
RESEARCH.md          — исследование: сектор Узбекистана, 16 вакансий, источники данных, выбор идеи
TASK.md              — техническое задание для исполнителя
app.py               — дашборд Streamlit
requirements.txt     — зафиксированные версии библиотек
data/raw/            — сырые данные (скачиваются скриптом, не хранятся в git)
data/processed/      — очищенные данные ЦБ (CSV); данные клиентов создаёт ноутбук 01
notebooks/
  01_data_cleaning.ipynb — очистка клиентов и парсинг 160+ Excel-отчётов ЦБ
  02_eda.ipynb           — разведочный анализ и контекст Узбекистана
  03_analysis.ipynb      — SQL, статистика, модель PD, выбор порога, чувствительность
sql/                 — 8 аналитических запросов (DuckDB)
src/                 — функции: загрузка, парсинг ЦБ, очистка, признаки и модель, метрики, БД, графики
reports/figures/     — графики
```

Подробности: [BUSINESS.md](BUSINESS.md) · [TECHNICAL.md](TECHNICAL.md) · [RESEARCH.md](RESEARCH.md) · [TASK.md](TASK.md)

![Дашборд](reports/figures/dashboard.jpg)

## Источники данных и лицензии

| Данные | Источник | Лицензия |
|---|---|---|
| 30 000 держателей кредитных карт, Тайвань, апрель–октябрь 2005 | Yeh, I. (2009). *Default of Credit Card Clients* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H | CC BY 4.0 |
| NPL коммерческих банков Узбекистана, 80 месячных отчётов (04.2020–11.2026) | Центральный банк Республики Узбекистан, [статистика банковского сектора](https://cbu.uz/en/statistics/bankstats/) | официальная публичная статистика, используется со ссылкой на источник |
| Кредитный портфель по видам кредитов, 84 месячных отчёта (06.2019–11.2026) | там же | то же |
| Тренды сектора, долговая нагрузка | ЦБ Узбекистана, [Отчёт о финансовой стабильности за 2025 год](https://cbu.uz/upload/medialibrary/f5f/iqjyfmdh69h9yaojzm1dd16q7dyxeh0q/Financial-Stability-Report-for-2025.pdf) | то же |

Клиентский датасет — **не узбекский**: банки Узбекистана не публикуют данные клиентов. Синтетические данные не используются.
