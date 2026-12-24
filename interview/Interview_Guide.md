# Interview rehearsal

Use these as practice scripts. Describe your actual contribution honestly, including help from tools. Reproduce the calculations and controls before claiming individual proficiency. The 65 questions below include all 30 SQL examples.

## 30 seconds

This portfolio study asks whether a bank should test fewer follow-up calls. Across 45,211 campaign records, 21,156 reported attempts exceeded five per record. That is 16.93% of workload. Those records contain 253 subscriptions. Six leads overall under illustrative costs, while four leads without previous contact. I would measure eligibility before testing either. The file cannot show how many would have occurred if outreach had stopped.

## One minute

Imagine an operations lead asking whether repeated telephone outreach is worth the effort. The UCI Bank Marketing data records both how many attempts were made and whether the customer subscribed. A row can represent multiple calls. It cannot establish a unique customer.

This project uses Python to validate and group the data, MySQL to answer 30 business questions and Excel and an offline dashboard to compare limits. At five attempts, the historical excess was 21,156 out of 124,956 contacts. Frequent outreach had lower observed response, but successful conversations can also stop calls early. That makes the direction of cause uncertain.

At 50% avoidance, 25% loss and 100 call costs per win, six narrowly beats five and all caps are negative with prior contact. I would check feasibility first. The project has no measured financial savings.

## Three minutes

The problem is balancing staff time against the risk of losing subscriptions. A bank might assume that making fewer calls would be cheaper, but stopping a call that would have produced a valuable subscription could be costly.

The first step was to establish the unit. The UCI full file contains 45,211 observations, 124,956 attempts and 5,289 subscriptions. A subscription rate of 11.70% uses rows as the denominator. Total workload per subscription uses all attempts. The two measures answer different questions.

Python checks the source CSV hash, keeps negative balances and distinguishes unknown previous outcomes from no previous contact. The original validation ran the loader twice to check that rows are not duplicated. Thirty SQL queries explore frequency, customer attributes, channels and alternative limits. The Excel dashboard and offline report make the results easier to inspect.

The most interesting group has six or more contacts. It represents more than a third of attempts but less than five percent of subscriptions. Removing the first five contacts from consideration leaves 21,156 historical attempts above the limit. The affected rows contain 253 subscriptions. Calling these losses would assume an outcome we never observed.

I compared the value of workload avoided with the contribution at risk. Suppose we remove half the excess and lose a quarter of exposed subscriptions. At a contribution of 100 marginal call costs, a six-call limit beats five by just 122.5 units. That small advantage disappears if the loss rate falls below about 23.67%. The historical data cannot estimate that rate.

The ranking changes with previous contact. Four leads without previous contact, but even seven trails usual practice in the prior group. A single blanket rule would miss that difference. I would first log unique eligible people and check consent. Even assuming equal response at six percent and allowing a one-point decline, we would need about 8,854 people per arm. The historical no-history group above four contains only 5,491 observations.

If recruitment is feasible, I would randomize eligible people without prior campaign contact after four unsuccessful attempts and compare usual outreach with stopping. I would measure subscriptions over 30 days, attempts, complaints and incremental cost. The final recommendation depends on whether the bank can protect response while improving net value.

## Five-minute walkthrough

Use the six [briefing slides](../reports/Briefing.pdf) and pause for a live demonstration.

**0:00–0:45 · Frame the decision.** Marketing wants subscriptions and operations wants manageable workload. I chose this question because those objectives can conflict. The data comes from a historical Portuguese telephone campaign study. Each row describes a campaign observation, with attempts and an outcome. The file lacks a person key, so I describe records. The original full file was selected by name from the official archive and verified by checksum. Appending the sample would overweight selected rows.

**0:45–1:35 · Explain trust.** Show the row comparison in tests/test_project.py. Every original value survived the CSV round trip. There were no exact duplicates, yet people could appear more than once. Negative annual balances are plausible and part of the population. An interesting check concerns previous campaigns. The file has 36,959 unknown outcomes but only 36,954 rows with no prior contact. Five rows had earlier contacts and no known outcome. I kept that distinction. Another trap is last-call duration. It is associated with response but cannot be known before placing the call.

