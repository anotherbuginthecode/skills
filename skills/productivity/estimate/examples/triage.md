# Can we cut monthly triage time by 40% by month six?

**Pilot before rollout.** The base case saves 72 hours a month, 8 short of the target. At the assumed quality and handling times, 800 of the 960 eligible requests must use the new flow each month. The base case expects 720.

This example uses [synthetic inputs](triage.json). Treat the current workload as reported, the 40% goal as a target, all future drivers and prices as assumptions with low confidence, and the outputs as derived. No pilot measurements are available.

## Current and proposed work

- **Today** — 1,200 requests × 10 minutes = 200 hours a month. Saving 40% leaves a budget of 120 hours, or 6 minutes per request across the whole queue.
- **New flow** — 960 of 1,200 requests qualify. Of those, 75% switch. A successful attempt takes 3 minutes including review. One in ten attempts requires 13 minutes including manual fallback. The weighted mean is 4 minutes. The 648 successes represent 54% of all requests.
- **Month six** — 720 attempts × 4 minutes plus 480 unchanged requests × 10 minutes = 128 hours. The team frees 72 hours, equivalent to 0.48 FTE at 150 productive hours per month.

## Adoption sensitivity

Assume one month to prepare the pilot. In month two, pilot the change on half of the queue, then roll it out to the other half if the trial succeeds. Change only adoption among eligible requests. These are conditional scenarios.

| Adoption | Month six hours saved | Six-month hours saved | Six-month net cash | Cash ROI | Payback |
| --- | ---: | ---: | ---: | ---: | ---: |
| 60% | 57.6 | 259.2 | EUR 184.80 | 10.5% | Month 6 |
| 75% | 72.0 | 324.0 | EUR 606.00 | 33.2% | Month 5 |
| 90% | 86.4 | 388.8 | EUR 1,027.20 | 54.4% | Month 4 |

In the base case, 324 hours × EUR 30/hour values capacity at EUR 9,720. Assume a quarter replaces paid overtime. That avoids EUR 2,430. Deduct EUR 324 in usage charges, EUR 500 in subscriptions and EUR 1,000 in setup. If payroll stays fixed and overtime spending is unchanged, six-month net cash falls to **−EUR 1,824**.

### What would change the decision?

Extending month six unchanged through month twelve gives 756 hours saved in year one. EUR 5,670 in avoided overtime less EUR 2,856 of costs yields EUR 2,814 net and 98.5% ROI. At 75% adoption, recovering those costs requires at least 4,553 successes in 7,560 attempts, about 60.2%.

Holding success at 90% instead, cost recovery requires 53.42% adoption over six months or 32.05% over twelve. Meeting the monthly time target is harder. It requires adoption by 83⅓% of eligible cases.

The three largest cash effects in these one-at-a-time checks are the fraction of time replacing paid overtime (0–50% gives −EUR 1,824 to EUR 3,036 over six months), adoption (60–90% gives EUR 185–1,027) and eligibility (70–90% gives EUR 343–869). Check payroll records and the classification of excluded cases before relying on these ranges.

## Delivery estimate

Assume an existing triage tool, one supported integration and a vendor charging EUR 200 per person-day. The pilot measures handling time and errors. Rollout reuses that work and depends on a successful pilot. Access delays and procurement remain outside the effort estimate.

| Work | Optimistic / likely / pessimistic days | Expected days | Expected cost |
| --- | --- | ---: | ---: |
| Instrument and test the pilot | 1 / 2 / 3 | 2 | EUR 400 |
| Integrate, validate and roll out | 2 / 3 / 4 | 3 | EUR 600 |
| Total | 3 / 5 / 7 | 5 | EUR 1,000 |

The cash projection includes the expected setup cost once. The range is EUR 600–1,400. With unchanged launch timing, the high estimate reduces net cash to EUR 206. Confirm vendor availability before relying on a month-two launch.

## Pilot decision

First replay historical requests with reviewed answers and include rare critical misroutes. Next run in shadow mode to measure coverage, latency and cost without influencing operators. Then compare matched assisted and manual queues for one representative month, including fallback work.

| Measure | Baseline | Proposed check |
| --- | --- | --- |
| Minutes per incoming request | 10 | At most 6 from operator time logs |
| Adoption among eligible requests | New process | At least 800 of 960 if success and handling times hold |
| Critical misroutes | Measure before launch | Stop on any critical error |
| Paid overtime | Check payroll | Verify avoided spend supports positive net cash |

Proceed to rollout only if results support at least 80 monthly hours saved with unchanged or better quality and the cash case remains positive. At 75% adoption, even cutting exceptions from 10% to 5% saves only 78 hours. Test whether more operators can use the flow before spending more to reduce exceptions.
