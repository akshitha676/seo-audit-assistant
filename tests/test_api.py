import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_valid_request_returns_structured_audit(site):
    r = client.post("/audit", json={"url": site, "max_pages": 10, "use_llm": False})
    assert r.status_code == 200
    body = r.json()
    assert set(body) >= {"url", "overall", "metrics", "action_list", "crawl"}
    assert len(body["metrics"]) == 5
    assert body["action_list"]["source"] == "fallback"          # LLM off -> rule-based list
    assert all(a["metric"] in body["metrics"] for a in body["action_list"]["actions"])


@pytest.mark.parametrize("payload,field", [
    ({}, "url"),
    ({"url": "https://x.com", "max_pages": 0}, "max_pages"),
    ({"url": "https://x.com", "max_pages": 101}, "max_pages"),
    ({"url": "https://x.com", "max_pages": "many"}, "max_pages"),
    ({"ulr": "https://x.com"}, "ulr"),                          # typo in field name
])
def test_invalid_body_gives_422_with_field_name(payload, field):
    r = client.post("/audit", json=payload)
    assert r.status_code == 422
    err = r.json()["error"]
    assert err["code"] == "invalid_request" and any(d["field"] == field for d in err["details"])


@pytest.mark.parametrize("url", ["ftp://example.com", "not a url", "", "http://user:pw@example.com"])
def test_invalid_url_gives_400(url):
    r = client.post("/audit", json={"url": url})
    assert r.status_code == 400 and r.json()["error"]["code"] == "invalid_url"


def test_private_address_blocked_with_400(monkeypatch):
    monkeypatch.delenv("ALLOW_PRIVATE_HOSTS", raising=False)
    r = client.post("/audit", json={"url": "http://169.254.169.254/latest/meta-data"})
    assert r.status_code == 400 and "private" in r.json()["error"]["message"]


def test_unreachable_site_gives_502():
    r = client.post("/audit", json={"url": "http://127.0.0.1:9", "use_llm": False})   # nothing listens on :9
    assert r.status_code == 502 and r.json()["error"]["code"] == "fetch_failed"


def test_non_json_start_page_gives_502(site):
    r = client.post("/audit", json={"url": site + "/file.pdf", "use_llm": False})
    assert r.status_code == 502 and "HTML" in r.json()["error"]["message"]


def test_homepage_and_health():
    assert client.get("/health").json() == {"status": "ok"}
    assert "SEO Audit Assistant" in client.get("/").text
