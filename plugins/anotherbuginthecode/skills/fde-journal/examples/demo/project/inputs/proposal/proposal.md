# Project Lanterna: proposal for Vellmora Logistica S.r.l.

*Fictional document for the fde-journal demo.*

## Slide 1: The customer
Vellmora Logistica is a freight forwarder with about 400 employees and offices in northern Italy and southern Germany. Its back office handles carrier invoices for road and sea shipments.

## Slide 2: The problem
Twelve back-office operators type carrier invoices into ARGO ERP by hand. They process around 9,000 invoices a month, from more than 150 carriers, each with its own layout. Typing errors on totals and VAT cause disputes with carriers and late payments. Giulia Ferrandi, Head of Back Office, sponsors the project.

## Slide 3: Why now
The company is adding two new sea routes next year, and the back office expects 30% more invoices with no new hires.

## Slide 4: Goals and KPIs
- Fully automated extraction of header fields, line items and totals
- 90% extraction accuracy at field level
- Invoices posted directly to ARGO ERP through its API, with no manual step
- Processing time per invoice from 6 minutes to under 1 minute

## Slide 5: Scope
- In scope: PDF invoices from carriers, header fields, line items, totals, VAT
- Out of scope: paper invoices, credit notes, carrier contract checks

## Slide 6: Approach
- Two-week discovery with the back office (one workshop, document sampling)
- Build in four phases over six months, then go live with all carriers at once
- Team: two engineers from the studio

## Slide 7: Commercials
Fixed price, paid per phase.