**1:35–2:20 · Explain volume and yield.** Open the frequency chart. The response moves from 13.19% at one or two contacts to 5.81% at six or more. This pattern also appears within each recorded channel. A successful early call may stop further contact. More difficult cases may accumulate more calls. Those explanations remain possible even after comparing within channels. I use the difference to identify a useful experiment rather than estimate a treatment effect.

**2:20–3:15 · Demonstrate the calculation.** Open Excel Dashboard. An observation with two attempts contributes zero above five. A record with eight contributes three. The calculation takes the positive difference for each row before summing. At five the total is 21,156. Switch to three and show 36,916. Explain why the number of exposed subscriptions moves from 253 to 709. Open Pivot Review, select cellular and inspect the 6+ group. It contains 180 subscriptions. Clear the slicer and explain why the dashboard still uses all rows. Show Q26 and identify the extra limit dimension in the SQL.

**3:15–4:05 · Explain value.** The bank has no unit cost or observed treatment outcome in this dataset. The sensitivity example on slide five measures results in marginal call costs. If half the historical excess were avoided and a quarter of exposed subscriptions lost, the sign depends on the contribution per subscription. At 100 call costs the balance is positive. At 250 it falls to -5,234.5 call-cost units at five. Both cases are illustrative. This gives finance a specific request for the missing inputs and prevents an unsupported savings claim.

**4:05–5:00 · Recommend a test.** Start with people who remain undecided after four attempts, have no prior campaign contact and can still be contacted. Assign each person once. Compare stopping with ongoing permitted practice. Measure 30-day subscription by assigned group and monitor workload, complaint rates and opt-outs. Estimate sample size using local eligibility and a business-approved loss margin. Require positive net benefit and evidence that any decline is within that margin. The current results justify feasibility work. Close by showing the offline dashboard and explaining that the native Power BI file was reopened and checked against the project data.

## STAR

- **Situation** · A simulated banking decision about repeat outreach with no event ledger.
- **Task** · Quantify historical workload and identify a defensible next step.
- **Action** · Preserve source values, reconcile outcomes across tools, compare five limits and vary economic assumptions.
- **Result** · The analysis identified 21,156 historical attempts above five, quantified exposure and specified a pilot. No business intervention occurred.

## Resume bullets

- Analyzed 45,211 bank marketing observations using Python, pandas and 30 MySQL queries, reconciling 124,956 contact attempts and 5,289 subscriptions across tools.
- Built a five-page Power BI dashboard with 17 DAX measures and 40 visuals. Used a disconnected Limits parameter table with SUMX and KEEPFILTERS to compare five contact limits, and built a dynamic Excel workbook with INDEX/MATCH and a PivotTable.
- Modeled 360 outreach scenarios in Python and identified 21,156 attempts above five per observation (16.93% of workload), with 253 exposed subscriptions. Recommended a pilot to measure the trade-off.

## LinkedIn project announcement

When should a bank stop following up about a term deposit?

I explored that question using 45,211 observations from the UCI Bank Marketing dataset. One finding stood out. Campaign records with six or more attempts accounted for 34.4% of attempts and just 4.8% of subscriptions.

Would fewer calls improve the result? An early yes can end outreach, so the historical pattern alone cannot answer that question.

I used Python and MySQL to check the numbers, then built Excel and Power BI dashboards to compare contact limits. Across 360 scenarios, I explored how the answer changes with call costs, the value of a subscription and the share of subscriptions that might be lost.

Under one set of assumptions, six attempts led overall and four led for people without previous campaign contact. For previously contacted records, every tested limit fell short of current practice. That difference is why I would measure eligibility and costs before recommending a trial.

What evidence would you want before changing a follow-up policy?

