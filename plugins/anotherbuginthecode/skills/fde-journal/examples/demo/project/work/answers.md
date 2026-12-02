# Answers: demo

*Fictional answers for the fde-journal demo. They answer the questions the interviewer usually asks, by topic rather than by number.*

## Scoping
The request was "automate invoices". In the discovery workshop I sat with three operators for two days and watched them work. Most of the time didn't go into typing headers: it went into checking totals and VAT against the line items, and chasing carriers when they didn't match. So the first thing we built extracted line items and totals for the top 20 carriers, which were 70% of the volume, and we left credit notes and scanned invoices out.

## What changed: the ERP integration
In week 9 we found that the ARGO ERP API could create supplier invoices but not line items: it was read-only for those. The vendor quoted four months for a fix. I proposed using the ERP's existing nightly CSV import over SFTP instead, which the IT manager already used for another supplier feed. We lost real-time posting, and gained a go-live date we could keep.

## What changed: human review
The proposal said "fully automated". In the first pilot week the model got totals wrong on about 1 invoice in 12, usually when a carrier put the VAT summary on a second page. A wrong total posted to the ERP costs more than a minute of review. I added a review screen: every invoice goes through it, low-confidence fields are highlighted, and the operator approves or corrects. The head of back office agreed after seeing three wrong totals in the pilot.

## What changed: one prompt became a chain
One prompt for everything mixed up line items and totals on long invoices. I split it into two calls: the first extracts line items from the tables, the second extracts totals and VAT, and code then checks that the line items add up to the total. A mismatch sends the invoice to review with the field flagged.

## Outcome and adoption
- All 12 operators used the review screen every day from November 2023.
- Time per invoice went from about 6 minutes to about 1.5 minutes, measured by the back office on two sample weeks before and after.
- Field-level accuracy on totals after the chain: about 97% on a 300-invoice golden set.
- Timeline: a two-week pilot with three operators at week 14, on a container I deployed by hand, with review only for flagged invoices. First production use, with the review screen for every invoice, at week 24 (late August) for the top 20 carriers. All carriers by week 30. The GitHub Actions pipeline replaced manual deploys in October.
- Disputes about totals with carriers dropped noticeably, but I don't have a number.

## Quality
We built a golden set of 300 invoices with corrected values from the review screen and ran it before every prompt change. The scoring ran in a notebook; the script in the repo only loads the set. One failure we found and fixed: on invoices with a second-page VAT summary, the model picked the subtotal as the total. The totals call now gets the last page's text explicitly, and the sum check catches the rest.

## Architecture check
- FastAPI API on AWS ECS Fargate: yes
- Textract for OCR: yes
- Postgres on RDS for invoices and review state: yes
- S3 for the PDFs: yes
- SFTP drop to the ERP: yes, nightly
- Shared mailbox polling: no, dropped. Operators upload in the review screen.
- Images in ECR, built by GitHub Actions: yes
- A queue between upload and OCR: no, the upload starts OCR in a background task
- Nightly export scheduler: an ECS scheduled task
- Review screen: in the same repo (FastAPI routes and templates), built by another engineer from my design
- LLM: the Anthropic API directly; the customer's data protection officer accepted it, since PDFs and data stay stored in the EU
- Month-end peak: no extra scaling needed

## My role
Until July I was the only engineer: I wrote the pipeline and the infrastructure, and in late May (week 11) I made the call on the CSV import. The second engineer in the proposal joined in August, together with a third. From August I led that team of three: I ran the weekly call with the head of back office, reviewed every PR and planned releases. Another engineer built the review screen from my design.

## Friction
The ERP API discovery in week 9 was the hardest moment: the IT manager initially insisted the API would be fixed in time. We agreed on the CSV route after a call with the vendor.

## Retro
I trusted the annex's description of the ERP API without testing it in week 1, and it cost us three weeks. I also underestimated how many carriers put totals on a separate page.

## If I rebuilt it today
I'd test every integration on day one with a real write call. I'd also make the golden set the gate for any prompt or model change from the first week, scored per field, and block a release when total accuracy drops by more than one point.

## After go-live
- The customer's IT took over operations in early 2024, with a support contract with our studio.
- Failed invoices showed up in the review queue with the error, and operators keyed them in by hand: a handful a week.
- The ERP import rejected the first nightly files because of decimal commas. IT told us the next morning, and two nights of imports were rerun.
