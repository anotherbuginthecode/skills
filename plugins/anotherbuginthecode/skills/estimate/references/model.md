# Savings model

Translate the user's inputs yourself. Send one JSON object per scenario to `python3 <skill-dir>/scripts/estimate.py` on stdin. The calculator uses the standard library and returns JSON. Use anonymized activity names. Show the user the decision and arithmetic, keeping machine input optional.

## Current drivers only

Use `--baseline` for one period with matching volumes and target. Count distinct cases once. Each activity's volume counts executions, including repeat visits. Count rework in minutes or volume only once.

```json
{
  "cases": 1200,
  "activities": [{"name": "Triage", "volume": 1200, "minutes": 10}],
  "target": {"unit": "hours", "fraction": 0.4}
}
```

This requires saving 80 of 200 hours, or 4 minutes per case, leaving 6 minutes on average. For a cash target include `currency` and each row's `hourly_cost` and `before_fee`. Use `amount` for absolute targets. If known, supply each row's `eligible` fraction. The upper bound removes all eligible work at zero cost and treats missing eligibility as 100% for this bound only. A target below it still needs evidence.

## Forecast

Use the [synthetic example](../examples/triage.json) as a schema. All shares run from 0 to 1. Repeat runs for alternative assumptions. Add `--monthly` for the time series. A scalar volume, ramp, operating day count or monthly charge repeats for all months. Arrays must match `months` exactly. Supply `operating_days` for daily thresholds.

- Hold demand and case mix constant between alternatives within each month. Vary volumes across months for seasonality or growth. Include unaffected activities with zero eligibility. Use comparable groups when complex cases behave differently.
- `volume × minutes / 60` gives baseline labor hours. Use hands-on time including ordinary rework. `volume × eligible × adoption × ramp` gives attempted transitions. Adoption is the eventual share of eligible work. Use zero ramp before launch.
- `success_minutes` includes remaining reviews and controls. `exception_minutes` includes the entire failed attempt, fallback and rework. It is required for a positive `exception_rate` among attempts. Subtract the probability-weighted time from current minutes and multiply by attempts, then divide by 60. Unattempted cases retain their current time.
- `fte_hours` is productive hours per full-time equivalent per month. Report average capacity freed over the horizon. `hourly_cost` values saved time. Both are optional. Avoid equating capacity to headcount reduction.

### Cash and effort

Omit `finance` and cash-only activity fields when spend effects are unknown. A time forecast still works. Only use zero for an evidenced zero.

- Baseline spend covers current labor at `hourly_cost` plus `before_fee` per execution. Check against actual spend. `cash_share` is the documented fraction of labor value that changes paid spend, e.g. reduced overtime. Use 0 for fixed payroll. The linear model assumes symmetric effects for extra work. Validate this for losses.
- Variable cash change equals `saved hours × hourly_cost × cash_share + attempts × (before_fee − after_fee)`. Fees are expected nonlabor costs per execution, including retries. Keep subscriptions, support and other new fixed costs in `finance.monthly`. Deduct `finance.one_off` at inception once. Keep the time value separate.
- Optional `work` and `quote` follow [three-point estimation](effort.md). Run `--effort` with these fields and `currency` alone for independent pricing. The cost total requires all rates. Include applicable incremental cash in `one_off` yourself.
- Simple cash ROI equals cumulative net cash divided by incremental costs (one-off, recurring, increases in fees and cash labor). Payback is the first month-end with costs recovered through the horizon. A null result means no investment or no recovery within that window. Avoid extrapolating beyond the evidence.

### Break-even

Run 12 months from investment for first-year ROI. For a separate capacity-value scenario, set `cash_share` to 1 and label every monetary result **theoretical**. Use measured or justified spend changes for the cash case. Simple payback at the final operating rate is `one_off / positive final monthly net`. Report ramp-adjusted recovery separately.

For level monthly costs the gross monthly hurdle is `recurring + one_off / months`. For each activity the calculator holds other rows, volume, adoption, attempt fees and ramp fixed. One more success replaces a fallback. Its incremental value is `(exception_minutes − success_minutes) × hourly_cost × cash_share / 60`. Subtract horizon net divided by this value from projected successes to find the required successes, floored at zero. Supply full fallback time even at assumed perfect success to enable this test.

Report the continuous share of attempts and the whole successes required over the horizon. For a uniform daily quota round up across operating days of months with attempts. `daily_rate` compares the quota to average daily attempts. `daily_reachable` checks the quota against each active month's capacity. Flag impossible quotas even if the horizon target is achievable. A null threshold signals no attempts, an unknown fallback or no positive marginal gain. Check quality independently.

Separately, `break_even_adoption` divides fixed costs including setup by the net variable benefit at full adoption under the same ramp. This holds success and fallback rates fixed. A null value means no positive variable benefit. Compare the required adoption for this cost recovery with the adoption needed for the savings target.

### Target and sensitivity

Set `target.period` to `total` for cumulative savings including setup or `last_month` for the final month's operating savings. Choose `hours` or `cash` and either `amount` or `fraction` of the same-period baseline. Convert FTE and annualized targets to the correct period explicitly.

A positive shortfall is a miss. Required adoption equals (goal + applicable fixed costs) divided by variable savings at full adoption under the same ramp. A nonpositive denominator or requirement above 100% makes the positive target unreachable under those assumptions. Compare the threshold to realistic uptake. For capped savings, tiered fees or a changing case mix, model the actual schedule separately and show the arithmetic.

For a complete example see the [triage report](../examples/triage.md). Reproduce it from the skill folder with `python3 scripts/estimate.py --monthly < examples/triage.json`. Change only `adoption` to 0.6 or 0.9 for the two alternatives.