#DataAnalytics #PowerBI #SQL #Python #Excel

## End-to-end technical walkthrough

Operations needs a staffing estimate, finance needs a break-even test, and risk needs a pre-agreed limit on lost subscriptions. Agree on the observation, denominator and eligibility rule before writing code.

1. **Acquire and profile.** Pin the UCI full file by SHA-256. Preserve all 17 original fields and add a stable row ordinal. Check duplicates, unknowns, ranges, category domains and the relation between previous and pdays.
2. **Prepare in Python.** In pandas, (df.campaign - k).clip(lower=0) retains only positive differences. Groupby aggregates counts before dividing. Compare original fields and every recomputed derivative after a temporary CSV round trip, then replace the output. Treat current attempts and duration as retrospective information. A predictive alternative needs time-stamped pre-call features and out-of-time validation.
3. **Load and reconcile.** Calendar month joins many observations to one label. A primary key supports repeatable upserts. Check result counts and values independently with pandas. DENSE_RANK preserves equal response ranks. A secondary display key makes ties reproducible.
4. **Demonstrate Excel.** Dashboard B4 chooses 3-7. MATCH locates the scenario and INDEX returns the KPI. SUMIF totals attempts above k, then COUNTIF multiplied by k removes the permitted attempts on those rows. D7 changes from 36,916 at three to 13,737 at seven. Pivot Review filters its own cache. Cellular 6+ gives 180 subscriptions and reset gives 253.
5. **Explain the semantic model.** Power Query decompresses the embedded CSV, promotes headers, assigns types and checks key uniqueness. Campaign is the fact table. Limits is intentionally disconnected because a threshold is an inequality. SELECTEDVALUE defaults to five with no single selection. SUMX sums positive row excess. KEEPFILTERS intersects the threshold with the visible population. DIVIDE leaves an undefined rate blank. Scenario net is half the excess minus 25 times exposed wins. All five pages rendered in Desktop.
6. **Communicate.** Use the [business memo](../reports/Business_Insights.md) to show what would change the choice. At five, the assumed contribution breaks even at 167.24 call costs. If a randomized trial is infeasible, start with prospective logging and estimate uncertainty. A matched observational comparison would still risk unmeasured confounding.

### Data dictionary

| Fields | Meaning and cautions |
| --- | --- |
| age, job, marital, education | Demographics for description and fairness checks |
| default, balance, housing, loan | Credit default, average yearly balance in euros, housing and personal loan flags |
| contact, day, month, duration | Last channel, day of month, month label and final contact seconds |
| campaign, y | Current campaign attempt count including the last contact and term-deposit outcome |
| previous, pdays, poutcome | Earlier contact count, elapsed days (-1 for none), prior outcome |
| record_id, subscribed, month_num | Source ordinal, binary yes indicator, calendar sorting key |
| prior, history, loan_status | Contact flag, separate no-history label, combined loan flags |
| age_group, balance_group, frequency | Age and balance bands and 1-2, 3-5 or 6+ calls |
| excess_3 through excess_7 | Attempts above each candidate cap |

## Practice by phase

Phase|Exercise and check
---|---
0|Explain why locked versions and an import test answer different questions.
1|Derive response and workload ratios from three totals.
2|Locate the exact archive member and verify SHA-256.
3|Find the five unknowns with history in the cleaned CSV.
4|Show that the cleaned CSV retains 3,766 negative balances.
5|Trace five and six through frequency and excess.
6|Explain one within-channel comparison from the exploration notebook.
7|Demonstrate two loads with identical keys.
8|Recreate Q27 with LEAD and explain the final NULL.
9|Select limit three and show 36,916.
10|Explain which DAX denominator a slicer should change. Demonstrate HTML reset separately.
11|Compute the sign change in the finance grid.
12|Identify the test rejecting duplicate observations.
13|Trace one executive claim to a CSV and the original column.
14|Demonstrate local replay without using the audit folder.
15|Record the two-minute answer and check every claim against evidence.

