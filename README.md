# SEO Audit Assistant

SEO Audit Assistant is a Python-based tool that crawls a website, checks important SEO factors, calculates an overall SEO score, and generates a prioritised list of recommended improvements using Google Gemini.

The goal is to make a basic SEO audit easier to understand and act on. Instead of just reporting problems, the application highlights what needs attention and suggests what to fix first.

## Key Features

- Crawl a website and analyse its HTML pages.
- Check title tags and meta descriptions.
- Detect broken internal links.
- Check indexability and canonical tags.
- Identify JSON-LD structured data.
- Check whether selected AI search crawlers are allowed through `robots.txt`.
- Calculate an overall SEO score using configurable metric weights.
- Generate prioritised recommendations using Gemini.
- Use a rule-based fallback if Gemini is unavailable.
- Display audit results through a web interface.
- Generate reports through the command-line interface.

## How It Works

The project follows one important rule:

**All SEO measurements and scores are calculated by Python. Gemini is used only to generate the action list.**

The crawler collects website information, the metric module evaluates it, and the scoring logic calculates the overall result. Gemini receives the audit findings and converts them into prioritised recommendations.

If Gemini fails or returns an invalid response, the application uses a rule-based recommendation system instead.

This keeps the audit scores independent of the language model.

## SEO Metrics

The application evaluates five metrics:

| Metric | Weight | What it checks |
|---|---:|---|
| Title and meta description | 25% | Whether titles and descriptions are present and within the configured length ranges |
| Broken internal links | 25% | Whether internal links return errors |
| Indexability and canonical tags | 20% | Noindex directives and canonical tag presence |
| Structured data | 15% | JSON-LD structured data containing an `@type` property |
| AI crawler access | 15% | Whether configured AI search crawlers are allowed by `robots.txt` |

The overall score is calculated as a weighted average of available metric scores. Metrics with insufficient data are excluded, and the remaining weights are adjusted accordingly.

## Technology Stack

- **Language:** Python
- **Backend:** FastAPI
- **HTML parsing:** BeautifulSoup
- **HTTP requests:** Requests
- **AI integration:** Google Gemini API
- **Frontend:** HTML, CSS and JavaScript
- **Testing:** Pytest and HTTPX

## Project Structure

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

Clone the repository:

```bash
git clone https://github.com/akshitha676/seo-audit-assistant.git
cd seo-audit-assistant
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create the environment file:

```bash
cp .env.example .env
```

Add your Gemini API key to `.env`:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=your_supported_gemini_model
```

You can generate an API key through Google AI Studio.

If Gemini is unavailable or no API key is configured, the application can still perform audits using the rule-based recommendation fallback.

## Running the Application

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

Open the application in your browser:

```text
http://127.0.0.1:8000
```

API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## Command-Line Usage

Generate a Markdown report:

```bash
python3 cli.py https://example.com --max-pages 30 --format md --out report.md
```

Run an audit without Gemini:

```bash
python3 cli.py https://example.com --no-llm
```

The CLI also supports JSON output:

```bash
python3 cli.py https://example.com --format json
```

## API Usage

The application provides a `POST /audit` endpoint.

Example request:

```bash
curl -X POST http://127.0.0.1:8000/audit \
-H "Content-Type: application/json" \
-d '{"url": "https://example.com", "max_pages": 25, "use_llm": true}'
```

The response contains crawl information, individual metric results, the overall score, and the prioritised action list.

### Error Handling

| Situation | HTTP Status | Error |
|---|---:|---|
| Invalid request fields or page limit | 422 | `invalid_request` |
| Invalid URL or private/internal address | 400 | `invalid_url` |
| Website unavailable or starting page is not HTML | 502 | `fetch_failed` |

## Running Tests

Run the automated test suite:

```bash
pytest -v
```

The test suite contains 67 test cases, including parametrised cases. Tests run offline using a local test website and mocked Gemini responses.

Coverage includes:

- Request validation and URL security.
- HTML parsing and SEO metric calculations.
- Crawler behaviour and redirect handling.
- `robots.txt` rules.
- SSRF protection.
- Gemini retries and invalid responses.
- API and audit integration.

## Architecture

```text
                 User / CLI
                     |
                     v
                  POST /audit
                     |
                     v
                 security.py
             URL validation and SSRF
                     |
                     v
                 crawler.py
              robots.txt and BFS crawl
                     |
             +-------+-------+
             |               |
             v               v
         fetcher.py       parser.py
       HTTP requests     HTML extraction
             |               |
             +-------+-------+
                     |
                     v
                 metrics.py
             Five SEO metrics and
               overall score
                     |
                     v
                  llm.py
          Gemini recommendations
            or rule-based fallback
                     |
                     v
                Audit Report
             Web UI / JSON / CLI
```

The web application and CLI use the same audit workflow through `run_audit()`.

Metric thresholds, scoring weights and crawler bot lists are configured in `app/config.py`.

## Limitations

- The crawler analyses server-delivered HTML. Content rendered only through JavaScript may not be available for analysis.
- The maximum crawl size is 100 pages, with a default of 25 pages.
- Crawling is subject to a two-minute time budget.
- DNS rebinding may theoretically bypass SSRF validation between DNS resolution and the actual request.
- The API does not currently implement authentication or rate limiting.

## Project Documents

Additional project documentation:

- `RESULTS.md` – Sample audit results and observations.
- `DECISIONS.md` – Technical decisions made during development.
- `AI_USAGE.md` – How AI is used in the application and during development.