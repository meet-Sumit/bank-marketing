# Should the bank pause outreach after five attempts?

**Recommendation for campaign operations**  
Keep current practice while preparing a controlled pilot. A five-attempt threshold identifies substantial workload, but the data cannot tell us which calls were decisive.

## Where the effort goes

The campaign recorded **5,289 subscriptions across 45,211 observations** (11.70%). The 124,956 attempts amount to 23.63 attempts per subscription across the whole campaign, including unsuccessful outreach.

| Attempts per observation | All attempts | Share of attempts | Subscriptions | Share of subscriptions |
| --- | ---: | ---: | ---: | ---: |
| 1–2 | 42,554 | 34.1% | 3,962 | 74.9% |
| 3–5 | 39,471 | 31.6% | 1,074 | 20.3% |
| 6+ | 42,931 | 34.4% | 253 | 4.8% |

The 6+ group used slightly more attempts than the 1–2 group. The same pattern of lower response at high frequency appears within cellular contacts, where 16.79% subscribed in the 1–2 group and 6.74% in the 6+ group. Harder cases may receive more calls, and an early subscription may end the campaign. Neither comparison establishes a causal effect. Shares are rounded independently.

## Compare possible limits

For each observation, subtract the proposed limit from the attempt count and keep positive differences. Sum those differences and divide by 124,956 to measure the share of workload above the limit.

| Limit | Observations above limit | Subscriptions in those observations | Attempts above limit | Share of workload |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 9,641 | 709 | 36,916 | 29.54% |
| 4 | 6,119 | 392 | 27,275 | 21.83% |
| **5** | **4,355** | **253** | **21,156** | **16.93%** |
| 6 | 3,064 | 161 | 16,801 | 13.45% |
| 7 | 2,329 | 114 | 13,737 | 10.99% |

For example, an observation with eight attempts contributes eight to the first table and three above a limit of five. A limit of four would bring another 6,119 attempts and 139 subscriptions into scope. Five offers a middle case for testing. These nested groups cannot identify the best limit.

## What would make the pilot worthwhile?

Suppose half the 21,156 excess attempts could be avoided and 25% of the 253 exposed subscriptions would be lost. At a contribution of 100 call costs per subscription, the illustrative net is 10,578 − 63.25 × 100 = **+4,253 call-cost units**. At 250, it falls to **−5,234.5**. The source supplies neither margins nor incremental losses. Obtain local cost, handling time and implementation expense before budgeting.

1. **Operations** should record stable person IDs, timestamps, consent and eligibility. Enroll once after five unsuccessful attempts only if another call is permitted. Exclude opt-outs and completed decisions.
2. **Analytics** should randomly assign eligible people 1:1 within channel and prior-history groups to pause outbound follow-up or continue usual practice. Keep offers and inbound access unchanged.
3. **Risk and finance** should agree on an acceptable response decline, sample size, safety thresholds and cost assumptions before launch. Compare 30-day subscription by assigned group with a 95% confidence interval. Track attempts, complaints, opt-outs, missing outcomes and disparities. Stop for consent failures.
4. **Decision** — expand only if the lower confidence bound for the response difference clears the agreed negative margin, workload declines, net benefit is positive and safety checks pass.

[SQL evidence](../sql/business_analysis.sql) covers baseline and intensity (Q01–02), workload and outcome mix (Q05 and Q21), channel comparisons (Q14) and alternatives (Q26–27). See the [project overview](../README.md) for the UCI source and definitions.