## 65 questions for rehearsal

Questions 1–30 follow the [SQL queries](../sql/business_analysis.sql) in execution order. Cover the answer, reproduce the output and explain what could invalidate it. Questions 31–65 test the wider project.

## 1. What is the operating baseline?

Sum binary outcomes and average the flag for the row rate. 45,211 rows contain 124,956 attempts and 5,289 wins. Counting rows for contacts would understate the workload.

## 2. How much work per outcome?

Include unsuccessful attempts in the workload numerator. The mean is 2.76 attempts per record versus 23.63 per win. Dividing by only successful records after filtering would drop the cost of unsuccessful outreach.

## 3. Where is the attempt tail?

Exact counts show rare high loads hidden by averages. One observation reports 63 attempts. A high value is worth checking but deleting it would alter the tail being investigated.

## 4. What workload has no observed subscription?

Filtering negatives describes effort without proving waste. Rows with six or more attempts and no subscription account for 40,787 attempts. We cannot know which attempts could have been prevented.

## 5. How concentrated is workload?

Window denominator spans all bands. The 6+ group holds 42,931 attempts, or 34.36%. The denominator comes from all three grouped sums.

## 6. Which jobs contribute most wins?

Volume differs from propensity. Management contributes 1,301 wins from 9,458 observations. That is a count ranking and could change under a rate ranking.

## 7. How does education relate to response?

Keep unknown education as its own group. Tertiary education has a 15.01% rate. The unknown group also has outcomes, so silently omitting it would change the overall base.

## 8. What is age representation within bands?

Reset the population by frequency. Ages 30–44 represent 16,070 of 30,049 rows in the 1–2 band. Partitioning by age instead would answer the reverse question.

## 9. How much exposure has negative balance?

Retain annual negative averages and segment loan mix. Among negative balances, housing-only accounts for 1,984 observations and 111 wins. The personal-loan flag is false for this group.

## 10. Which balance bands differ from baseline?

Subtract overall rate in proportion units. The 1000+ group is about 3.69 percentage points above the overall rate. That is an absolute difference and says nothing about an individual's future behavior.

## 11. Which months have more rows than average?

Compare pooled monthly bases before interpreting rates. May has 13,766 rows and only 6.72% response. Compare its mix before reallocating activity.

## 12. How does previous contact change the decision?

Cross join each observation to five limits. Aggregate by prior flag and limit before pricing. LAG compares adjacent limits within a group. At four, no history gives +4,857.5 and prior gives -1,020. Calendar months pool different years and cannot support consecutive-month trends.

## 13. Where is channel missingness concentrated?

Count unknown channel labels by month. May has 7,975 unknown last channels. That concentration makes comparisons between months sensitive to recording practices.

## 14. How do channels rank within frequency?

Rank within comparable attempt bands with shared ties. Telephone ranks first in 6+ at about 6.84%, with only 468 rows. Cellular is close at 6.74% with 2,669 rows. Ranking does not prove superiority.

## 15. How often is final duration zero?

Investigate zero seconds without deleting them. All three zero-second rows are no outcomes. Retain them while investigating the logging convention.

## 16. How does prior outcome relate to response?

Separate no history from unrecorded outcome. Prior success has 978 wins in 1,511 observations. Unknown with history has only five, so its apparent 40% rate is unstable.

## 17. How often is prior outcome unknown despite contact?

A prior contact need not have a recorded outcome. There are five such records and two subscriptions. Replacing all unknown labels with no history would hide them.

## 18. Does elapsed time distinguish recontacts?

Remove sentinel from elapsed-time distribution. The 0–90 group shows 34.96% response, based on 718 records. Including −1 in this group would overwhelm it with people without previous contact.

## 19. Which previous outcomes carry repeat work?

Do not add previous to current workload. Prior failure has 9,708 current attempts. The prior mean of about 2.90 describes earlier campaigns separately.

## 20. How does prior success vary by channel?

