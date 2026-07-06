# ATS Resume Analyzer

Cloud-based Applicant Tracking System (ATS) resume analyzer built on **AWS Lambda**, designed as a portfolio piece for serverless architecture interviews.

## Architecture

```mermaid
flowchart LR
    UI[React Frontend] -->|POST /upload| API[API Gateway]
    API --> UploadFn[Upload Lambda]
    UploadFn -->|presigned URL| S3[(S3 Bucket)]
    UI -->|PUT resume| S3
    UI -->|POST /analyze| API
    API --> AnalyzeFn[Analyze Lambda]
    AnalyzeFn -->|read| S3
    AnalyzeFn -->|write results| DDB[(DynamoDB)]
    UI -->|GET /history| API
    API --> HistoryFn[History Lambda]
    HistoryFn -->|read| DDB
```

### Components

| Component | Purpose |
|-----------|---------|
| **Upload Lambda** | Generates presigned S3 URL for secure direct upload |
| **Analyze Lambda** | Extracts resume text, runs ATS scoring, stores results |
| **History Lambda** | Returns past analysis summaries from DynamoDB |
| **Shared Layer** | Scoring engine + PDF/DOCX parsing (no ML deps) |
| **S3** | Temporary resume storage (30-day lifecycle) |
| **DynamoDB** | Analysis results keyed by `analysis_id` + `timestamp` |
| **API Gateway** | REST API with CORS |

### Scoring Engine

Custom lightweight scorer (no ML libraries — fits comfortably in Lambda):

| Dimension | Weight | What it checks |
|-----------|--------|----------------|
| Keyword Match | 40% | JD keyword overlap with resume |
| Skills Match | 25% | Technical skills presence |
| Format Score | 20% | Contact info, sections, bullets, length |
| Experience | 15% | JD keyword overlap in experience section |

## Quick Start — Demo Mode (No AWS)

```bash
cd demo
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python server.py
```

Open **http://localhost:5000** — paste a job description, upload a resume (PDF/DOCX/TXT), and get instant ATS scoring.

## Deploy to AWS

**Prerequisites:** AWS CLI, SAM CLI, configured credentials

```bash
# Build and deploy
sam build
sam deploy --guided

# Note the ApiUrl from outputs
```

Point the frontend at your API Gateway URL (stored in localStorage when not on localhost).

## Project Structure

```
ats/
├── template.yaml              # SAM infrastructure template
├── backend/
│   ├── layer/python/          # Shared scoring + parsing
│   ├── upload/app.py          # Presigned URL Lambda
│   ├── analyze/app.py         # Analysis Lambda
│   └── history/app.py         # History Lambda
├── demo/server.py             # Local demo (mirrors API)
├── frontend/                  # React UI (CDN, no build step)
└── scripts/test_scoring.py    # Scoring engine smoke test
```

## API Reference

### POST /upload
```json
{ "filename": "resume.pdf", "content_type": "application/pdf" }
```
Returns `{ analysis_id, upload_url, s3_key }`.

### PUT upload_url
Upload resume file bytes directly.

### POST /analyze
```json
{
  "analysis_id": "...",
  "s3_key": "uploads/....pdf",
  "job_description": "...",
  "filename": "resume.pdf"
}
```

### GET /history
Returns `{ history: [{ analysis_id, overall_score, verdict, ... }] }`.

## Interview Talking Points

- **Why serverless?** Zero idle cost, auto-scales, pay-per-request — ideal for sporadic resume uploads
- **Why presigned URLs?** Keeps large files off Lambda; client uploads directly to S3
- **Why DynamoDB?** Single-digit ms reads, serverless billing, natural key for analysis history
- **Why no ML?** Deterministic scoring is explainable, fast, and stays under Lambda memory limits
- **Why SAM?** Infrastructure as Code — reproducible, reviewable, one-command deploy

## Test Scoring Engine

```bash
python3 scripts/test_scoring.py
```
