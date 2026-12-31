# Company Intelligence Agent

An automated pipeline that evaluates companies for **AI Automation Partnership Potential**. It reads a Google Sheet, collects public signals, asks Gemini for an evidence-based judgment, stores the result in PostgreSQL, and writes the verdict back to the same Sheet.

The project exposes a FastAPI interface for on-demand runs and queries. A GitHub Actions workflow triggers the deployed pipeline every six hours.

## Architecture

```text
Google Sheet (company name + website)
          |
          v
Public signal collection
  - Playwright / Chromium: company website
  - Wikipedia API: matching article when available
          |
          v
Gemini structured judgment
  - criterion scores, reasoning, evidence quotes, confidence, follow-up
          |
          v
Python weighted scoring and evidence validation
          |
          v
PostgreSQL upsert
          |
          v
Google Sheet (fit, score, confidence, reasoning, evidence, follow-up)

GitHub Actions -> POST /run -> pipeline
FastAPI        -> GET /results -> PostgreSQL
```

New rows are read on each run without restarting the app. The scheduled workflow runs at six-hour intervals, so a new row may wait until the next run. Use `POST /run` for an immediate run.

## Definition of fit

Fit measures how suitable a company is for collaboration on AI-powered business automation projects. The same rubric applies to every company.

| Criterion | Weight | Evidence to look for |
| --- | ---: | --- |
| AI & automation alignment | 30% | AI products, workflow automation, intelligent agents, ML or GenAI capabilities |
| Technical capability | 25% | Engineering services, APIs, integrations, infrastructure and deployment |
| Business relevance | 20% | Products or services relevant to automation and enterprise technology |
| Partnership readiness | 15% | Partnerships, integration programs and collaboration offerings |
| Commercial maturity | 10% | Customer case studies, established products and client work |

Gemini scores each criterion from 0 to 100. Python calculates the weighted total and assigns the fit label.

| Score | Verdict |
| --- | --- |
| 80–100 | Excellent Fit |
| 60–<80 | Strong Fit |
| 40–<60 | Moderate Fit |
| 0–<40 | Poor Fit |
| No reliable score | Insufficient Evidence |

The judge returns reasoning, evidence linked to signal IDs and a follow-up question. The application checks that each quoted excerpt occurs in its source text. If a quote fails validation, the judge makes one additional attempt with instructions to copy exact excerpts.

Confidence is capped by evidence coverage.

- **High** requires the model to indicate High, evidence for at least three criteria, and at least one criterion supported by two source types.
- **Medium** requires evidence for at least two criteria and a model confidence above Low.
- **Low** applies to sparse evidence or insufficient confidence. Insufficient evidence returns no score and Low confidence.

Source-type diversity does not prove independence or recency. Exact quote matching also cannot establish whether the model interpreted a quote correctly.

## What was built

| Component | Implementation |
| --- | --- |
| Sheet input and output | `app/sheets.py` reads row numbers and writes verdicts to the corresponding row using a Google service account. |
| Browser collection | `app/browser.py` uses Playwright to load a public page in Chromium and extract visible text. |
| Independent reference | `app/wiki_browser.py` looks up an exact Wikipedia title and excludes disambiguation pages. An article may be unavailable. |
| Signal assembly | `app/signals.py` assigns source IDs and limits text sent to the judge. |
| Judgment | `app/judge.py` requests structured Gemini output, validates evidence and computes the fit score. |
| Persistence | `app/db.py` stores signals and verdicts together in PostgreSQL. An upsert updates the record for an existing website. |
| Orchestration | `app/pipeline.py` processes rows independently and returns per-row outcomes. |
| API and scheduling | `app/main.py` exposes the app, results and manual trigger. An optional in-process scheduler runs hourly when enabled. |
| Delivery | The Dockerfile packages the app and Chromium. GitHub Actions provides syntax checks and a scheduled trigger. |

## Why these tools

- **Python and FastAPI** keep the pipeline and HTTP endpoints in one small application.
- **Playwright** collects visible content through a real browser, including content rendered by JavaScript.
- **Wikipedia** provides an additional public reference where a matching article exists. Coverage is incomplete.
- **Gemini with Pydantic** provides structured judgments that Python can validate and score consistently.
- **PostgreSQL** keeps records across container restarts and supports unique website upserts.
- **Docker** packages Python, Chromium and their dependencies for deployment.
- **GitHub Actions** runs checks on pushes and can trigger the deployed pipeline without manual interaction.

## Local setup

