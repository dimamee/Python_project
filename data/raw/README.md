# Сырые данные

Сырые файлы не хранятся в репозитории. Скачайте их одной командой из корня проекта:

```bash
python -m src.download_data
```

| Файл | Источник | Лицензия |
|---|---|---|
| `default_of_credit_card_clients.xls` | [UCI Machine Learning Repository, dataset 350](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) | CC BY 4.0 |
| `cbu/npl_<id>.xlsx` | ЦБ Узбекистана, «Information on Non-performing loans of commercial banks», страница `https://cbu.uz/en/statistics/bankstats/<id>/` | открытая статистика ЦБ, ссылка на источник обязательна |
| `cbu/loan_types_<id>.xlsx` | ЦБ Узбекистана, «Information on the types of loans» | то же |

`cbu_sources.csv` — список страниц ЦБ (тип отчёта, id страницы, дата публикации, заголовок), собранный 12.12.2026 из раздела [Статистика банковского сектора](https://cbu.uz/en/statistics/bankstats/).
