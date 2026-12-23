# Bank Marketing Analytics

**Which follow-up limits should a bank evaluate?** Across 45,211 campaign observations, 21,156 attempts occurred beyond the fifth contact. That represents **16.93% of workload**. The affected records include 253 subscriptions. At 50% avoidance, 25% loss and contribution of 100 call costs, six leads five by just 122.5 units. Four leads without previous contact. Every tested cap is negative for the prior-contact group. Keep current practice until costs and pilot feasibility are established.

[Read the six-page briefing](reports/Briefing.pdf) · [Review the evidence](reports/Business_Insights.md) · [Download the slides](reports/Campaign_Review.pptx)

![Offline campaign dashboard overview](screenshots/overview.png)

## Explore the project

| Goal | Where to start |
| --- | --- |
| Compare limits, change loss assumptions and export CSV | Extract the ZIP and open [dashboard.html](reports/dashboard.html) in a browser |
| Check the five-attempt scenario | Open [the Excel workbook](excel/Bank_Marketing_Analysis.xlsx) and change cell B4 on Dashboard to a limit from 3 to 7 |
| Follow the analysis | Read the saved [Python notebook](python/exploratory_analysis.ipynb) with its charts |
| Review 30 business questions | Read [MySQL queries](sql/business_analysis.sql), especially Q05, Q12, Q21 and Q26 |
| Explore the report | [Power BI Desktop file](powerbi/Bank_Marketing_Dashboard.pbix) with loaded data and [scenario screenshot](screenshots/powerbi_economics.png) |
| Inspect the BI design | [Power BI project](powerbi/Bank_Marketing_Dashboard.pbip) with an embedded snapshot, five pages and 40 visuals |
| Practice explaining the work | [Interview guide](interview/Interview_Guide.md) with timed answers and 65 questions |

The disconnected Limits table drives threshold measures. The Scenario Economics page uses the assumptions above. Open the PBIX for the validated snapshot. For a clean PBIP checkout, select **Refresh now** to load the embedded data. Desktop rendered all five pages. All 17 measures matched independent calculations across five caps and four populations. The prior, channel, education, history and limit slicers were exercised and reset. The HTML dashboard works independently. The workbook passed all five limit checks and a cellular slicer reset in native Excel. The workbook, BI model, notebook and reports are saved snapshots.

## Reproduce the data checks

From the extracted project root, use Python 3.12 and uv. The first command installs the locked dependencies. The tests use local files and require no database or Office applications.

```shell
uv sync --locked
uv run --no-sync python -m pytest -q
```

To rebuild the cleaned CSV, run `uv run --no-sync python python/data_preparation.py`. The [preparation script](python/data_preparation.py) verifies the source hash, preserves the 17 source columns and adds an observation key, groupings and threshold measures. It downloads the UCI archive only if the raw file is missing. Rebuilding this CSV does not refresh the other snapshots.

For optional database practice, use a dedicated local MySQL 8.0.19+ instance with a fresh project schema with permission to create and update the **bank_campaign** schema. Review [the schema](sql/database_setup.sql) first. Run `uv run --no-sync python sql/load.py` and enter local credentials at the prompts. The loader creates tables, upserts rows, checks totals and runs all 30 questions. Use the SQL file to view individual results.

## Data and interpretation

S. Moro, P. Rita and P. Cortez (2014), [Bank Marketing](https://doi.org/10.24432/C5K306), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original semicolon-delimited bank-full.csv is preserved as data/bank_raw.csv. The cleaned derivative and summaries use that file alone.

One row describes a campaign observation. There is no stable person ID. The campaign field counts attempts including the last contact. Duration measures only that contact. Historical outcomes cannot establish what would have happened under a different policy.

## Rebuild the analysis

After preparing the data, run the notebook from the project root with the following command. It executes the charts, subgroup comparisons, sensitivity grid and approximate non-inferiority planning calculations. The saved report artifacts are separate exports.

    uv run --no-sync jupyter nbconvert --execute --to notebook --inplace python/exploratory_analysis.ipynb

Use the SQL loader only on a dedicated instance. Existing tables are reused, so new constraints apply on fresh creation. Q12 compares prior-contact groups. Q22 averages both middle positions for even counts. Month labels pool years and cannot establish a time trend. The project is descriptive. Outcome, current campaign attempts, duration and derived exposure would leak future information into a pre-call model.