Use Python 3.12 and run these commands from the repository root in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium
```

### Google Sheet

Create a Sheet with these headers in the first tab and add company names and public website URLs in columns A and B.

| Company Name | Website | Fit | Fit Score | Confidence | Reasoning | Evidence | Follow-up |
| --- | --- | --- | --- | --- | --- | --- | --- |

The pipeline writes columns C–H. Enable the Google Sheets and Drive APIs for the service account's Google Cloud project, then share the Sheet with the service account as an editor. Give the evaluator edit access to the Sheet for the demo.

### Environment variables

Set these in the terminal before starting the app. Use a reachable PostgreSQL URL locally. For a Render database, use its external connection URL from your laptop.

```powershell
$env:DATABASE_URL = Read-Host "PostgreSQL connection URL"
$env:GEMINI_API_KEY = Read-Host "Gemini API key"
$env:SHEET_ID = "YOUR_SHEET_ID"
$env:GOOGLE_CREDENTIALS_FILE = "C:\path\to\google-service-account.json"
$env:SCHEDULE_ENABLED = "false"
```

The Sheet ID is the part between `/d/` and `/edit` in the Sheet URL. Keep credential files and real environment values outside the repository.

Start the API.

```powershell
python -m uvicorn app.main:app --port 8765
```

Open `http://127.0.0.1:8765/docs` to try the endpoints. The database table is created on the first run or results request.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/` | App status |
| POST | `/run` | Read the current Sheet and process its companies |
| GET | `/results` | Query stored verdicts |
| GET | `/docs` | Interactive API documentation |

`POST /run` returns an outcome for each processed row. A row can be `failed` even when the HTTP request succeeds. Check the row's `status` and `stage` fields. A failed Sheet write can leave a valid verdict in PostgreSQL.

## Docker and Render

The assignment permits free-tier keys and credits only. Choose free plans where available and check provider quotas before running the pipeline. The app reprocesses all rows on each run, which consumes Gemini quota.

Build the image locally with

```powershell
docker build -t company-intelligence .
```

For Render, create a PostgreSQL database and a Docker web service in the same region. Set these values on the web service.

| Setting | Value |
| --- | --- |
| `DATABASE_URL` | Render PostgreSQL internal connection URL |
| `GEMINI_API_KEY` | Gemini API key |
| `SHEET_ID` | Google Sheet ID |
| `GOOGLE_CREDENTIALS_FILE` | `/etc/secrets/google-service-account.json` |
| `SCHEDULE_ENABLED` | `false` when GitHub Actions handles scheduling |

Add the service-account JSON as a Render secret file named `google-service-account.json`. The Docker startup command uses Render's `PORT` value and defaults to 8000 locally.

After deployment, open the app's `/docs`, run `POST /run`, check the Sheet and inspect `/results`.

## GitHub Actions

- `.github/workflows/ci.yml` installs dependencies and checks Python syntax on pushes and pull requests.
- `.github/workflows/scheduled.yaml` sends a request to `/run` every six hours and can also be started manually.

Set the repository Actions variable `APP_URL` to the deployed base URL. Leave `SCHEDULE_ENABLED=false` when using the GitHub schedule to avoid duplicate runs. If enabled instead, the internal scheduler waits one hour between runs while the app is running.

The scheduled workflow checks the HTTP response status. Review the returned outcomes to identify individual row failures.

## Local checks

```powershell
python -m pytest -q
```

The unit tests use mocked dependencies for database and pipeline behavior. They do not verify live Google, Gemini or PostgreSQL connectivity. Verify the deployed pipeline separately.

## Limitations and future improvements

- **Broader evidence coverage** — Add more independent public sources and relevant company pages. A homepage and Wikipedia often provide too little evidence, especially for smaller companies.
- **Entity matching** — Verify that external articles refer to the intended company. Exact title matching can still select the wrong entity.
- **Judgment quality** — Assess whether each claim is supported by its quote, check source dates and corroboration, and compare scores with human reviews.
- **Resilience** — Add bounded backoff for temporary Gemini failures and more detailed run reporting. Quote mismatches already receive one retry.
- **Efficiency** — Refresh new, changed or stale companies instead of re-evaluating every row on every run.
- **Run coordination** — Prevent overlapping manual and scheduled runs. Move long jobs to a worker queue if processing time grows.
- **Workflow reporting** — Make the scheduled workflow report failed company outcomes explicitly. An HTTP success alone does not mean every row completed.
- **Testing** — Add live integration checks for the deployed database and Sheet alongside the local unit tests.

## Submission

Add the final links before submitting.

| Deliverable | Link |
| --- | --- |
| Live app | Add Render URL and `/docs` link |
| Editable Google Sheet | Add Sheet URL |
| Git repository | Add repository URL |
| Demo video, 3–5 minutes | Add video URL |
