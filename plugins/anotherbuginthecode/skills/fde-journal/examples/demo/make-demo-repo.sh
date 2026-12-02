#!/usr/bin/env bash
# make-demo-repo.sh: build the fictional demo repository with a scripted git history.
# Usage: make-demo-repo.sh <target-folder>
#
# Creates <target-folder> (it must not exist or must be empty), writes a small
# fictional invoice-extraction app and commits it in stages with fixed authors and
# dates, so the repo-analyst has a history to read. Text only, no network.
set -euo pipefail
[[ $# -eq 1 ]] || { echo "usage: $0 <target-folder>" >&2; exit 2; }
target="$1"
if [[ -e "$target" ]] && [[ -n "$(ls -A "$target" 2>/dev/null)" ]]; then
  echo "FAIL  $target already exists and is not empty" >&2; exit 1
fi
mkdir -p "$target"
cd "$target"

g() { git -c commit.gpgsign=false -c core.hooksPath=/dev/null "$@"; }
g init -q
g symbolic-ref HEAD refs/heads/main

JANE=("Jane Doe" "jane.doe@studio.example")
SAM=("Sam Lee" "sam.lee@studio.example")
PRIYA=("Priya Nair" "priya.nair@studio.example")

# commit <date> <name> <email> <message>
commit() {
  g add -A
  GIT_AUTHOR_DATE="$1T10:00:00+0100" GIT_COMMITTER_DATE="$1T10:00:00+0100" \
  GIT_AUTHOR_NAME="$2" GIT_AUTHOR_EMAIL="$3" GIT_COMMITTER_NAME="$2" GIT_COMMITTER_EMAIL="$3" \
    g commit -q -m "$4"
}
# merge <date> <branch> (merged by Jane, the demo author)
merge() {
  GIT_AUTHOR_DATE="$1T17:00:00+0100" GIT_COMMITTER_DATE="$1T17:00:00+0100" \
  GIT_AUTHOR_NAME="${JANE[0]}" GIT_AUTHOR_EMAIL="${JANE[1]}" \
  GIT_COMMITTER_NAME="${JANE[0]}" GIT_COMMITTER_EMAIL="${JANE[1]}" \
    g merge -q --no-ff -m "Merge branch '$2'" "$2"
}

mkdir -p app
cat > README.md <<'EOF'
# freight-reader
Extracts carrier invoices into structured data for the back office.
EOF
cat > requirements.txt <<'EOF'
fastapi
uvicorn
boto3
psycopg[binary]
anthropic
EOF
cat > app/main.py <<'EOF'
from fastapi import FastAPI, UploadFile

app = FastAPI()

@app.post("/invoices")
async def upload(file: UploadFile):
    # store the PDF and queue it for OCR
    return {"status": "RECEIVED"}
EOF
commit 2023-03-14 "${JANE[@]}" "Initial FastAPI skeleton and upload endpoint"

cat > app/config.py <<'EOF'
import os
S3_BUCKET = os.environ.get("S3_BUCKET", "vl-invoices-prod")
DATABASE_URL = os.environ["DATABASE_URL"]
AWS_REGION = os.environ.get("AWS_REGION", "eu-south-1")
EOF
cat > app/ocr.py <<'EOF'
import boto3
from .config import AWS_REGION

textract = boto3.client("textract", region_name=AWS_REGION)

def analyze(pdf_bytes):
    """Return pages with text and tables from Textract."""
    return textract.analyze_document(Document={"Bytes": pdf_bytes}, FeatureTypes=["TABLES"])
EOF
cat > Dockerfile <<'EOF'
FROM python:3.11-slim
COPY . /srv
RUN pip install -r /srv/requirements.txt
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]
EOF
commit 2023-03-28 "${JANE[@]}" "Add Textract OCR client, config and Dockerfile"

cat > app/status.py <<'EOF'
import enum

class InvoiceStatus(str, enum.Enum):
    RECEIVED = "RECEIVED"
    OCR_DONE = "OCR_DONE"
    EXTRACTED = "EXTRACTED"
    POSTED = "POSTED"
    FAILED = "FAILED"
EOF
cat > app/extract.py <<'EOF'
import anthropic

client = anthropic.Anthropic()

PROMPT = "Map this invoice text to JSON with header, line_items, totals and vat."

def extract(ocr_pages):
    # one call for the whole invoice
    return client.messages.create(model="claude-model", max_tokens=4000,
                                  messages=[{"role": "user", "content": PROMPT + str(ocr_pages)}])
EOF
commit 2023-04-18 "${JANE[@]}" "Single prompt extraction to the invoice schema"

cat > app/erp_api.py <<'EOF'
# Connector to the customer's ERP REST API (argo-prod).
def post_invoice(invoice):
    raise NotImplementedError("line items endpoint pending")
EOF
commit 2023-05-09 "${JANE[@]}" "Add ERP API connector"

g rm -q app/erp_api.py
cat > app/erp_export.py <<'EOF'
# The ERP API can create invoice headers but not line items (read-only there).
# Workaround: write a nightly CSV in the ERP's import format and drop it over SFTP,
# the same channel IT already uses for another supplier feed.
import csv

def export_nightly(invoices, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, delimiter=";")
        for inv in invoices:
            for line in inv["line_items"]:
                w.writerow([inv["number"], line["description"], line["amount"]])
EOF
cat > app/status.py <<'EOF'
import enum

class InvoiceStatus(str, enum.Enum):
    RECEIVED = "RECEIVED"
    OCR_DONE = "OCR_DONE"
    EXTRACTED = "EXTRACTED"
    EXPORTED = "EXPORTED"      # written to the nightly CSV for the ERP import
    FAILED = "FAILED"
EOF
commit 2023-05-30 "${JANE[@]}" "Drop ERP API connector, export a nightly CSV over SFTP instead"

cat > app/extract.py <<'EOF'
import anthropic

client = anthropic.Anthropic()

LINES_PROMPT = "Extract the line items from these tables as JSON."
TOTALS_PROMPT = "Extract total, net amount and VAT from this text as JSON."

def extract(ocr_pages):
    # two calls: line items from the tables, then totals and VAT
    lines = _call(LINES_PROMPT, ocr_pages)
    totals = _call(TOTALS_PROMPT, ocr_pages)
    return lines, totals

def sums_match(lines, totals, tolerance=0.01):
    """Line items must add up to the net amount, otherwise the invoice goes to review."""
    return abs(sum(l["amount"] for l in lines) - totals["net"]) <= tolerance

def _call(prompt, pages):
    return client.messages.create(model="claude-model", max_tokens=4000,
                                  messages=[{"role": "user", "content": prompt + str(pages)}])
EOF
cat > app/status.py <<'EOF'
import enum

class InvoiceStatus(str, enum.Enum):
    RECEIVED = "RECEIVED"
    OCR_DONE = "OCR_DONE"
    EXTRACTED = "EXTRACTED"
    NEEDS_REVIEW = "NEEDS_REVIEW"  # sum check failed or low confidence
    EXPORTED = "EXPORTED"
    FAILED = "FAILED"
EOF
commit 2023-06-20 "${JANE[@]}" "Split extraction into line-items and totals calls, add sum check"

mkdir -p evals
cat > evals/golden_check.py <<'EOF'
"""Run extraction on the golden set and report field-level accuracy per field.
Golden values come from invoices corrected in review."""
import json, sys

def main(golden_path):
    golden = json.load(open(golden_path))
    # compare extracted fields with the corrected values, print accuracy per field
    print(f"{len(golden)} invoices checked")

if __name__ == "__main__":
    main(sys.argv[1])
EOF
commit 2023-07-11 "${JANE[@]}" "Add golden set check for field-level accuracy"

g checkout -q -b review-ui
mkdir -p app/review
cat > app/review/routes.py <<'EOF'
from fastapi import APIRouter

router = APIRouter()

@router.get("/review/{invoice_id}")
def show(invoice_id: int):
    """Review screen: low-confidence and mismatched fields are highlighted."""

@router.post("/review/{invoice_id}/approve")
def approve(invoice_id: int, corrections: dict):
    """The operator approves or corrects; corrections feed the golden set."""
EOF
cat > app/status.py <<'EOF'
import enum

class InvoiceStatus(str, enum.Enum):
    RECEIVED = "RECEIVED"
    OCR_DONE = "OCR_DONE"
    EXTRACTED = "EXTRACTED"
    IN_REVIEW = "IN_REVIEW"      # every invoice is reviewed by an operator
    APPROVED = "APPROVED"
    EXPORTED = "EXPORTED"
    FAILED = "FAILED"
EOF
commit 2023-08-22 "${SAM[@]}" "Review screen: operators approve or correct flagged fields"
g checkout -q main
merge 2023-08-24 review-ui

g checkout -q -b fix-second-page-vat
cat > app/extract.py <<'EOF'
import anthropic

client = anthropic.Anthropic()

LINES_PROMPT = "Extract the line items from these tables as JSON."
TOTALS_PROMPT = "Extract total, net amount and VAT from this text as JSON. The VAT summary may be on the last page."

def extract(ocr_pages):
    lines = _call(LINES_PROMPT, ocr_pages)
    # fix: some carriers print the VAT summary on a separate last page and the
    # model picked the subtotal as the total; pass the last page explicitly
    totals = _call(TOTALS_PROMPT, [ocr_pages[-1]] + ocr_pages)
    return lines, totals

def sums_match(lines, totals, tolerance=0.01):
    return abs(sum(l["amount"] for l in lines) - totals["net"]) <= tolerance

def _call(prompt, pages):
    return client.messages.create(model="claude-model", max_tokens=4000,
                                  messages=[{"role": "user", "content": prompt + str(pages)}])
EOF
commit 2023-09-19 "${PRIYA[@]}" "Fix totals on invoices with the VAT summary on a separate page"
g checkout -q main
merge 2023-09-20 fix-second-page-vat

mkdir -p .github/workflows
cat > .github/workflows/deploy.yml <<'EOF'
name: deploy
on: { push: { branches: [main] } }
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: docker build -t freight-reader .
      - run: echo "push to ECR, then update the ECS Fargate service invoices-api"
EOF
cat > app/db.py <<'EOF'
# Postgres on RDS: invoices, extracted fields and review state.
from .config import DATABASE_URL
EOF
commit 2023-10-10 "${JANE[@]}" "CI: build and deploy to ECS Fargate; Postgres for review state"

cat >> app/erp_export.py <<'EOF'

# hotfix: the ERP import rejects decimal commas, always write amounts with a dot
EOF
commit 2023-11-07 "${PRIYA[@]}" "hotfix: decimal separator in the nightly CSV"

echo "OK    demo repository built in $(pwd) ($(g rev-list --count HEAD) commits)"
