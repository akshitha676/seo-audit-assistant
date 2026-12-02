# AI_USAGE

## Tools and what for

- **Claude:** Used during development for initial drafts of the crawler, metrics, API, tests and documentation. I reviewed and modified the suggestions.
- **ChatGPT:** Used to understand requirements, debug errors, review implementation and improve documentation.
- **Gemini API:** Used inside the application to generate prioritised recommendations from crawler findings. It does not analyse raw HTML or calculate SEO scores. Those are handled by the application.
- **Google Gemini:** Also used for technical guidance during development.

## Where the AI was wrong or poor

1. **A test with the wrong expectation:** A generated test expected broken links to rank above structured data in the fallback action list. Running pytest exposed the failure. After checking the calculations manually, I found that the test expectation was incorrect and fixed it.

2. **A test that could not fail:** An integration test expected five crawled pages, but the correct result was four because `/redirect` duplicated `/about` and the PDF was not HTML. Another assertion was always true. I identified and corrected both issues, then deliberately introduced errors to confirm that the tests detected them.

3. **Unverifiable Gemini model name:** An AI suggestion used a model ID that I could not verify directly. I made the model configurable through `GEMINI_MODEL` instead of hardcoding it.

4. **Generated suggestions needed verification:** AI-generated code and recommendations were not always reliable. I checked the implementation by running the application, executing tests and reviewing the results.

## One part I checked without AI

I independently checked SEO metadata using Firefox Developer Tools. On the Zoho homepage, `document.title.length` returned 42 characters. On Wikipedia, I checked the meta description using JavaScript and got a length of 130 characters. I performed these checks to verify the actual metadata directly in the browser rather than relying only on AI-generated code.

## With one more day

- Add JavaScript-rendered page support using Playwright.
- Improve prioritisation by considering page importance.
- Validate structured data against page types.
- Add caching and audit history.
- Add API authentication and rate limiting.