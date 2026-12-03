# DECISIONS

## Assumptions and why I made them

1. **Internal links:** Links on the same host are treated as internal, ignoring the `www.` prefix. Subdomains such as `blog.example.com` are treated as external. This keeps the crawl scope simple and consistent.
2. **Static HTML:** The crawler analyses server-delivered HTML rather than launching a browser. This was a practical choice within the available development time; JavaScript-rendered content may be missed.
3. **Crawl limits:** The default is 25 pages, the maximum is 100, the request timeout is 10 seconds, and the overall crawl time budget is two minutes. A 0.25-second delay is used by default between page requests. These limits reduce load and prevent unbounded crawls.
4. **`robots.txt`:** The crawler checks the site's rules before crawling. Disallowed pages are skipped. If `robots.txt` is unavailable, the current implementation assumes access is allowed and records a note.
5. **Broken links:** A link is counted as broken when its final response is 4xx/5xx or the request fails. Redirects are followed, and the final response is evaluated. This includes 401, 403, and 429, although these may indicate bot protection rather than a broken page.
6. **Metadata lengths:** Whitespace is normalised and HTML entities are decoded before character counts are evaluated. Titles must be 30–60 characters and descriptions 70–160 characters, inclusive.
7. **Scoring:** The metric weights are title/meta 25%, broken links 25%, indexability 20%, structured data 15%, and AI crawler access 15%. Each broken link reduces the broken-link score by 10 points, with a floor of zero. A metric with no measurable data is unavailable and excluded from the weighted average.
8. **Metric status:** A metric score of 90 or above is Pass; 60–89 is Warning; below 60 is Fail. These thresholds were not specified in the brief, so I selected them as a consistent interpretation.
9. **URL input:** If a user omits the scheme, the application assumes HTTPS.
10. **Security and untrusted content:** User-supplied URLs are checked to reduce SSRF risk, including checks on redirect destinations. Website content is treated as untrusted; the frontend uses `textContent`, and findings sent to Gemini are enclosed in `<findings>` tags with instructions to treat them as data.

## Ambiguities in the brief and how I resolved them

- The brief specified two mandatory metrics and asked for three additional metrics. I implemented exactly five metrics in total.
- I selected indexability/canonical tags, JSON-LD structured data, and AI search crawler access as the three additional metrics because they provide technical and AI-search-related signals.
- The brief did not define metric weights or an overall scoring formula. I selected the weights above and use a weighted average of available metric scores.
- The brief says zero broken links is the pass rule. I therefore treat any detected broken/inaccessible link as a non-pass; the numeric metric score decreases by 10 points per broken link.
- For AI crawler access, I score answer/search crawlers (`OAI-SearchBot`, `ChatGPT-User`, `PerplexityBot`, `Claude-SearchBot`, and `Googlebot`). Training crawlers are listed separately because allowing or blocking model-training crawlers is a site owner's policy choice.
- I did not add a database because the required workflow is request-based and returns an audit report without requiring persistent audit history.

## Three decisions I would revisit

1. **Scoring weights and link penalty:** These were selected as practical rules, not calibrated against search-performance data. I would test alternative weights and penalties against a larger set of websites.
2. **Page importance:** Every crawled page currently contributes equally to page-based metrics. A product, pricing, or conversion page may deserve more weight than a low-priority page.
3. **Structured-data validation:** The current check confirms valid JSON-LD containing `@type`, but does not establish whether the schema type fits the page or whether all recommended/required properties are present. I would add page-type-aware validation.
