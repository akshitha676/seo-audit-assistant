## SEO report for https://some-site.com

- Audited: 2026-12-02T13:46:22+00:00 (80.9s)
- Pages crawled: 4 (limit 30)
- **Overall SEO score: 65.0/100 (WARN)** - weighted average of the five metric scores (each 0-100)

| Metric | Weight | Score | Status | Issues |
|---|---|---|---|---|
| Title tag and meta description | 25 | 50.0 | FAIL | 3 |
| Broken internal links | 25 | 10.0 | FAIL | 9 |
| Indexability and canonical tags | 20 | 100.0 | PASS | 0 |
| Structured data (JSON-LD schema.org) | 15 | 100.0 | PASS | 0 |
| AI search crawler access (robots.txt) | 15 | 100.0 | PASS | 0 |

### Title tag and meta description - 50.0/100 (FAIL)
- **Why it matters:** The title and description are the ad copy for your page in Google results. Missing or badly sized ones get rewritten or truncated, which lowers click-through.
- **How measured:** Per crawled HTML page: text of the first <title> and of <meta name='description'>, whitespace collapsed, length counted in characters. Page passes if title is 30-60 and description is 70-160 characters. Score = % of pages passing.
- **Good / bad:** Good: every page passes (score >= 90). Bad: pages missing a title/description or outside the ranges.
- **Examples of issues:**
  - https://some-site.com/about/: title length 21 (needs 30-60)
  - https://some-site.com/contact-us/: title length 4 (needs 30-60)
  - https://some-site.com/contact-us/: meta description length 33 (needs 70-160)

### Broken internal links - 10.0/100 (FAIL)
- **Why it matters:** Visitors and search crawlers hitting 404/500 pages lose trust, waste crawl budget and leak link value.
- **How measured:** Every internal <a href> found on crawled pages is requested (redirects followed). Final status 4xx/5xx, or no response at all, counts as broken. Score = 100 minus 10 per broken link (minimum 0).
- **Good / bad:** Good: zero broken links (the only pass). Bad: any broken link; 10 or more scores 0.
- **Examples of issues:**
  - https://some-site.com/visit/80bet/ -> 403 (found on https://some-site.com/)
  - https://some-site.com/visit/bcgame/ -> SSLError: HTTPSConnectionPool(host='bs_d9a838ef.cryptotrace.care', port=443): Max retries exceeded with url: / (Caused b…
  - https://some-site.com/visit/bet16/ -> 403 (found on https://some-site.com/)
  - https://some-site.com/visit/betwiz/ -> 403 (found on https://some-site.com/)
  - https://some-site.com/visit/coincasino/ -> SSLError: HTTPSConnectionPool(host='bs_e9e52ab1.cryptotrace.care', port=443): Max retries exceeded with url: / (Caus…

### Indexability and canonical tags - 100.0/100 (PASS)
- **Why it matters:** A stray 'noindex' removes a page from Google entirely, and a missing canonical lets duplicate URLs (tracking parameters, www/non-www) split ranking signals.
- **How measured:** Per page: noindex found in <meta name='robots'>, <meta name='googlebot'> or the X-Robots-Tag header, and presence of <link rel='canonical'>. Page passes if there is no noindex AND a canonical. Score = % of pages passing.
- **Good / bad:** Good: all pages indexable with a canonical. Bad: noindex on pages meant to rank; no canonical.

### Structured data (JSON-LD schema.org) - 100.0/100 (PASS)
- **Why it matters:** Schema markup states in machine-readable form what a page is (Product, Organization, FAQ...). Google uses it for rich results and AI answer engines use it to understand and cite pages.
- **How measured:** Per page: <script type='application/ld+json'> blocks are parsed as JSON and must contain an @type. Page passes with at least one valid block. Score = % of pages passing.
- **Good / bad:** Good: key pages carry valid markup. Bad: none, or markup with JSON errors / no @type.

### AI search crawler access (robots.txt) - 100.0/100 (PASS)
- **Why it matters:** If robots.txt blocks the bots behind ChatGPT search, Perplexity, Claude search or Google, your product cannot be cited in AI answers.
- **How measured:** robots.txt is fetched and tested for the start URL against OAI-SearchBot, ChatGPT-User, PerplexityBot, Claude-SearchBot, Googlebot. Score = % of these bots allowed. Training-only bots (GPTBot, ClaudeBot, Google-Extended, CCBot) are listed but not scored, because blocking them is a policy choice, not a mistake.
- **Good / bad:** Good: all answer/search bots allowed. Bad: any of them blocked unintentionally.

### All broken internal links

| Broken URL | Status | Found on |
|---|---|---|
| https://some-site.com/visit/80bet/ | 403 | https://some-site.com/, https://some-site.com/ko-kr/ |
| https://some-site.com/visit/bcgame/ | SSLError: HTTPSConnectionPool(host='bs_d9a838ef.cryptotrace.care', port=443): Max retries exceeded with url: / (Caused by SSLError | https://some-site.com/, https://some-site.com/ko-kr/ |
| https://some-site.com/visit/bet16/ | 403 | https://some-site.com/, https://some-site.com/ko-kr/ |
| https://some-site.com/visit/betwiz/ | 403 | https://some-site.com/, https://some-site.com/ko-kr/ |
| https://some-site.com/visit/coincasino/ | SSLError: HTTPSConnectionPool(host='bs_e9e52ab1.cryptotrace.care', port=443): Max retries exceeded with url: / (Caused by SSLError | https://some-site.com/, https://some-site.com/ko-kr/ |
| https://some-site.com/visit/instant-casino/ | SSLError: HTTPSConnectionPool(host='bs_8b634d53.cryptotrace.care', port=443): Max retries exceeded with url: / (Caused by SSLError | https://some-site.com/, https://some-site.com/ko-kr/ |
| https://some-site.com/visit/kbobet/ | 403 | https://some-site.com/, https://some-site.com/ko-kr/ |
| https://some-site.com/visit/ramenbet/ | SSLError: HTTPSConnectionPool(host='bs_91627d3e.cryptotrace.care', port=443): Max retries exceeded with url: / (Caused by SSLError | https://some-site.com/, https://some-site.com/ko-kr/ |
| https://some-site.com/visit/tgcasino/ | SSLError: HTTPSConnectionPool(host='bs_72d5841a.cryptotrace.care', port=443): Max retries exceeded with url: / (Caused by SSLError | https://some-site.com/, https://some-site.com/ko-kr/ |

### Prioritised action list (written by fallback)

_GEMINI_API_KEY not set - used rule-based fallback_

1. **[HIGH]** (broken_links, effort: low) Fix or redirect every broken internal link listed (or remove the link). - Dead links frustrate visitors and waste search-engine crawl budget.
2. **[HIGH]** (title_meta, effort: low) Rewrite missing or mis-sized titles and meta descriptions on the pages listed. - Better snippets raise click-through from search results.
