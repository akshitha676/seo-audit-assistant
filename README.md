# SEO Audit Assistant

A Python-based website auditing application that crawls accessible HTML pages, evaluates five SEO-related metrics, calculates a deterministic overall score, and produces a prioritised action list for a marketing user.

**Repository:** https://github.com/akshitha676/seo-audit-assistant  
**Live application:** https://seo-audit-assistant.onrender.com/

## What the application does

A user submits a website URL through the web interface, CLI, or API. The application validates the URL, checks the site's `robots.txt`, crawls accessible pages, extracts SEO information, evaluates the five configured metrics, and returns a structured audit report.

The key separation is:

> Python performs crawling, metric evaluation, and scoring. Gemini is used only to turn the findings into recommended actions.

If Gemini is disabled, unavailable, or returns unusable output, the application uses a deterministic rule-based recommendation fallback. The report identifies which recommendation source was used.

## Features

- Breadth-first crawling of same-site HTML pages.
- Title and meta-description length checks.
- Internal-link status checks, including final responses after redirects.
- Indexability and canonical-tag checks.
- JSON-LD structured-data detection.
- `robots.txt` access checks for selected search and AI-answer crawlers.
- Weighted overall SEO score, with unavailable metrics excluded and remaining weights rebalanced.
- Gemini-generated prioritised actions with a rule-based fallback.
- Web interface, command-line interface, and JSON API.
- URL validation and SSRF-oriented protection against private/internal destinations.

## Five SEO metrics

| Metric | Weight | Measurement |
|---|---:|---|
| Title and meta description | 25% | A page passes when its title is 30–60 characters and its meta description is 70–160 characters. The metric score is the percentage of crawled pages passing. |
| Broken internal links | 25% | Internal links are requested. A final 4xx/5xx response or a failed request is counted as broken. Each broken link reduces the metric score by 10 points, down to zero. If no links are checked, the metric is unavailable. |
| Indexability and canonical tags | 20% | A page passes when no `noindex` directive is found and a canonical tag is present. |
| Structured data (JSON-LD) | 15% | A page passes when it contains at least one valid JSON-LD block with an `@type` property. |
| AI search crawler access | 15% | The application's `robots.txt` parser checks whether configured answer/search crawlers are allowed. Training crawlers are reported separately and are not included in this score. |

The configured answer/search crawlers are `OAI-SearchBot`, `ChatGPT-User`, `PerplexityBot`, `Claude-SearchBot`, and `Googlebot`. Training-related crawlers are listed separately as an informational choice.

Metric statuses use the configured thresholds: **Pass** at 90 or above, **Warning** from 60 to below 90, and **Fail** below 60. The overall score is a weighted average of available metric scores; if a metric has insufficient data, it is excluded and the remaining weights are adjusted.

## Technology stack

- **Language:** Python
- **Backend/API:** FastAPI
- **HTML parsing:** BeautifulSoup
- **HTTP requests:** Requests
- **AI recommendations:** Google Gemini API
- **Frontend:** HTML, CSS, JavaScript
- **Testing:** Pytest and HTTPX

## Project structure

```text
seo-audit-assistant/
├── app/
│   ├── audit.py
│   ├── config.py
│   ├── crawler.py
│   ├── fetcher.py
│   ├── llm.py
│   ├── main.py
│   ├── metrics.py
│   ├── parser.py
│   ├── report.py
│   ├── security.py
│   └── static/
│       └── index.html
├── tests/
├── cli.py
├── requirements.txt
├── .env.example
├── AI_USAGE.md
├── DECISIONS.md
├── RESULTS.md
└── README.md
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/akshitha676/seo-audit-assistant.git
cd seo-audit-assistant
```

### 2. Create and activate a virtual environment

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Add your Gemini API key and, if required, a supported model identifier:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=your_supported_gemini_model
```

Do not commit the `.env` file or a real API key. The application can still perform audits without a Gemini key; it then uses the rule-based recommendation fallback.

## Run the web application

```bash
uvicorn app.main:app --reload
```

Open:

- Web interface: `http://127.0.0.1:8000`
- API documentation: `http://127.0.0.1:8000/docs`

## API usage

The application exposes `POST /audit`.

Example:

```bash
curl -X POST http://127.0.0.1:8000/audit \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com","max_pages":25,"use_llm":true}'
```

The response includes crawl information, individual metric results, the overall score, and the prioritised action list.

The documented error cases include invalid request fields/page limits (`422`), invalid URLs or private/internal addresses (`400`), and unavailable/non-HTML starting pages (`502`).

## CLI usage

Generate a Markdown report:

```bash
python3 cli.py https://example.com --max-pages 30 --format md --out report.md
```

Run without Gemini:

```bash
python3 cli.py https://example.com --no-llm
```

Generate JSON output:

```bash
python3 cli.py https://example.com --format json
```

## Run automated tests

```bash
pytest -v
```

The recorded test suite contains **67 test cases, including parametrised cases**. The documented test setup uses a local test website and mocked Gemini responses, so the suite does not depend on live websites or a working Gemini API.

The test coverage described in the project includes request validation, URL security/SSRF protection, HTML parsing, SEO metric calculations, crawler and redirect behaviour, `robots.txt` rules, Gemini retries/invalid responses, and API/audit integration.

## Architecture

```text
                 User / CLI
                     |
                     v
                  POST /audit
                     |
                     v
              security.py
        URL validation and SSRF checks
                     |
                     v
                crawler.py
          robots.txt and BFS crawling
                     |
             +-------+-------+
             |               |
             v               v
         fetcher.py       parser.py
       HTTP requests    HTML extraction
             |               |
             +-------+-------+
                     |
                     v
                metrics.py
          Five SEO metrics and score
                     |
                     v
                  llm.py
       Gemini actions or rule-based fallback
                     |
                     v
                Audit report
              Web UI / JSON / CLI
```

The web application and CLI share the audit workflow through `run_audit()`. Metric thresholds, scoring weights, crawl limits, and crawler lists are configured in `app/config.py`.

## Current limitations

- The crawler analyses server-delivered HTML and does not execute JavaScript; content rendered only in the browser may not be included.
- The default crawl limit is 25 pages and the configured maximum is 100 pages.
- A crawl has a two-minute time budget.
- Internal-link checking is bounded; the crawler has a configured cap on additional link checks.
- A 401, 403, or 429 response can reflect bot protection rather than a page that is unavailable to a human visitor. The current scoring rules still count these as inaccessible/broken.
- Redirects are followed when checking final responses. A redirect that leaves the original site can therefore be evaluated using the destination response; this is a known limitation.
- DNS rebinding is a theoretical residual risk between validation and a later request.
- The API does not currently implement authentication or rate limiting.
- The current JSON-LD check is a presence/validity check for an `@type`; it does not fully validate whether the schema type and required properties are appropriate for each page.

## Project documents

- `RESULTS.md` — selected website, sample audit results, test results, and limitations.
- `DECISIONS.md` — assumptions, ambiguity decisions, and three choices to revisit.
- `AI_USAGE.md` — AI tools used, examples of poor AI output, independent verification, and next improvements.
