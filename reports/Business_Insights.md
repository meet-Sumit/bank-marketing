# Should the bank cap follow-up calls?

Don't impose a call limit yet. The best limit depends on how many exposed subscriptions would be lost, which historical records cannot show. First log call-level outcomes, eligibility, and actual costs.

## Where the effort goes

The campaign recorded **5,289 subscriptions across 45,211 observations** (11.70%). The 124,956 attempts amount to 23.63 attempts per subscription across the whole campaign, including unsuccessful outreach.

| Attempts per observation | All attempts | Share of attempts | Subscriptions | Share of subscriptions |
| --- | ---: | ---: | ---: | ---: |
| 1-2 | 42,554 | 34.1% | 3,962 | 74.9% |
| 3-5 | 39,471 | 31.6% | 1,074 | 20.3% |
| 6+ | 42,931 | 34.4% | 253 | 4.8% |

The 6+ group used slightly more attempts than the 1-2 group. The same pattern of lower response at high frequency appears within cellular contacts, where 16.79% subscribed in the 1-2 group and 6.74% in the 6+ group. Harder cases may receive more calls, and an early subscription may end the campaign. Neither comparison establishes a causal effect. Shares are rounded independently.

## Compare possible limits

For each observation, subtract the proposed limit from the attempt count and keep positive differences. Sum those differences and divide by 124,956 to measure the share of workload above the limit.

| Limit | Observations above limit | Subscriptions in those observations | Attempts above limit | Share of workload |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 9,641 | 709 | 36,916 | 29.54% |
| 4 | 6,119 | 392 | 27,275 | 21.83% |
| **5** | **4,355** | **253** | **21,156** | **16.93%** |
| 6 | 3,064 | 161 | 16,801 | 13.45% |
| 7 | 2,329 | 114 | 13,737 | 10.99% |

For example, an observation with eight attempts contributes eight to the first table and three above a limit of five. A limit of four would bring another 6,119 attempts and 139 subscriptions into scope. Five serves as a reference. These nested groups cannot identify the best limit.

## Break-even loss

Assume the bank avoids 50% of calls above each limit and each subscription is worth 100 calls. The table shows the share of exposed subscriptions the bank could lose before lost value cancels out the savings.

| Call limit | 3 | 4 | 5 | 6 | 7 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Break-even loss | 26.0% | 34.8% | 41.8% | 52.2% | 60.3% |

These percentages measure loss tolerance. They do not rank the limits. Each limit exposes a different group of subscriptions, and the actual loss rate for each group is unknown.

## What is an extra permitted attempt worth?

Assume 50% of attempts above the cap could be removed, 25% of exposed subscriptions would be lost and each contributes 100 marginal call costs. Current practice has incremental net zero. All results below are in call-cost units except counts. Break-even equals avoided attempts divided by expected lost subscriptions. Higher contribution makes a pause less attractive.

| Cap | Avoided | Opportunity cost | Net | Change vs one tighter | Break-even | No previous contact net | Previous contact net |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 18,458.0 | 17,725 | 733.0 | - | 104.14 | 3,051.5 | -2,318.5 |
| 4 | 13,637.5 | 9,800 | 3,837.5 | +3,104.5 | 139.16 | 4,857.5 | -1,020.0 |
| 5 | 10,578.0 | 6,325 | 4,253.0 | +415.5 | 167.24 | 4,687.0 | -434.0 |
| 6 | 8,400.5 | 4,025 | 4,375.5 | +122.5 | 208.71 | 4,470.5 | -95.0 |
| 7 | 6,868.5 | 2,850 | 4,018.5 | -357.0 | 241.00 | 4,068.0 | -49.5 |

Moving from five to six gives up 2,177.5 assumed avoided call costs but reduces opportunity cost by 2,300. The resulting 122.5 advantage is fragile. With value 100, the two tie when the assumed loss fraction is 2,177.5 / 9,200 = 23.67%. At five, raising contribution to 250 changes net from +4,253 to -5,234.5. Call duration covers only the last contact. Neither marginal cost nor incremental losses are observed.