Restrict the comparison to selected prior successes. Cellular contributes 1,385 of 1,511 prior-success rows. The unknown channel cohort has only 12 observations.

## 21. What share of wins comes from each band?

Use all wins as denominator. The 1–2 band contributes 3,962 of 5,289 wins, or 74.91%. The within-band response is a different calculation.

## 22. How do you calculate a true median in MySQL?

Sort by attempts and record ID. Average the values at integer positions (n+1) DIV 2 and (n+2) DIV 2. For an odd count both positions identify the same row. For [1,2,5,8] the result is 3.5. The source median is two.

## 23. How does yield vary with exact attempt count?

Exclude sparse groups explicitly for display. Thirteen attempts still has 133 rows. The display threshold is an explicit stability choice, and excluded observations remain in portfolio totals.

## 24. Which channels carry excess over five?

Divide within channel rather than across channels. Cellular has 12,145 excess contacts. Telephone has fewer excess contacts but a higher within-channel fraction, so volume and share suggest different priorities.

## 25. Which loan groups carry high frequency?

A boolean average measures prevalence. Personal-only shows 11.64% at six or more attempts. Use this as a descriptive mix check without excluding borrowers.

## 26. How do candidate limits compare?

Expand once per limit and aggregate separately. At five, 4,355 rows contain 253 wins and 21,156 excess attempts. Grouping by k prevents the fivefold expansion from inflating the totals.

## 27. What workload changes between neighboring limits?

Next-limit difference counts rows above current limit. At five the next-step drop is 4,355, one for each row above five. At seven there is no next scenario so the step is NULL.

## 28. Which months contribute excess above five?

One calendar match per row preserves volume. July contributes 6,242 excess attempts. A duplicated calendar key would multiply these counts, which the primary key prevents.

## 29. Which history bands expose wins at five?

Exposed wins cannot be called lost. No-history rows account for 219 exposed wins and 20,324 excess attempts. A pilot should report this group separately.

## 30. How does response compare across affected cohorts?

Nested populations prevent a causal comparison. Affected response falls from 7.35% above three to 4.89% above seven. Each new group is a subset of the previous one, so these are not trial arms.

## 31. Why choose this question?

A bank can count attempts, while the commercial value of the next call is unknown. The analysis narrows the decision to whether it is worth testing a change.

## 32. What is the observation unit?

One campaign record with an outcome and a count of attempts. The generated key tracks a row and cannot establish the number of unique people.

## 33. How did you establish authenticity?

Use the official UCI HTTPS archive, check both ZIP layers and compare the exact member digest to the pinned hash. A local hash alone only identifies bytes.

## 34. Why exclude the smaller file?

It samples the full population. Appending it could give some observations double weight and artificially change counts.

## 35. What does the license mean here?

The project credits the creators and repository, links CC BY 4.0 and describes the derived fields. Attribution travels with the shared report.

## 36. Why no imputation?

The input has explicit unknown labels without empty fields. Replacing them with common values would overstate knowledge and change comparisons.

## 37. How is the source protected?

The acquisition code reads named members in memory and writes originals exclusively. A conflicting CSV fails the run before analytical work continues.

## 38. Why use both pdays and previous?

The sentinel means no prior contact. Checking previous equals zero confirms that meaning independently of the outcome label.

## 39. What makes an outlier useful?

Repeated outreach is the business question. Removing high attempt counts merely because an IQR rule flags them would erase the operational issue.

## 40. How were feature boundaries checked?

Each processed record was compared to integer inequalities in tests. For example five stays in 3–5 and six starts 6+, while excess at five moves from zero to one.

## 41. Why store a binary flag?

Its sum counts wins and its average estimates response per row. Verify the yes/no domain first so an unexpected label cannot silently become zero.

## 42. Can duration identify strong prospects?

Its correlation with response is about 0.342 but it measures the last call. Using that value before contact would depend on unavailable future information.

## 43. Why use Spearman correlation?

