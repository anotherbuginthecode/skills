---
title: "Carrier invoice reader with operator review"
summary: "A review-first extraction tool for the back office of a mid-size European freight forwarder. It reads carrier invoices, checks that line items add up, and feeds the ERP through its nightly import. Twelve operators used it daily, and time per invoice fell from about 6 minutes to 1.5."
tags: ["Logistics", "Document AI", "Customer-facing delivery", "2023"]
role: "Developer and architect, then tech lead"
year: "2023"
team: "1 engineer, then 3"
customer: "Freight forwarder, about 400 employees, Europe"
stack:
  frontend: ["Review screen (FastAPI routes)"]
  backend: ["Python", "FastAPI"]
  ai: ["AWS Textract", "Claude (two-call prompt chain)"]
  data: ["Postgres on RDS", "S3"]
  infra: ["Docker", "AWS ECS Fargate", "GitHub Actions"]
metrics:
  - value: "6 → 1.5 min"
    label: "time per invoice"
  - value: "12"
    label: "operators using it daily"
  - value: "97%"
    label: "totals accuracy on a 300-invoice golden set"
  - value: "24 weeks"
    label: "kickoff to first production use"
---

## The cost was in the checking, not the typing

Twelve back-office operators typed carrier invoices into the ERP by hand: about 9,000 a month, from more than 150 carriers, each with its own layout. The request was "automate invoices", and the proposal promised full automation.

Two days next to the operators changed the picture. Typing headers was quick. The time went into checking totals and VAT against the line items, and into chasing carriers when they didn't match. The real job was making totals trustworthy, not removing keystrokes.

## Constraints: a closed ERP and 150 layouts

The plan looked simple on paper. Four things made it hard:
- **No write path for line items.** The ERP's API could create invoice headers but not their lines.
- **150 layouts.** Every carrier formats invoices differently, and some put the VAT summary on its own page.
- **Data residency.** Invoices had to stay in the EU, in the customer's own cloud account.
- **Month-end peaks.** Up to 800 invoices a day, with no extra staff.

## Scoping: top 20 carriers first

The first release covered line items and totals for the 20 largest carriers, about 70% of the volume. I chose that cut after the shadowing days. Credit notes and scanned invoices without a text layer stayed out, and so did contract checks against carrier rates.

## The model proposes, the operator decides

Every invoice passes through a person before it reaches the ERP. The pipeline does the reading and the arithmetic; the operator confirms.

```mermaid
flowchart TB
  subgraph People["People in the loop"]
    OP["Back-office operator<br/>uploads, reviews, approves"]
  end
  subgraph App["Application"]
    UI["Review screen"]
    API["API<br/>(FastAPI on ECS Fargate)"]
  end
  subgraph AI["Extraction pipeline"]
    OCR["OCR<br/>(AWS Textract)"]
    LINES["Line-items call<br/>(Claude)"]
    TOTALS["Totals and VAT call<br/>(Claude)"]
    SUM["Sum check<br/>(code)"]
  end
  subgraph Data["Data"]
    S3[("PDF storage<br/>(S3)")]
    DB[("Invoices and review state<br/>(Postgres on RDS)")]
  end
  subgraph Ext["Customer systems"]
    ERP["ERP nightly import"]
  end
  OP -->|"PDF invoices, corrections"| UI
  UI -->|"uploads, approvals"| API
  API -->|"PDFs"| S3
  API -->|"pages"| OCR
  OCR -->|"tables"| LINES
  OCR -->|"text, last page first"| TOTALS
  LINES -->|"line items"| SUM
  TOTALS -->|"net, VAT, total"| SUM
  SUM -->|"fields + flags"| DB
  DB -->|"approved invoices, nightly CSV over SFTP"| ERP
```
*Two model calls feed a deterministic check; nothing reaches the ERP without an approval.*

## An invoice moves through six states

Each invoice follows the same path:
1. **Received.** The operator uploads the PDF. *Moves when:* the file is stored.
2. **OCR done.** Textract returns text and tables. *Moves when:* both model calls return.
3. **Extracted.** Line items and totals are mapped and summed. *Moves when:* the sum check runs.
4. **In review.** The operator sees the fields, with mismatches and low-confidence values highlighted. *Moves when:* the operator approves or corrects.
5. **Approved.** Corrections are saved and feed the golden set. *Moves when:* the nightly export runs.
6. **Exported.** The invoice is in the ERP's import file.

Every other way out ends in **Failed**.

## Two calls and a sum, not one prompt

The first version used one prompt for the whole invoice. On long invoices it mixed up line items and totals. I split it into two calls, one for the line-item tables and one for totals and VAT, and added a plain code check that the lines add up to the net amount. A mismatch sends the invoice to review with the field flagged. The chain makes mistakes visible, and a wrong total in the ERP costs more than a minute of review.

## The ERP had no door for line items

In week 9 we found the ERP's API was read-only for line items, and the vendor quoted four months for a fix. The customer's IT manager first expected the fix to land in time. I proposed the ERP's existing nightly CSV import over SFTP, which IT already used for another supplier feed, and we agreed on it after a call with the vendor. We gave up real-time posting and kept the go-live date.

The pilot changed the other half of the plan. The model got totals wrong on about 1 invoice in 12, so I added the review step for every invoice. The head of back office agreed after seeing three wrong totals in a week.

## What I owned

### Discovery and scope
I ran the shadowing days with the operators and set the first-release scope: top 20 carriers, line items and totals.

### Extraction pipeline
I built the OCR step, the two-call chain and the sum check, and kept prompt changes behind the golden set.

### Integration route
I made the call to switch to the nightly CSV import and agreed it with the customer's IT and the ERP vendor.

### Infrastructure and delivery
I set up the containers, the ECS Fargate service, Postgres and the CI pipeline.

### Leading the team
From August I led a team of three: I designed the review screen another engineer built, reviewed every PR and ran the weekly call with the back office.

## A 300-invoice golden set gated every prompt change

Corrections from the review screen built a golden set of 300 invoices, and a script scored field-level accuracy on it before every prompt change. Totals reached about 97%. One failure it caught: on invoices with the VAT summary on a separate last page, the model picked the subtotal as the total. The totals call now gets the last page first, and the sum check catches what slips through.

## Twelve operators, every day

All 12 operators used the review screen daily from November 2023. Time per invoice went from about 6 minutes to about 1.5, measured by the back office on two sample weeks before and after. A pilot with three operators ran at week 14; the top 20 carriers went live with the review screen at week 24, and all carriers by week 30. Disputes with carriers over totals dropped too, though nobody measured by how much.

## Retro

I trusted the annex's description of the ERP API without testing a real write in week 1, and it cost three weeks. I also underestimated how many carriers print totals on a separate page.

## If I rebuilt it today

Today I would test every integration with a real write call on day one. I would also make the golden set the release gate from the first week, scored per field, and block any prompt or model change that drops totals accuracy by more than one point.