For the 36,954 rows without previous contact, four exposes 322 wins and 25,815 excess attempts. For the other 8,257, even seven loses 49.5 units. Separating the groups is useful for planning, but cannot establish the best policy. The five unknown outcomes with previous contact remain in the prior group.

### Sensitivity to the share of exposed subscriptions lost

Hold contribution at 100 and avoidance at 50%. Negative results favor unchanged practice. At zero loss there is no finite break-even contribution when avoided workload is positive.

| Cap | 0% | 10% | 25% | 50% | 75% | 100% |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 18,458.0 | 11,368.0 | 733.0 | -16,992.0 | -34,717.0 | -52,442.0 |
| 4 | 13,637.5 | 9,717.5 | 3,837.5 | -5,962.5 | -15,762.5 | -25,562.5 |
| 5 | 10,578.0 | 8,048.0 | 4,253.0 | -2,072.0 | -8,397.0 | -14,722.0 |
| 6 | 8,400.5 | 6,790.5 | 4,375.5 | 350.5 | -3,674.5 | -7,699.5 |
| 7 | 6,868.5 | 5,728.5 | 4,018.5 | 1,168.5 | -1,681.5 | -4,531.5 |

The [offline dashboard](dashboard.html) recalculates the comparison by channel and history. The notebook covers 360 combinations across three populations, five limits, two avoidance assumptions, six loss fractions and two values.

## Is a pilot feasible?

The pilot evaluates a four-call limit because it yielded the highest modeled net value (4,857.5 call-cost units) among records with no previous contact under baseline assumptions. First log eligibility at four unsuccessful calls without prior campaign contact. The 5,491 rows without previous contact above four are a scale reference only. There is no person identifier, consent ledger or enrollment period. Deduplicate with stable IDs, exclude opt-outs and completed decisions, and include only people eligible for another call. Keep the usual policy for the prior group pending stronger evidence.

Plan for any term deposit within 30 days. Let d equal the treatment rate minus the usual rate and m the largest acceptable absolute decline. For equal allocation, 80% power and one-sided 2.5% significance, approximate evaluable participants per arm by rounding up

    [p(1-p) + (p+d)(1-p-d)] * (1.960 + 0.842)^2 / (m+d)^2

The notebook uses unrounded normal quantiles. The approximation requires d above -m. Total enrollment allows 10% missing outcomes. At an illustrative 6% control rate, even a one-point margin accepts a relative decline of 16.7%. Risk owners must justify that tolerance independently of recruitment capacity.

| Margin in percentage points | Expected difference in points | Evaluable per arm | Total enrollment |
| ---: | ---: | ---: | ---: |
| 0.5 | 0 | 35,415 | 78,700 |
| 1.0 | -0.25 | 15,432 | 34,294 |
| 1.0 | 0 | 8,854 | 19,676 |
| 1.0 | +0.25 | 5,777 | 12,838 |
| 1.5 | 0 | 3,935 | 8,745 |

At 500 eligible enrollments per month, 19,676 would require 40 months plus follow-up. That rate is hypothetical. Check local volume, multi-wave feasibility, clustering and missingness with a statistician before launch. Do not widen the margin to make enrollment easier.

Randomize eligible people once, 1:1 within channel. Keep offers and inbound access unchanged. Compare a pause with permitted usual care by assignment and check per-protocol sensitivity. Pre-register a final analysis, monitor consent, complaints, opt-outs and subgroup disparities, and stop for consent failures. Expand only if the lower 95% confidence bound for the difference exceeds -m, workload falls, net value after implementation costs is positive and safeguards pass.

[SQL queries](../sql/business_analysis.sql) cover baseline (Q01-02), mix (Q05 and Q21), prior contact (Q12), channel (Q14) and limits (Q26-27). [Source and project overview](../README.md).
