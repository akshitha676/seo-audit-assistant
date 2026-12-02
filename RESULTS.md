# Results and Observations

This document records sample results from running SEO Audit Assistant against two live websites.

The results represent individual audit runs. Website content, page availability and crawl behaviour can change, so running the same audit again may produce different results.

## 1. Wikipedia

**Website:** https://www.wikipedia.org/

| Detail | Result |
|---|---:|
| Pages crawled | 1 |
| Audit duration | 2.3 seconds |
| Overall SEO score | 20/100 |
| Overall status | Fail |

### Metric Results

| Metric | Score | Status |
|---|---:|---|
| Title and meta description | 0/100 | Fail |
| Broken internal links | N/A | Insufficient data |
| Indexability and canonical tags | 0/100 | Fail |
| Structured data | 0/100 | Fail |
| AI crawler access | 100/100 | Pass |

### Observations

- The title and meta description metric received a low score because the page title was shorter than the configured length range.
- No internal links were available for the broken-link metric to evaluate, so that metric was excluded from the overall score.
- The indexability and structured-data checks identified issues according to the application's configured rules.
- The configured AI crawler access check passed.

The overall score was calculated using the available metrics rather than treating missing data as a zero.

## 2. Zoho

**Website:** https://www.zoho.com/

| Detail | Result |
|---|---:|
| Pages crawled | 10 |
| Audit duration | 19.3 seconds |
| Internal links checked | 103 |
| Broken internal links | 0 |
| Overall SEO score | 74/100 |
| Overall status | Warning |

### Metric Results

| Metric | Score | Status |
|---|---:|---|
| Title and meta description | 50/100 | Fail |
| Broken internal links | 100/100 | Pass |
| Indexability and canonical tags | 100/100 | Pass |
| Structured data | 10/100 | Fail |
| AI crawler access | 100/100 | Pass |

### Observations

- The crawler successfully analysed 10 pages.
- It checked 103 internal links and did not identify any broken links in this crawl.
- The title and meta description metric indicated room for improvement.
- The indexability and canonical checks passed.
- The structured-data metric received a low score based on the application's configured checks.
- The configured AI crawler access check passed.

The overall result was 74/100, with the status reported as Warning.

## 3. Comparison

| Measurement | Wikipedia | Zoho |
|---|---:|---:|
| Pages crawled | 1 | 10 |
| Audit duration | 2.3 sec | 19.3 sec |
| Overall score | 20/100 | 74/100 |
| Overall status | Fail | Warning |
| Broken links metric | N/A | 100/100 |

These two runs demonstrate that the application can analyse websites with different crawl sizes and report metric-level results alongside an overall score.

## 4. Gemini Recommendations

Gemini was enabled for both sample audits.

- The Wikipedia audit produced three recommendations.
- The Zoho audit produced three recommendations.

The recommendation module uses the audit findings to create a prioritised action list. The language model does not calculate metric scores or change the overall SEO score.

If Gemini is unavailable or returns an invalid response, the application uses its rule-based fallback.

## 5. Testing Results

The automated test suite contains 67 test cases, including parametrised cases.

All tests passed in the recorded test run.

Testing covers:

- URL validation and request handling.
- SSRF protection and private-address blocking.
- HTML parsing and SEO metric calculations.
- Crawler behaviour and redirect handling.
- `robots.txt` rules.
- Gemini retries and invalid responses.
- API and audit integration.

The tests use a local test website and mocked Gemini responses, so they can run without depending on live websites or Gemini API availability.

## 6. Observations and Limitations

- Audit results depend on the HTML returned by the target website at the time of crawling.
- The crawler analyses server-delivered HTML and does not execute JavaScript.
- A metric may be excluded from the overall score when there is insufficient data to evaluate it.
- The audit checks are based on configured rules and should be treated as an initial SEO assessment, not a complete professional SEO evaluation.
- Gemini recommendations depend on the audit findings provided to it. They should be reviewed before applying changes to a website.

## Conclusion

The sample runs demonstrate the main workflow of SEO Audit Assistant: crawling pages, extracting SEO information, calculating metric scores, producing an overall score and generating prioritised recommendations.

The project also includes automated tests for important application components, URL security and fallback behaviour.