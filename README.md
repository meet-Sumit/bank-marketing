# Bank Marketing Analytics

**Which follow-up limits merit a trial?** This analysis uses 45,211 campaign observations from a Portuguese bank to compare five contact limits for term-deposit marketing. It connects the workload recorded in the data to a decision about which policy, if any, merits a pilot.

[Executive briefing](reports/Briefing.pdf) · [Power BI dashboard](powerbi/Bank_Marketing_Dashboard.pbix) · [Business analysis](reports/Business_Insights.md) · [Presentation](reports/Campaign_Review.pptx)

![Power BI executive overview showing attempts, subscriptions, response and prior campaign outcomes](screenshots/powerbi_overview.png)

## Business problem and objectives

Operations wants to reduce repeated outreach. Marketing needs to protect subscriptions. An early success can end a campaign, so lower response among people receiving more calls does not establish that later calls are ineffective.

- Identify where repeat attempts concentrate and how much workload exceeds each limit from three to seven.
- Compare observations with and without previous campaign contact.
- Estimate how much lost contribution would offset the value of fewer attempts and assess whether a controlled pilot is feasible.

## Key findings

| Metric | Result | Interpretation |
| --- | ---: | --- |
| Campaign observations | 45,211 | A person may appear more than once |
| Contact attempts | 124,956 | Includes the last contact |
| Subscriptions | 5,289 | 11.70% of observations |
| Attempts above five | 21,156 | 16.93% of all attempts |
| Subscriptions in observations above five | 253 | Outcomes exposed to a policy change, with actual losses unknown |

The 6+ group accounts for **34.4% of attempts and 4.8% of subscriptions**. Only attempts beyond the chosen limit count as excess. For example, eight attempts contribute three excess attempts at a limit of five.

### What changes the decision?

Assume half the excess attempts can be avoided, a quarter of exposed subscriptions would be lost, and each subscription contributes the cost of 100 calls. Net value in call-cost units equals avoided attempts minus lost contribution. Power BI fixes these assumptions. At a limit of five, raising the value per subscription from 100 to 250 in the offline dashboard changes net value from +4,253 to -5,234.5. Unchanged practice has a net value of zero.

| Population | Highest modeled net among tested caps | Implication |
| --- | ---: | --- |
| All observations | +4,375.5 at six | Six beats five by only 122.5 units |
| No previous contact | +4,857.5 at four | Evaluate four first for this group |
| Previous contact | -49.5 at seven | Every tested cap trails current practice |

![Power BI scenario economics showing opportunity cost, modeled net and break-even contribution for limits three through seven](screenshots/powerbi_economics.png)

**Recommendation** — Keep current practice while measuring actual costs, eligibility and consent. A pilot with a 6% control response, equal expected rates and a one-percentage-point non-inferiority margin would need about 8,854 evaluable people per arm. The 5,491 observations without previous contact that exceeded four attempts cannot establish recruitment capacity. See the [sensitivity analysis and pilot design](reports/Business_Insights.md).

## Explore the dashboards

Open the [PBIX](powerbi/Bank_Marketing_Dashboard.pbix) in Power BI Desktop for the populated report. To inspect the [editable PBIP project](powerbi/Bank_Marketing_Dashboard.pbip), keep the entire powerbi folder together and select **Refresh now** on first open. The source snapshot is embedded. Pages 4 and 5 share a single limit selector, initially five. Changing it updates the cards on both pages. Page 5 keeps all limits in its comparison charts and table. Frequency share on page 4 divides each band’s attempts by all visible attempts.

Other Power BI pages cover [customer segments](screenshots/powerbi_segments.png), [campaign performance](screenshots/powerbi_campaign.png) and [contact efficiency](screenshots/powerbi_efficiency.png).

Without Power BI, download [dashboard.html](reports/dashboard.html) and open it locally in a browser. Filter by history or channel, change the loss and contribution assumptions, and export results to CSV. [Preview the offline dashboard](screenshots/overview.png).

