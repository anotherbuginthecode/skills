# Claude Code sessions digest - 2026-11-30

Sessions: 2 | Projects: ~/code/invoice-api

## Session 8f1c2a90-demo-0001 - Fix flaky invoice total test
- Time: 09:10 -> 09:44
- Folder: ~/code/invoice-api (branch: main)
- Tool calls: 6
- Files changed: src/invoice/totals.py, tests/test_totals.py
- Commits: Use Decimal for invoice totals

### Conversation

**[09:10] USER:** test_invoice_totals fails about one run in five on CI and never locally. Find out why.
**[09:10] CLAUDE:** I'll read the test and the totals module, then run the test in a loop.
  - tool: Read src/invoice/totals.py
  - tool: Bash: Run the totals test 50 times
**[09:12] CLAUDE:** 9 of 50 runs failed. The test builds line items from a set, so their order changes between runs, and summing floats in a different order gives 100.00 or 99.99999999999999. Locally the hash seed happens to be stable. Switching the totals to Decimal fixes the order dependence.

**[09:20] USER:** Ok, use Decimal and round half-up to cents, like the accounting team asked.
  - tool: Edit src/invoice/totals.py
  - tool: Edit tests/test_totals.py
  - tool: Bash: Run the totals test 50 times
**[09:44] CLAUDE:** 50 of 50 runs pass. Totals are Decimal end to end and round half-up to cents.
  - tool: Bash: Commit the fix

## Session 8f1c2a90-demo-0002 - Cache exchange rates
- Time: 14:02 -> 14:28
- Folder: ~/code/invoice-api (branch: main)
- Tool calls: 3
- Files changed: src/invoice/rates.py

### Conversation

**[14:02] USER:** The invoice export calls the rates API once per line. Cache the rates so the export of the March batch gets faster.
**[14:02] CLAUDE:** I'll add an LRU cache keyed on currency and date around get_rate.
  - tool: Edit src/invoice/rates.py
  - tool: Bash: Time the March export
**[14:06] CLAUDE:** The export went from 41 s to 12.4 s.

**[14:15] USER:** Wait, two invoices now show the same rate but were issued at 09:00 and 17:00. Rates are intraday.
**[14:16] CLAUDE:** Right: the cache key drops the time, so every invoice on a day gets the first rate of that day. Keying on the hour would keep most of the gain, but the rates API has no hourly guarantee. I'll revert the cache and leave a note in the issue instead.
  - tool: Bash: Revert the cache

**[14:28] USER:** Agreed. Let's ask the finance team which timestamp is the legal one first.

