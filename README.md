# Bank Marketing Analytics

**Should a bank test a pause after five unsuccessful calls?** Across 45,211 campaign observations, 21,156 attempts occurred beyond the fifth contact. That represents **16.93% of workload**. The affected records include 253 subscriptions, so the recommendation is a controlled pilot before any policy change.

[Read the six-page briefing](reports/Briefing.pdf) · [Review the evidence](reports/Business_Insights.md) · [Download the slides](reports/Campaign_Review.pptx)

![Offline campaign dashboard overview](screenshots/overview.png)

## Explore the project

| Goal | Where to start |
| --- | --- |
| Explore filters without installing software | Extract the ZIP and open [dashboard.html](reports/dashboard.html) in a browser |
| Check the five-attempt scenario | Open [the Excel workbook](excel/Bank_Marketing_Analysis.xlsx) and change cell B4 on Dashboard to a limit from 3 to 7 |
| Follow the analysis | Read the saved [Python notebook](python/exploratory_analysis.ipynb) with its charts |
| Review 30 business questions | Read [MySQL queries](sql/business_analysis.sql), especially Q05, Q21 and Q26 |
| Inspect the BI design | [Power BI project](powerbi/Bank_Marketing_Dashboard.pbip) with an embedded snapshot, five pages and 40 visuals |
| Practice explaining the work | [Interview guide](interview/Interview_Guide.md) with timed answers and 65 questions |

Native Power BI loading, measures and interactions await a supervised Desktop check. The HTML dashboard works independently. The workbook, BI model, notebook and reports are saved snapshots.

## Reproduce the data checks

From the extracted project root, use Python 3.12 and uv. The first command installs the locked dependencies. The tests use local files and require no database or Office applications.

```shell
uv sync --locked
uv run --no-sync python -m pytest -q
```

To rebuild the cleaned CSV, run `uv run --no-sync python python/data_preparation.py`. The [preparation script](python/data_preparation.py) verifies the source hash, preserves the 17 source columns and adds an observation key, groupings and threshold measures. It downloads the UCI archive only if the raw file is missing. Rebuilding this CSV does not refresh the other snapshots.

For optional database practice, use a dedicated local MySQL 8 instance with permission to create and update the **bank_campaign** schema. Review [the schema](sql/database_setup.sql) first. Run `uv run --no-sync python sql/load.py` and enter local credentials at the prompts. The loader creates tables, upserts rows, checks totals and runs all 30 questions. Use the SQL file to view individual results.

## Data and interpretation

S. Moro, P. Rita and P. Cortez (2014), [Bank Marketing](https://doi.org/10.24432/C5K306), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original semicolon-delimited bank-full.csv is preserved as data/bank_raw.csv. The cleaned derivative and summaries use that file alone.

One row describes a campaign observation. There is no stable person ID. The campaign field counts attempts including the last contact. Duration measures only that contact. Historical outcomes cannot establish what would have happened under a different policy.
