# Results and Observations

## Selected website

**Primary website:** [Zoho](https://www.zoho.com/)

I selected Zoho because it is a real product-company website with multiple accessible HTML pages. It provides a useful target for checking whether the application can crawl beyond a single landing page and report page-level SEO findings across a larger site.

I also ran a smaller edge-case audit against [Wikipedia](https://www.wikipedia.org/) to observe how the application handles a crawl with only one page and insufficient internal-link data.

The results below are records of individual runs, not claims about the websites' current SEO state. Website content, availability, and crawl behaviour can change, so a later run may produce different results.

## 1. Zoho audit

**Website:** https://www.zoho.com/

| Detail | Result |
|---|---:|
| Pages crawled | 10 |
| Audit duration | 19.3 seconds |
| Internal links checked | 103 |
| Broken internal links | 0 |
| Overall SEO score | 74/100 |
| Overall status | Warning |

### Metric results

| Metric | Score | Status |
|---|---:|---|
| Title and meta description | 50/100 | Fail |
| Broken internal links | 100/100 | Pass |
| Indexability and canonical tags | 100/100 | Pass |
| Structured data | 10/100 | Fail |
| AI crawler access | 100/100 | Pass |

### Observations

- The crawler analysed 10 pages and checked 103 internal links without identifying a broken link in this run.
- The title/meta metric indicated that some crawled pages did not meet the configured title and description length rules.
- The indexability and canonical checks passed for the crawled pages.
- The structured-data score was low under the application's configured rule, which checks for valid JSON-LD containing an `@type`.
- The configured AI crawler access check passed.
- The overall score was 74/100, reported as Warning.

## 2. Wikipedia audit

**Website:** https://www.wikipedia.org/

| Detail | Result |
|---|---:|
| Pages crawled | 1 |
| Audit duration | 2.3 seconds |
| Overall SEO score | 20/100 |
| Overall status | Fail |

### Metric results

| Metric | Score | Status |
|---|---:|---|
| Title and meta description | 0/100 | Fail |
| Broken internal links | N/A | Insufficient data |
| Indexability and canonical tags | 0/100 | Fail |
| Structured data | 0/100 | Fail |
| AI crawler access | 100/100 | Pass |

### Observations

- The title/meta metric scored zero under the configured length rule because the page title was shorter than the accepted range.
- There were no internal links available for the broken-link metric to evaluate. The metric was therefore excluded from the overall score rather than treated as a perfect score.
- The indexability and structured-data checks failed according to the application's configured rules.
- The configured AI crawler access check passed.
- The overall score was calculated from the metrics with available data.

## 3. Comparison

| Measurement | Zoho | Wikipedia |
|---|---:|---:|
| Pages crawled | 10 | 1 |
| Audit duration | 19.3 sec | 2.3 sec |
| Overall score | 74/100 | 20/100 |
| Overall status | Warning | Fail |
| Broken-links metric | 100/100 | N/A |

These runs demonstrate that the application can report results for different crawl sizes, including a case where a metric cannot be evaluated because there is insufficient data.

## 4. Additional audit output supplied

The following separate audit output was supplied during project review. Its domain is shown as `some-site.com`; this section records the values in that supplied report and does not treat it as the Zoho or Wikipedia run.

**Audit timestamp:** 2026-12-02 13:46:22 UTC  
**Pages crawled:** 4  
**Overall SEO score:** 65.0/100 — Warning

| Metric | Weight | Score | Status | Reported issues |
|---|---:|---:|---|---:|
| Title tag and meta description | 25% | 50/100 | Fail | 3 |
| Broken internal links | 25% | 10/100 | Fail | 9 |
| Indexability and canonical tags | 20% | 100/100 | Pass | 0 |
| Structured data (JSON-LD) | 15% | 100/100 | Pass | 0 |
| AI search crawler access | 15% | 100/100 | Pass | 0 |

### Main findings in the supplied run

- The About page title was 21 characters, below the configured 30–60 character range.
- The Contact Us page title was 4 characters, and its meta description was 33 characters, both below the configured ranges.
- Nine internal links were reported as inaccessible: some returned HTTP 403, while others produced SSL connection errors.
- Indexability/canonical, structured-data, and AI search crawler access checks passed in this run.
- The rule-based fallback generated two prioritised actions because `GEMINI_API_KEY` was not set.

**Interpretation:** A 403 response or SSL connection failure means the automated checker could not access the destination under its request conditions. It does not always prove that a normal visitor cannot open the destination. The current implementation nevertheless counts final 4xx/5xx responses and failed requests as broken/inaccessible links, as documented in `DECISIONS.md`.

## 5. Recommendations and LLM behaviour

The application uses the audit findings to produce a prioritised action list. Python calculates all metric values and the overall score; Gemini is only asked to convert the findings into actions.

For the recorded Zoho and Wikipedia sample runs, Gemini was enabled and produced three recommendations for each run. In the separately supplied `some-site.com` run, the report explicitly states that `GEMINI_API_KEY` was not set and that the rule-based fallback was used.

The fallback ranks non-passing metrics using their weighted impact and ignores metrics whose score is unavailable. Recommendations should still be reviewed by a marketer before implementation.

## 6. Automated testing

The recorded automated test suite contains **67 test cases, including parametrised cases**, and all tests passed in the recorded run.

The documented tests use a local test website and mocked Gemini responses. Coverage includes:

- URL validation and request handling.
- SSRF protection and private-address blocking.
- HTML parsing and SEO metric calculations.
- Crawler behaviour and redirect handling.
- `robots.txt` rules.
- Gemini retries and invalid responses.
- API and audit integration.

This allows the test suite to run without depending on live websites or Gemini API availability.

## 7. Limitations

- Results depend on the HTML and HTTP responses returned by a website at the time of the audit.
- The crawler analyses server-delivered HTML and does not execute JavaScript.
- A metric with insufficient data is excluded from the overall weighted average.
- The broken-link rule also counts request failures and may count bot-protection responses such as 403 as inaccessible.
- The structured-data metric checks for valid JSON-LD with an `@type`; it does not fully validate schema suitability or all required properties.
- The audit uses configured rules and weights and should be treated as an initial SEO assessment, not a complete professional SEO evaluation.
- Gemini recommendations depend on the findings supplied to it and should be reviewed before applying changes.

## Conclusion

The recorded runs demonstrate the main workflow of SEO Audit Assistant: crawling pages, extracting SEO information, calculating metric scores, producing an overall score, and generating prioritised recommendations. The project also includes automated tests for important application components, URL security, crawler behaviour, and recommendation fallback handling.
