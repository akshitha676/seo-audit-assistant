# DECISIONS

## Assumptions and Why I Made Them

1. **Internal links:** I treated links from the same website as internal, ignoring the `www` difference. Subdomains such as `blog.example.com` are treated as external. I chose this to keep the crawling logic simple and consistent.

2. **Static HTML:** I decided to support static HTML pages instead of using a browser automation tool. Since I had limited development time, this was a practical choice. It also means JavaScript-rendered content may not be included in the audit.

3. **Crawl limits:** The crawler checks 25 pages by default and allows a maximum of 100 pages. I added a 0.25-second delay between requests and a two-minute time limit to avoid sending too many requests to a website.

4. **robots.txt:** The crawler checks the website's `robots.txt` rules. If a URL is disallowed, it is marked as skipped instead of being crawled.

5. **Broken links:** I consider a link broken if its final response is a 4xx or 5xx status code, or if it cannot be reached because of a timeout, DNS error or redirect loop. Redirects are followed and one retry is allowed. Status codes 401, 403 and 429 are also counted, although they may indicate that the website is blocking automated requests.

6. **Title and description length:** I count characters after removing extra whitespace and decoding HTML entities. The accepted ranges are 30–60 characters for titles and 70–160 for meta descriptions.

7. **Overall SEO score:** I calculate the score using a weighted average of five metrics: title and meta description (25%), broken links (25%), indexability (20%), structured data (15%) and AI crawler access (15%). Each broken link reduces its metric score by 10 points.

8. **URL format:** If a user enters a website without specifying `http` or `https`, the application assumes HTTPS.

9. **URL security:** I added checks to prevent requests to private and internal IP addresses. This is important because users can submit any URL for auditing, which could otherwise create an SSRF security risk.

10. **Handling website content:** I treat the content collected from websites as untrusted input. The frontend displays it using `textContent`, and the findings sent to Gemini are placed inside `<findings>` tags with instructions to treat the content as data.

## Decisions Where the Brief Was Not Clear

- The brief mentioned two mandatory metrics and three additional metrics. I included exactly five metrics in total.
- Since the audit is performed on multiple pages, I calculate each metric at the website level based on the percentage of pages that pass. A score of 90 or above is considered a pass, while 60–89 is a warning.
- For broken links, I kept the rule that even one broken link results in a failure.
- I did not use a database because it was not required for the main functionality.
- For AI search engine access, I included bots such as OAI-SearchBot, ChatGPT-User, PerplexityBot, Claude-SearchBot and Googlebot. I also report training-related bots separately because allowing or blocking them is a website owner's choice.
- The three additional metrics I selected were indexability and canonical tags, structured data using JSON-LD, and AI crawler access. I did not include H1 tags, image alt text, page speed or `llms.txt` because I wanted to focus on the checks I considered more useful for this version.

## Three Things I Would Improve

1. **Scoring weights:** I selected the weights and the 10-point penalty for broken links based on my own judgement. With more time, I would compare them against real website performance data.

2. **Page importance:** Currently, every page has the same importance in the overall score. In reality, a pricing page may be more important than a less frequently visited page. I would like to improve this by considering page importance.

3. **Structured data:** Currently, the check focuses on whether valid JSON-LD is present. It does not verify whether the schema type is appropriate for the page or whether all required fields are included. This is something I would improve in a future version.