It summarizes monotonic rank association and is less sensitive to extreme values than raw covariance. Many tied contact counts and selection still limit interpretation.

## 44. What do the error bounds represent?

The Wilson intervals describe sampling precision under independent binary observations. Unknown repeated individuals can make the nominal precision too optimistic.

## 45. Why compare inside channels?

Channel mix may explain pooled differences. Rates still fall within each recorded channel, though early stopping and unobserved eligibility remain.

## 46. Why avoid a month time series?

January and February are labels without a year. Pooling several campaigns cannot establish a continuous sequence or a forecast.

## 47. Why avoid predicting no for every record?

That would match 39,922 negatives while finding zero subscriptions. The objective is balancing attempts and response, so raw classification accuracy would distract from the decision.

## 48. What protects MySQL reruns?

A pinned source and unique ordinal allow keyed upserts. The loader checks view counts and totals before committing data. Schema DDL is a separate step.

## 49. Why a month dimension?

A unique month key preserves display order without fabricating a date. It also gives a testable many-to-one join with no claim of a customer relationship.

## 50. When is an index useful?

An attempt index can help selective tail queries. Full-table totals may still require a scan, so compare EXPLAIN plans before adding more.

## 51. How did you verify Excel?

Before repackaging, the workbook was recalculated in desktop Excel. Changing the limit from five to three returned 36,916 excess attempts. A cellular pivot filter returned 180 subscriptions for 6+.

## 52. Why does the pivot slicer leave the cards unchanged?

The slicer is connected to the pivot cache. The dashboard uses table formulas, which still see the full source. The sheet guide makes their scopes explicit.

## 53. How does MATCH work here?

VALUE converts the dropdown choice into a number. MATCH finds its exact position in the limit list, and INDEX retrieves the corresponding output.

## 54. Why use SUMX in DAX?

The positive part must be computed on each row before adding results. Subtracting five times total rows from all attempts would incorrectly offset short observations.

## 55. Why a disconnected limit table?

The choice supplies a scalar threshold. A relationship would risk filtering away short records and changing the denominator used for excess share.

## 56. How does KEEPFILTERS help?

It intersects the threshold with any existing contact-count filter. This preserves the selected audience when evaluating exposed outcomes.

## 57. What is actually verified in Power BI?

The PBIP project contains five pages and 40 visual definitions. Desktop loaded all five pages. Each slicer was tested and reset. All 17 measures matched Python across 20 contexts, and the saved PBIX reopened with the same results. The HTML report was tested separately.

## 58. What does 16.93% mean?

It is the positive excess above five divided by 124,956 attempts. It does not measure money, time saved or a causal reduction in calls.

## 59. How could a pilot go wrong?

A person entered into both arms could receive inconsistent treatment. Use a stable person ID, persist assignment and monitor crossover and opt-outs.

## 60. How would you decide whether to deploy?

Require response protection, lower workload, acceptable complaints and positive net value. A lower call count alone could mask unacceptable subscription losses.

## 61. How many people would you need?

Under illustrative 6% response, one-point absolute margin, one-sided 2.5% alpha and 80% power, the approximation gives 8,854 per arm. Re-estimate using eligible local data before recruitment.

## 62. What if subscription value increases?

With half the excess avoided and a quarter of exposed wins lost, moving from 100 to 250 call costs per win changes the sign of net value. The grid tests assumptions and makes no prediction.

## 63. How do you prevent discriminatory use?

Use demographic groups to check representation and guardrails. Do not turn historical response differences into automatic exclusions.

## 64. How did you verify the released analysis?

I compared source fields and derived values after the CSV round trip, ran the MySQL load twice and compared all 30 ordered result sets with Python. I checked Excel at all five limits and compared the reopened Power BI model with the same baseline. These checks validate the calculations. A policy effect still requires a trial.

## 65. What would improve this analysis most?

Collect event-level timestamps, eligibility, stable IDs, consent and contribution margins. Those fields would support a realistic experiment and distinguish effort from outcomes.
