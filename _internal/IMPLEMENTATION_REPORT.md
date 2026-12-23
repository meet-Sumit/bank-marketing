# Implementation checkpoint · 23 December 2026

The consolidated local release is ready for review. Native Power BI validation is outstanding. Nothing was published.

## Recovery and scope

- Initial Git checkpoint 7f26ece saved the existing project after screening. The workbook was withheld until its local folder and editor metadata were removed. The untouched workbook is in recovery/original.xlsx.
- recovery/brief.py.corrupt holds the original 9,534 NULL bytes. Its SHA-256 matched the damaged source before replacement. The historical tree under previous and the source CSV remain intact.
- Reconstructed tools/brief.py from the archived Briefing.pdf, pilot notes and current SQL evidence Q01, Q05, Q21 and Q26. From the project root run `.venv/Scripts/python.exe -B _internal/tools/brief.py` with the existing internal packages. The generator writes temporary files, checks each PDF page and reopens the six-slide presentation before replacing outputs.
- The release includes the interview guide. Its practice scripts and historical examples require personal review before use. Internal records, generator dependencies, evidence and backups remain outside the distribution.

## Phase coverage

| Phases | Evidence and limits |
| --- | --- |
| 0–2 | Existing locked environment and business scope retained. Raw SHA-256 matches the pinned source. |
| 3–6 | Source fields, row order, campaign bands and scenarios checked against the cleaned data. Existing notebook has ten executed cells and no saved errors. No kernel rerun. |
| 7–8 | Local schema and loader retained. Thirty question identifiers checked. Used saved SQL results without a new MySQL run. |
| 9 | Removed workbook metadata. Verified archive integrity and nine worksheets. Prior native checks predate repackaging. No Excel launch. |
| 10 | PBIP contains five pages with eight visuals each, 14 measures and a matching embedded CSV. Native execution remains unverified. |
| 11 | All five thresholds reconciled. Financial examples are conditional. No pilot was conducted. |
| 12 | Eight offline pytest checks passed. The previous 45-test suite covered the earlier layout. |
| 13 | Rebuilt six-page PDF, editable slides and insights report. Programmatic checks covered text and file structure. No native rendering review. |
| 14 | README, source attribution, local Git checkpoints and verified release ZIP. No fresh dependency installation or publication. |
| 15 | One interview guide contains four timed answers, STAR, 16 exercises and 65 questions with answers. |

## Verification and handoff

Run `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider` locally. Checks cover the raw hash, all 45,211 records, frequency totals, thresholds, SQL numbering, notebook evidence, BI structure and embedded data, Office packages and document links.

The distribution release/Bank-Marketing-Analytics.zip contains 73 files under one project directory. A pattern scan checked release files and decompressed Office entries for common credentials and personal paths. Each ZIP entry was read back and compared byte for byte with its source. SHA-256 is `9ce50f580d33c58429c60fa06374667b0bb3628667150d2a6fbec6f5cd6f6693`.

In a supervised Power BI Desktop session, open the PBIP, verify the model loads and review each visual and filter. Confirm 45,211 records, 124,956 attempts, 5,289 subscriptions and 21,156 attempts above five. Check the three-attempt result of 36,916. Record any discrepancies before claiming native support. No PBIX was generated.
