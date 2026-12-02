# 2026-11-30 - A flaky total, a fast cache, and a rate that changes by the hour

**TL;DR:** A test that failed one run in five on CI came from summing floats in a
set's random order; totals are now Decimal and 50 of 50 runs pass. A rates cache
cut the March export from 41 s to 12.4 s but gave every invoice of a day the
same rate, so it was reverted until finance says which timestamp counts.

## What I was after

- Why `test_invoice_totals` failed on CI and never locally.
- A faster invoice export, by caching exchange rates.

## What I got

- Totals computed with `Decimal`, rounded half-up to cents
  (`src/invoice/totals.py`, `tests/test_totals.py`). Commit: "Use Decimal for
  invoice totals".
- No cache: it was reverted. An open question for the finance team instead.

## What I learned

- Line items built from a set change order between runs, and float addition
  is not associative: the same items summed in a different order gave
  `100.00` or `99.99999999999999`. Locally the hash seed happened to be stable,
  which hid it.
- Running the suspect test 50 times in a loop turned "flaky" into a number
  (9 of 50 failed) in two minutes.

## Dead ends and friction

- The rates cache was keyed on currency and date. Rates are intraday, so two
  invoices issued at 09:00 and 17:00 got the same rate. The 3x speed-up was
  real; the result was wrong.

## How I worked with AI

- The AI found the float-ordering cause on its own once it could reproduce the
  failure. The rounding rule (half-up to cents) came from me.
- The cache bug was caught by me reading the output, not by a test. The AI
  agreed immediately and proposed reverting rather than patching the key.

## Content ideas

### A flaky test that was really float addition in random order
- What I want to say: "Flaky" often means "order-dependent", and floats make
  order matter. Loop the test before guessing.
- Why it matters to the reader: they stop retrying flaky tests and start
  counting failures, which points at the cause.
- Facts and data from today: 9 of 50 runs failed before the fix, 50 of 50
  passed after (session `8f1c2a90-demo-0001`).
- Material: the two totals, `100.00` vs `99.99999999999999`.
- What's missing: Nothing.
- Can it be public: Yes. Use a generic invoice example, not the real code.

### Other ideas
- A cache that made the export 3x faster and every invoice wrong.

## Retro questions

1. What broke? The totals test on CI, and the rates cache for intraday rates.
2. What did I decide, and why? Decimal with half-up rounding, because the
   accounting team asked for it.
3. What did I explain or ask more than once? -
4. Which number surprised me? 41 s to 12.4 s for the export, for a cache that
   had to go.
5. What would I tell myself a month ago? Ask finance which rate timestamp is
   the legal one before touching rates code.

## Threads to explore

- Which timestamp defines an invoice's exchange rate, legally?
- Would a cache keyed on the hour be correct if the rates API guaranteed
  hourly rates?

## Sessions

- 09:10-09:44 Fix flaky invoice total test - invoice-api - `8f1c2a90-demo-0001`
- 14:02-14:28 Cache exchange rates - invoice-api - `8f1c2a90-demo-0002`
