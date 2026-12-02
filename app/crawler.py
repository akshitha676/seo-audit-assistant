"""Breadth-first crawl of ONE site, then a status check of every internal link we found."""
import time
from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from urllib.parse import urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

from app import config
from app.fetcher import Fetcher, HTML_TYPES
from app.parser import parse_page


def normalize_url(url: str) -> str:
    """Canonical form used for de-duplication: lowercase scheme/host, no fragment,
    no default port, empty path -> '/'. Trailing slashes and query strings are kept
    because servers may treat them as different pages."""
    p = urlsplit(url)
    host = (p.hostname or "").lower()
    port = f":{p.port}" if p.port and (p.scheme, p.port) not in {("http", 80), ("https", 443)} else ""
    return urlunsplit((p.scheme.lower(), host + port, p.path or "/", p.query, ""))


def site_key(url: str) -> str:
    """'www.example.com' and 'example.com' are the same site; 'blog.example.com' is not."""
    host = (urlsplit(url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


@dataclass
class RobotsInfo:
    status: int | None = None          # HTTP status of /robots.txt, None if unreachable
    parser: RobotFileParser | None = None   # None = no usable rules = everything allowed
    note: str = ""

    def allows(self, agent: str, url: str) -> bool:
        return True if self.parser is None else self.parser.can_fetch(agent, url)


def load_robots(start_url: str, fetcher: Fetcher) -> RobotsInfo:
    p = urlsplit(start_url)
    res = fetcher.fetch(f"{p.scheme}://{p.netloc}/robots.txt", body_types=("text",))
    if res.status == 200 and res.body is not None:
        parser = RobotFileParser()
        parser.parse(res.body.decode("utf-8", "replace").splitlines())
        return RobotsInfo(200, parser, "robots.txt found")
    # RFC 9309: a 4xx means 'no robots file' -> everything allowed. We treat 5xx / network
    # errors the same way but say so, rather than silently pretending it was fine.
    note = ("no robots.txt (404) - all crawlers allowed by default" if res.status and res.status < 500
            else f"robots.txt unreachable ({res.error or res.status}) - assumed allowed")
    return RobotsInfo(res.status, None, note)


@dataclass
class Page:
    url: str                    # final URL after redirects
    status: int | None
    data: dict | None = None    # parsed page facts, only for successful HTML pages
    error: str | None = None


@dataclass
class CrawlResult:
    start_url: str
    pages: list = field(default_factory=list)
    link_status: dict = field(default_factory=dict)    # url -> (status, error)
    link_sources: dict = field(default_factory=dict)   # url -> set of pages it was found on
    skipped_by_robots: list = field(default_factory=list)
    unchecked_links: int = 0
    truncated: bool = False

    @property
    def parsed_pages(self):
        return [p for p in self.pages if p.data is not None]


def crawl(start_url: str, fetcher: Fetcher, robots: RobotsInfo, max_pages: int,
          delay: float | None = None) -> CrawlResult:
    delay = config.CRAWL_DELAY if delay is None else delay
    deadline = time.monotonic() + config.TIME_BUDGET_SECONDS
    result = CrawlResult(start_url)
    sources = defaultdict(set)
    status = {}                       # normalized url -> (status, error)
    start = normalize_url(start_url)
    queue, seen, crawled_finals, skipped = deque([start]), {start}, set(), set()
    host_key = None                   # decided after the first fetch (start URL may redirect)

    while queue and len(result.pages) < max_pages:
        if time.monotonic() > deadline:
            result.truncated = True
            break
        url = queue.popleft()
        if not robots.allows(config.ROBOTS_TOKEN, url):
            skipped.add(url)
            continue
        res = fetcher.fetch(url, body_types=HTML_TYPES)
        status[url] = (res.status, res.error)
        final = normalize_url(res.final_url)
        if host_key is None:
            host_key = site_key(final)   # 'old-brand.com' -> 'new-brand.com' is followed
        if site_key(final) != host_key:
            continue                      # redirected off-site: not our page to audit
        if final in crawled_finals:       # two URLs redirecting to the same page: count once
            continue
        crawled_finals.add(final)
        seen.add(final)
        page = Page(final, res.status, error=res.error)
        if res.status == 200 and res.body is not None and res.is_html:
            page.data = parse_page(res.body, final, res.headers)
            for link in page.data["links"]:
                link = normalize_url(link)
                if site_key(link) != host_key:
                    continue              # external link: out of scope (brief says *internal*)
                sources[link].add(final)
                if link not in seen:
                    seen.add(link)
                    queue.append(link)
        result.pages.append(page)
        if delay:
            time.sleep(delay)

    # Every internal link found but not fetched above still needs a status check.
    pending = [u for u in seen if u not in status and u not in skipped]
    allowed = []
    for u in pending:
        (allowed if robots.allows(config.ROBOTS_TOKEN, u) else result.skipped_by_robots).append(u)
    result.unchecked_links = max(0, len(allowed) - config.MAX_EXTRA_LINK_CHECKS)
    allowed = allowed[:config.MAX_EXTRA_LINK_CHECKS]

    def check(u):
        r = fetcher.fetch(u)             # status only, no body download
        return u, (r.status, r.error)

    with ThreadPoolExecutor(max_workers=config.LINK_CHECK_WORKERS) as pool:
        for u, outcome in pool.map(check, allowed):
            status[u] = outcome

    result.skipped_by_robots = sorted(set(result.skipped_by_robots) | skipped)
    result.link_status = status
    result.link_sources = {u: s for u, s in sources.items()}
    return result
