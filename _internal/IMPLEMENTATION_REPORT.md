# Bank Marketing Analytics verification record

## Recovery and scope

Local tag recovery-before-upgrade-6a21465 preserves commit 6a21465238aae7128c6b25c35af2a2dfb4872612. The prior ZIP is in recovery/pre_upgrade.zip. Previous implementation, audit, source and original workbook remain in the historical and recovery areas. The old setup audit predates the analysis. Removed the redundant damaged generator backup only after confirming equality with the preserved 9,534-byte NULL copy. No active tracked file was empty or showed NULL corruption in text. Historical reports are reference material. README.md is the portfolio entry point.

## Executed checks

| Area | Status | Evidence and limits |
| --- | --- | --- |
| Source and preparation | VERIFIED | UCI dataset 222, archived bank+marketing.zip digest e0bf5f5de5b846e2f18e9d90606637267d46dfa260e0f17bb12e605db5efbeb4. The nested bank-full.csv bytes match the pinned raw CSV and previous release. Rebuilt 45,211 rows with 17 original and 14 added columns. Reconciliation rejects altered features. |
| Python | VERIFIED | Ran preparation and the complete notebook with thread limits. Ten code cells, 13 charts and no saved errors. One current-campaign observation per row. Pre-call variables exclude current outcomes and timing. |
| Business analysis | VERIFIED | Independent raw aggregation yielded 124,956 attempts, 5,289 subscriptions, 21,156 above five and 253 exposed wins. Net at six exceeds five by 122.5 under 50% avoidance, 25% loss and contribution 100. Four leads without history. All prior-contact alternatives are negative. No measured savings or causal effect. Pilot enrollment is hypothetical. |
| SQL | VERIFIED | Disposable MySQL 8.0.46 on loopback. Two loads, 45,211 distinct keys each, 30 identical result files. Four index names including primary, six checks. Python compared each result as a multiset within 0.000101 for aggregate rounding. See evidence/mysql.txt and evidence/sql. Existing service was not used. |
| Excel | VERIFIED | Nine sheets, one table, two charts, one pivot. Native hidden Excel automation checked Dashboard D7 for caps 3?7 (36,916 / 27,275 / 21,156 / 16,801 / 13,737). Cellular 6+ returned 180 and reset to 253. Saved a copy, removed machine path and editor metadata and checked the archive, 244 cached formula cells and scenario KPIs. See evidence/excel.txt. |
| Power BI definitions | VERIFIED | Generated and schema-checked report JSON. Five pages, 40 containers, 17 measures, bindings, non-overlap, calendar sort key and embedded CSV checked. Limits intentionally disconnected. Blank counts default to zero and undefined ratios stay blank. |
| Power BI Desktop and PBIX | BLOCKED | Automatic approval review rejected Desktop launch because of the earlier supervised-session restriction and resource risk. DAX execution, card rendering, slicers and interactions remain INCOMPLETE. No PBIX claimed. Check totals and caps in a supervised session before saving a genuine PBIX. |
| HTML | VERIFIED | Node harness exercised five pages, cap and history selections, cellular subset, reset, CSV payload and all 360 scenario rows against raw data. Headless Edge checked horizontal overflow at 496 and 1340 CSS pixels, and captured the dashboard screenshot. Browser download UI was not exercised. |
| Reports and interview | VERIFIED | Six PDF pages and six editable slides reopened. Numeric tokens matched across corresponding pages. Updated the business memo and 65-question guide. Native PowerPoint layout was not reviewed. |
| Test suite | VERIFIED | 12 passed. Initial formula test omitted 24 shared cells. Corrected after XML inspection. The separate JavaScript harness initially read duration instead of campaign in its independent comparison. Corrected the input index and reran successfully. |
| Distribution | VERIFIED | 73 files screened for common credential and local path patterns including unpacked Office contents. ZIP entries read back and compared byte for byte. SHA-256 d0aa39442750510fc437e0a727c063b243ec27f68c82f8065dbddb9760cb14d4. No fresh environment install or external publication. |

## Local reproduction

Use the existing locked environment, one job at a time. Set OMP_NUM_THREADS, MKL_NUM_THREADS, OPENBLAS_NUM_THREADS and NUMEXPR_NUM_THREADS to 1. Run from the repository root.

    python python/data_preparation.py
    python _internal/tools/notebook.py exploratory
    python _internal/tools/check_mysql.py
    python _internal/tools/reconcile_sql.py
    python _internal/tools/powerbi.py
    node _internal/tools/dashboard_check.js
    python _internal/tools/brief.py
    python -m pytest -q -p no:cacheprovider

Internal generators rely on the preserved local packages, schemas, historical Power Query and DAX templates and SQL evidence. The reviewed native Excel copy is retained privately. The distribution contains the clean workbook. Keep internal evidence and private files outside public uploads.
