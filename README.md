# Should the bank cap follow-up calls?

Don't impose a call limit yet. The best limit depends on how many exposed subscriptions would be lost, which historical records cannot show. First log call-level outcomes, eligibility, and actual costs.

## Main deliverables

- [Power BI dashboard](powerbi/Bank_Marketing_Dashboard.pbix) - Compare limits from three to seven calls in Power BI Desktop.
- [Business insights](reports/Business_Insights.md) - Review the assumptions, break-even thresholds and pilot design.

## Three key findings

1. **Records with 6+ calls took a third of the work.** Across 45,211 campaign observations at a Portuguese bank, those with six or more calls accounted for 34.4% of 124,956 attempts and 4.8% of 5,289 term-deposit subscriptions.
2. **A five-call limit exposes 253 subscriptions.** The bank made 21,156 calls beyond the fifth attempt (16.93% of all calls). The 253 subscriptions came from records that exceeded five calls. How many depended on those extra calls is unknown.
3. **At five calls, the break-even loss is 41.8%.** If the bank avoids half the excess calls and each subscription is worth 100 calls, losing 41.8% of exposed subscriptions would erase the savings. This threshold measures loss tolerance. It cannot rank the limits.

![Power BI overview of calls, subscriptions and prior campaign outcomes](screenshots/powerbi_overview.png)

## SQL - Start here

Open the [MySQL analysis](sql/business_analysis.sql) and follow these questions.

- Q01 and Q05 - Establish the baseline and find where calls concentrate.
- Q12, Q14 and Q21 - Compare limits by contact history, then examine channels and subscription shares by call frequency.
- Q26 and Q27 - Compare limits and see how workload changes with each additional call.

## Limitations

Early subscriptions can stop outreach. Harder cases may receive more calls. The records lack stable person IDs, call-level timing and actual costs, so they cannot establish causal effects or realized savings.

Source: [UCI Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing), Moro, Rita and Cortez (2014), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Supporting files

[Excel workbook](excel/Bank_Marketing_Analysis.xlsx) | [HTML dashboard](reports/dashboard.html) | [PDF briefing](reports/Briefing.pdf) | [PPTX review](reports/Campaign_Review.pptx)

## Reproduce

`tests/test_mysql.py` requires local Windows MySQL binaries (`mysqld.exe` and `mysql.exe`) in the default MySQL 8.0 bin directory or the directory set by `MYSQL_BIN`. Without them, pytest reports `42 passed, 1 skipped` instead of `43 passed`.

Run from the project root with Python 3.12 and uv. The last two commands overwrite the cleaned CSV and notebook.

```shell
uv sync --locked
uv run --no-sync python -m pytest -q
uv run --no-sync python python/data_preparation.py
uv run --no-sync jupyter nbconvert --execute --to notebook --inplace python/exploratory_analysis.ipynb
```

Optional SQL run on a dedicated MySQL 8.0.19+ instance with a fresh `bank_campaign` schema.

```shell
uv run --no-sync python sql/load.py
```
