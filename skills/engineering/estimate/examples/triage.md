# Can we cut monthly triage time by 40% by month six?

**Pilot before rollout.** The base case saves 72 hours a month, 8 short of the target. At the assumed quality and handling times, 800 of the 960 eligible requests must use the new flow each month. The base case expects 720.

This example uses [synthetic inputs](triage.json). Volumes, prices, uptake, staffing and delivery ranges are illustrative.

## Current and proposed work

- **Today** — 1,200 requests × 10 minutes = 200 hours a month. Saving 40% leaves a budget of 120 hours, or 6 minutes per request across the whole queue.
- **New flow** — 80% of requests qualify. Of those, 75% switch. A successful attempt takes 3 minutes including review. One in ten attempts requires 13 minutes including manual fallback. The weighted mean is 4 minutes.
- **Month six** — 720 attempts × 4 minutes plus 480 unchanged requests × 10 minutes = 128 hours. The team frees 72 hours, equivalent to 0.48 FTE at 150 productive hours per month.

## Adoption sensitivity

Assume one month to prepare the pilot. In month two, pilot the change on half of the queue, then roll it out to the other half if the trial succeeds. Change only adoption among eligible requests. These are conditional scenarios.

| Adoption | Month six hours saved | Six-month hours saved | Six-month net cash | Cash ROI | Payback |
| --- | ---: | ---: | ---: | ---: | ---: |
| 60% | 57.6 | 259.2 | EUR 184.80 | 10.5% | Month 6 |
| 75% | 72.0 | 324.0 | EUR 606.00 | 33.2% | Month 5 |
| 90% | 86.4 | 388.8 | EUR 1,027.20 | 54.4% | Month 4 |

In the base case, 324 hours × EUR 30/hour values capacity at EUR 9,720. Assume a quarter replaces paid overtime. That avoids EUR 2,430. Deduct EUR 324 in usage charges, EUR 500 in subscriptions and EUR 1,000 in setup. If payroll stays fixed and overtime spending is unchanged, six-month net cash falls to **−EUR 1,824**.

## Delivery estimate

Assume an existing triage tool, one supported integration and a vendor charging EUR 200 per person-day. The pilot measures handling time and errors. Rollout reuses that work and depends on a successful pilot. Access delays and procurement remain outside the effort estimate.

| Work | Optimistic / likely / pessimistic days | Expected days | Expected cost |
| --- | --- | ---: | ---: |
| Instrument and test the pilot | 1 / 2 / 3 | 2 | EUR 400 |
| Integrate, validate and roll out | 2 / 3 / 4 | 3 | EUR 600 |
| Total | 3 / 5 / 7 | 5 | EUR 1,000 |

The cash projection includes the expected setup cost once. The range is EUR 600–1,400. With unchanged launch timing, the high estimate reduces net cash to EUR 206. Confirm vendor availability before relying on a month-two launch.

## Pilot decision

For one representative month, compare similar queues with and without the change. Track eligible and attempted cases, all human minutes including fallback, routing errors and paid overtime. Check the mix against the baseline. Stop if routing quality deteriorates.

Proceed to rollout only if results support at least 80 monthly hours saved with unchanged or better quality and the cash case remains positive. At 75% adoption, even cutting exceptions from 10% to 5% saves only 78 hours. Test whether more operators can use the flow before spending more to reduce exceptions.
