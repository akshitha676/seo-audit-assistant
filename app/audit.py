"""Orchestrator: validate -> robots.txt -> crawl -> metrics -> score -> LLM action list."""
import time
from datetime import datetime, timezone

from app import config
from app.crawler import crawl, load_robots
from app.fetcher import Fetcher
from app.llm import build_action_list
from app.metrics import compute_all, overall
from app.security import validate_target_url


class AuditError(Exception):
    """The audit could not run (e.g. site unreachable). Message is safe to show."""


def run_audit(raw_url: str, max_pages: int = config.DEFAULT_MAX_PAGES, use_llm: bool = True,
              fetcher: Fetcher | None = None) -> dict:
    url = validate_target_url(raw_url)            # raises InvalidURL
    max_pages = max(1, min(max_pages, config.HARD_MAX_PAGES))
    fetcher = fetcher or Fetcher()
    started = time.monotonic()

    robots = load_robots(url, fetcher)
    result = crawl(url, fetcher, robots, max_pages)
    if not result.pages or result.pages[0].status is None:
        err = result.pages[0].error if result.pages else "the start page is blocked by robots.txt"
        raise AuditError(f"Could not fetch {url}: {err}")
    if not result.parsed_pages:
        first = result.pages[0]
        raise AuditError(f"{url} did not return an HTML page (HTTP {first.status}); nothing to audit")

    metrics = compute_all(url, result, robots)
    core = {
        "url": url,
        "audited_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "crawl": {"pages_crawled": len(result.parsed_pages), "pages_requested_limit": max_pages,
                  "stopped_early_on_time_budget": result.truncated,
                  "pages_not_audited": [{"url": p.url, "status": p.status, "error": p.error}
                                        for p in result.pages if p.data is None],
                  "duration_seconds": round(time.monotonic() - started, 1)},
        "overall": overall(metrics),
        "metrics": metrics,
    }
    core["action_list"] = build_action_list(core, use_llm=use_llm)
    core["note"] = ("Scores and metric values are computed by the crawler. "
                    "Only 'action_list' is written by the LLM (see its 'source' field).")
    return core
