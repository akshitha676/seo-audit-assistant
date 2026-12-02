"""The five metrics and the overall score.
All metric calculations are deterministic. Gemini is not involved here.
"""

from app import config
from app.crawler import CrawlResult, RobotsInfo


INFO = {
    "title_meta": {
        "name": "Title tag and meta description",
        "why_it_matters": (
            "The title and description are the ad copy for your page "
            "in Google results. Missing or badly sized ones may be "
            "rewritten or truncated."
        ),
        "how_measured": (
            "Per crawled HTML page: title must be "
            f"{config.TITLE_RANGE[0]}-{config.TITLE_RANGE[1]} characters "
            "and meta description must be "
            f"{config.META_RANGE[0]}-{config.META_RANGE[1]} characters. "
            "Score = percentage of pages passing."
        ),
        "good_bad": (
            "Good: every page passes. Bad: missing or incorrectly sized "
            "titles and descriptions."
        ),
    },

    "broken_links": {
        "name": "Broken internal links",
        "why_it_matters": (
            "Broken links negatively affect user experience and "
            "waste search engine crawl resources."
        ),
        "how_measured": (
            "Internal links are requested and checked. HTTP 4xx/5xx "
            "responses or failed requests count as broken. "
            f"Score = 100 minus {config.BROKEN_LINK_PENALTY} "
            "per broken link."
        ),
        "good_bad": (
            "Good: zero broken links among checked links. "
            "Bad: broken links detected. If no links are checked, "
            "the result is insufficient data."
        ),
    },

    "indexability": {
        "name": "Indexability and canonical tags",
        "why_it_matters": (
            "Noindex directives can prevent search engines from "
            "indexing pages. Canonical tags help identify the "
            "preferred page URL."
        ),
        "how_measured": (
            "Checks noindex directives and canonical tag presence. "
            "Score = percentage of pages passing."
        ),
        "good_bad": (
            "Good: pages are indexable and have canonical tags. "
            "Bad: unintended noindex directives or missing canonicals."
        ),
    },

    "structured_data": {
        "name": "Structured data (JSON-LD schema.org)",
        "why_it_matters": (
            "Structured data helps search engines understand "
            "the content and context of pages."
        ),
        "how_measured": (
            "Checks JSON-LD script blocks for valid JSON "
            "containing an @type property."
        ),
        "good_bad": (
            "Good: valid structured data is present. "
            "Bad: missing or invalid JSON-LD."
        ),
    },

    "ai_crawler_access": {
        "name": "AI search crawler access (robots.txt)",
        "why_it_matters": (
            "Robots.txt controls whether specified crawlers "
            "can access website content."
        ),
        "how_measured": (
            "Checks robots.txt permissions for configured "
            "AI answer and search bots."
        ),
        "good_bad": (
            "Good: answer and search bots are allowed. "
            "Bad: relevant bots are unintentionally blocked."
        ),
    },
}


def _status(score: float) -> str:
    return (
        "pass" if score >= config.PASS_AT
        else "warn" if score >= config.WARN_AT
        else "fail"
    )


def _pct(passed: int, total: int) -> float:
    return round(100 * passed / total, 1) if total else 0.0


def _shorten(text: str, n: int = 90) -> str:
    return text if len(text) <= n else text[:n - 1] + "…"


def title_meta(pages) -> dict:
    rows, issues = [], []

    for p in pages:
        d = p.data

        t_ok = (
            bool(d["title"])
            and config.TITLE_RANGE[0]
            <= d["title_length"]
            <= config.TITLE_RANGE[1]
        )

        m_ok = (
            bool(d["meta_description"])
            and config.META_RANGE[0]
            <= d["meta_length"]
            <= config.META_RANGE[1]
        )

        problems = []

        if not d["title"]:
            problems.append("title missing")
        elif not t_ok:
            problems.append(
                f"title length {d['title_length']} "
                f"(needs {config.TITLE_RANGE[0]}-{config.TITLE_RANGE[1]})"
            )

        if not d["meta_description"]:
            problems.append("meta description missing")
        elif not m_ok:
            problems.append(
                f"meta description length {d['meta_length']} "
                f"(needs {config.META_RANGE[0]}-{config.META_RANGE[1]})"
            )

        rows.append({
            "url": p.url,
            "title": d["title"],
            "title_length": d["title_length"],
            "title_ok": t_ok,
            "meta_description": d["meta_description"],
            "meta_length": d["meta_length"],
            "meta_ok": m_ok,
            "pass": t_ok and m_ok,
        })

        issues += [f"{p.url}: {x}" for x in problems]

    passed = sum(r["pass"] for r in rows)

    return {
        "score": _pct(passed, len(rows)),
        "details": {
            "pages": rows,
            "pages_passing": passed,
            "pages_total": len(rows),
        },
        "issues": issues,
    }


