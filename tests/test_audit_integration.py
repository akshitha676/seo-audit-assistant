"""End-to-end crawl of the local fixture site (see conftest.py for what is wrong with it)."""
import pytest

from app.audit import AuditError, run_audit


@pytest.fixture(scope="module")
def report(site):
    # module scope can't use the function-scoped monkeypatch fixture, so use a context manager
    from app import config
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("ALLOW_PRIVATE_HOSTS", "1")
        mp.setattr(config, "CRAWL_DELAY", 0)
        mp.setattr(config, "RETRY_SLEEP", 0)
        mp.delenv("GEMINI_API_KEY", raising=False)
        return run_audit(site, max_pages=25, use_llm=False)


def by_url(rows, suffix):
    return next(r for r in rows if r["url"].endswith(suffix))


def test_all_five_metrics_and_overall_present(report):
    assert set(report["metrics"]) == {"title_meta", "broken_links", "indexability", "structured_data",
                                      "ai_crawler_access"}
    assert 0 <= report["overall"]["score"] <= 100


def test_broken_links_found_with_source_page(report):
    broken = {b["url"].rsplit("/", 1)[1]: b for b in report["metrics"]["broken_links"]["details"]["broken"]}
    assert set(broken) == {"missing", "server-error", "loop"}
    assert broken["missing"]["status"] == 404 and len(broken["missing"]["found_on"]) == 2   # / and /about
    assert broken["server-error"]["status"] == 500 and broken["server-error"]["found_on"][0].endswith("/about")
    assert broken["loop"]["status"] is None and "redirect" in broken["loop"]["error"]       # edge: loop ends
    assert report["metrics"]["broken_links"]["status"] == "fail"
    assert report["metrics"]["broken_links"]["score"] == 70.0


def test_title_meta_rules_and_boundaries(report):
    rows = report["metrics"]["title_meta"]["details"]["pages"]
    assert by_url(rows, "/about")["title_ok"] is False and by_url(rows, "/about")["meta_description"] is None
    pricing = by_url(rows, "/pricing")
    assert pricing["title_length"] == 61 and pricing["title_ok"] is False     # 61 just over the limit
    assert pricing["meta_length"] == 70 and pricing["meta_ok"] is True         # 70 exactly on the limit


def test_noindex_and_missing_canonical_detected(report):
    rows = report["metrics"]["indexability"]["details"]["pages"]
    assert by_url(rows, "/noindex")["noindex"] is True
    assert by_url(rows, "/about")["pass"] is False


def test_structured_data_valid_vs_invalid_json(report):
    rows = report["metrics"]["structured_data"]["details"]["pages"]
    assert rows[0]["types"] == ["Organization"]
    assert by_url(rows, "/pricing")["pass"] is False and by_url(rows, "/pricing")["invalid_blocks"] == 1


def test_robots_txt_respected_by_crawler_and_ai_bots_checked(report):
    crawled = {r["url"] for r in report["metrics"]["title_meta"]["details"]["pages"]}
    assert not any("/secret/" in u for u in crawled)                           # our UA is disallowed there
    assert any("/secret/page" in u for u in report["metrics"]["broken_links"]["details"]["skipped_by_robots"])
    bots = report["metrics"]["ai_crawler_access"]["details"]["answer_bots"]
    assert bots["PerplexityBot"] is False and bots["OAI-SearchBot"] is True
    assert report["metrics"]["ai_crawler_access"]["score"] == 80.0


def test_redirect_counts_once_non_html_skipped_external_ignored(report):
    urls = [r["url"] for r in report["metrics"]["title_meta"]["details"]["pages"]]
    assert len(urls) == len(set(urls))                      # /redirect -> /about is not double counted
    assert report["crawl"]["pages_crawled"] == 4            # /, /about, /pricing, /noindex
    not_audited = {p["url"].rsplit("/", 1)[1] for p in report["crawl"]["pages_not_audited"]}
    assert "file.pdf" in not_audited                        # a PDF has no title/meta: not scored as HTML
    assert "example.org" not in str(report["metrics"]["broken_links"])   # external links out of scope
