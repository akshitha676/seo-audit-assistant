# AI_USAGE

## Tools used and purpose

- **Claude:** Helped draft initial versions of parts of the crawler, metrics, API, tests, and documentation. I reviewed and modified the generated suggestions.
- **ChatGPT:** Used to understand the assignment, debug errors, review implementation decisions, and improve documentation.
- **Gemini API:** Integrated into the application to turn audit findings into a prioritised action list. It does not inspect raw HTML or calculate metric values and scores.
- **Google Gemini:** Also used for technical guidance during development.

## Where AI was wrong or gave a poor answer

1. **Incorrect test expectation:** A generated test expected broken links to rank above structured data in the fallback action list. Running `pytest` exposed the failure. I checked the weighted ranking manually, found that the test expectation was wrong, and corrected it.
2. **A test that could not fail:** An integration test expected five crawled pages, but the correct result was four because `/redirect` duplicated `/about` and the PDF was not HTML. I also found an assertion that was always true. I corrected both and deliberately introduced errors to confirm the tests detected them.
3. **Unverifiable Gemini model name:** An AI suggestion used a model ID I could not verify directly. Instead of relying on it as a fixed value, I made the model configurable through `GEMINI_MODEL`.
4. **Generated code and recommendations needed checking:** AI-generated suggestions were not treated as automatically correct. I reviewed the implementation, ran the application and tests, and checked the resulting audit behaviour. For example, the supplied `some-site.com` audit clearly identifies when the API key is absent and the rule-based fallback is used.

## One part I checked without AI

I independently checked SEO metadata using Firefox Developer Tools. On the Zoho homepage, `document.title.length` returned 42 characters. On Wikipedia, I checked the meta description with JavaScript and obtained a length of 130 characters. I did this to verify the browser's actual metadata rather than relying only on generated code or explanations.

## What I would improve with one more day

- Add JavaScript-rendered page support using Playwright.
- Improve recommendation prioritisation by considering page importance.
- Validate structured-data types and properties against page types.
- Add caching and audit history.
- Add API authentication and rate limiting.