def broken_links(crawl: CrawlResult) -> dict:
    broken = []

    for url, sources in crawl.link_sources.items():

        if url not in crawl.link_status:
            continue

        code, err = crawl.link_status[url]

        if code is None or code >= 400:
            broken.append({
                "url": url,
                "status": code,
                "error": err,
                "found_on": sorted(sources)[:10],
                "found_on_count": len(sources),
                "may_be_bot_protection": code in (401, 403, 429),
            })

    broken.sort(key=lambda b: b["url"])

    checked = len([
        u for u in crawl.link_sources
        if u in crawl.link_status
    ])

    # Do not award 100 when no links were actually checked.
    if checked == 0:
        score = None
    else:
        score = max(
            0,
            100 - config.BROKEN_LINK_PENALTY * len(broken)
        )

    issues = [
        f"{b['url']} -> {b['status'] or b['error']} "
        f"(found on {b['found_on'][0]})"
        for b in broken
    ]

    return {
        "score": float(score) if score is not None else None,
        "details": {
            "broken": broken,
            "broken_count": len(broken),
            "internal_links_checked": checked,
            "skipped_by_robots": crawl.skipped_by_robots,
            "not_checked_over_limit": crawl.unchecked_links,
        },
        "issues": issues,
    }


def indexability(pages) -> dict:
    rows, issues = [], []

    for p in pages:
        d = p.data
        problems = []

        if d["noindex"]:
            problems.append("noindex directive")

        if not d["canonical"]:
            problems.append("no canonical tag")

        rows.append({
            "url": p.url,
            "noindex": d["noindex"],
            "canonical": d["canonical"],
            "canonical_points_elsewhere": (
                bool(d["canonical"])
                and d["canonical"].rstrip("/")
                != p.url.rstrip("/")
            ),
            "pass": not problems,
        })

        issues += [f"{p.url}: {x}" for x in problems]

    passed = sum(r["pass"] for r in rows)

    return {
        "score": _pct(passed, len(rows)),
        "details": {
            "pages": rows,
            "pages_passing": passed,
            "pages_total": len(rows),
        },
        "issues": issues,
    }


def structured_data(pages) -> dict:
    rows, issues, types = [], [], set()

    for p in pages:
        d = p.data

        ok = d["jsonld_valid_blocks"] > 0
        types |= set(d["jsonld_types"])

        rows.append({
            "url": p.url,
            "types": d["jsonld_types"],
            "invalid_blocks": d["jsonld_invalid_blocks"],
            "pass": ok,
        })

        if not ok:
            message = (
                "JSON-LD present but invalid / no @type"
                if d["jsonld_invalid_blocks"]
                else "no JSON-LD structured data"
            )
            issues.append(f"{p.url}: {message}")

    passed = sum(r["pass"] for r in rows)

    return {
        "score": _pct(passed, len(rows)),
        "details": {
            "pages": rows,
            "pages_passing": passed,
            "pages_total": len(rows),
            "types_seen": sorted(types),
        },
        "issues": issues,
    }


def ai_crawler_access(start_url: str, robots: RobotsInfo) -> dict:
    answer = {
        b: robots.allows(b, start_url)
        for b in config.AI_ANSWER_BOTS
    }

    training = {
        b: robots.allows(b, start_url)
        for b in config.AI_TRAINING_BOTS
    }

    allowed = sum(answer.values())

    issues = [
        f"robots.txt blocks {b}, so it cannot cite this site in answers"
        for b, ok in answer.items()
        if not ok
    ]

    return {
        "score": _pct(allowed, len(answer)),
        "details": {
            "robots_txt_status": robots.status,
            "robots_note": robots.note,
            "answer_bots": answer,
            "training_bots_not_scored": training,
        },
        "issues": issues,
    }


def compute_all(
    start_url: str,
    crawl: CrawlResult,
    robots: RobotsInfo
) -> dict:

    pages = crawl.parsed_pages

    raw = {
        "title_meta": title_meta(pages),
        "broken_links": broken_links(crawl),
        "indexability": indexability(pages),
        "structured_data": structured_data(pages),
        "ai_crawler_access": ai_crawler_access(start_url, robots),
    }

    metrics = {}

    for key, m in raw.items():

        if m["score"] is None:
            status = "insufficient_data"

        elif key == "broken_links":
            status = (
                "pass"
                if m["details"]["broken_count"] == 0
                else "fail"
            )

        else:
            status = _status(m["score"])

        metrics[key] = {
            "key": key,
            **INFO[key],
            "weight": config.WEIGHTS[key],
            "score": m["score"],
            "status": status,
            "details": m["details"],
            "issues_sample": [
                _shorten(i, 160)
                for i in m["issues"][:5]
            ],
            "issue_count": len(m["issues"]),
        }

    return metrics


def overall(metrics: dict) -> dict:

    # Exclude metrics for which no reliable score is available.
    available = {
        key: m
        for key, m in metrics.items()
        if m["score"] is not None
    }

    excluded = [
        key
        for key, m in metrics.items()
        if m["score"] is None
    ]

    total_weight = sum(
        m["weight"]
        for m in available.values()
    )

    if total_weight == 0:
        return {
            "score": None,
            "status": "insufficient_data",
            "weights": config.WEIGHTS,
            "excluded_metrics": excluded,
            "formula": "No metrics available for scoring",
        }

    score = sum(
        m["weight"] * m["score"]
        for m in available.values()
    ) / total_weight

    score = round(score, 1)

    return {
        "score": score,
        "status": _status(score),
        "weights": config.WEIGHTS,
        "excluded_metrics": excluded,
        "formula": (
            "Weighted average of available metric scores; "
            "metrics with insufficient data are excluded."
        ),
    }