## Dataset and cleaning

S. Moro, P. Rita and P. Cortez (2014), [Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing), UCI Machine Learning Repository, [DOI 10.24432/C5K306](https://doi.org/10.24432/C5K306). The [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/) applies to the dataset.

The [raw CSV](data/bank_raw.csv) preserves the semicolon-delimited bank-full.csv file. Its 17 columns describe customer characteristics, loans, contact history, campaign activity and the subscription outcome. The [cleaned CSV](data/bank_cleaned.csv) adds 14 fields, including a row key, group labels, month order and excess attempts.

The [preparation script](python/data_preparation.py) checks the source hash, schema, types, missing values, exact duplicates, ranges and category mappings. It keeps valid negative balances and separates no previous contact from an unknown previous outcome. Every original field and derived column is checked after a CSV round trip.

## Tools and workflow

| Stage | Implementation |
| --- | --- |
| Profile and explore | [Python notebook](python/exploratory_analysis.ipynb) using pandas, NumPy, Matplotlib and Seaborn for 13 charts and 360 scenarios |
| Validate in SQL | [30 MySQL 8 queries](sql/business_analysis.sql) covering workload, segmentation, rankings and thresholds. Start with Q01, Q12 and Q26 |
| Check spreadsheet calculations | [Excel workbook](excel/Bank_Marketing_Analysis.xlsx) with formulas, charts, PivotTable and slicer. Dashboard B4 selects a cap from 3 to 7. The pivot slicer filters that pivot only. Excel measures historical workload and subscriptions exposed. Use the notebook or HTML for financial sensitivity |
| Compare policies | Power Query loads typed data. A disconnected limit table drives DAX measures across five pages and 40 visuals |
| Communicate the decision | [Six-page PDF](reports/Briefing.pdf), [editable slides](reports/Campaign_Review.pptx) and [technical walkthrough and data dictionary](interview/Interview_Guide.md) |

## Verification and limitations

The MySQL loader produced identical outputs on two runs. Python matched all 30 result sets. Native Excel recalculated all five limits. After reopening the PBIX, all 17 measures matched Python across five limits and four populations. The [offline tests](tests/test_project.py) check the data, calculations and saved artifacts.

The source lacks stable person IDs, call-level timestamps and actual costs. Duration covers the last contact only. Month labels pool years. Current campaign outcomes, duration and attempt counts would leak future information into a pre-call model. The financial scenarios are illustrative and cannot establish realized savings.

## Reproduce the analysis

Use Python 3.12 and uv from the project root. The core tests use the included files without Office. The [SQL integration test](tests/test_mysql.py) automatically runs when MySQL 8 server and client executables are available. If they are missing, pytest reports a skip.

```shell
uv sync --locked
uv run --no-sync python -m pytest -q
```

For the SQL test on Windows, install MySQL 8.0.19 or newer in the 8.0 series and set the MYSQL_BIN environment variable to its bin directory if installed outside the default location. Run `uv run --no-sync python -m pytest -q -s tests/test_mysql.py` and confirm a pass. The test starts a temporary loopback-only instance, loads twice, checks all 30 result sets in order against Python, exercises median edge cases and shuts down. It does not use your existing database.

To regenerate the cleaned CSV and execute the notebook, run the following commands in order. They replace those two files. Other reports and dashboards remain saved snapshots.

```shell
uv run --no-sync python python/data_preparation.py
uv run --no-sync jupyter nbconvert --execute --to notebook --inplace python/exploratory_analysis.ipynb
```

For optional SQL reproduction, use a dedicated local MySQL instance (tested on 8.0.46). Review the [schema](sql/database_setup.sql) and [loader](sql/load.py) first. Start with a fresh bank_campaign schema and a local account permitted to create and update its objects. Enter credentials at the prompts.

```shell
uv run --no-sync python sql/load.py
```

The loader creates tables, upserts observations, validates totals and runs all 30 questions. Inspect individual results with the SQL file.
