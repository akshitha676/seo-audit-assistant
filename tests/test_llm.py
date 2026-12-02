import json

import pytest

from app import config, llm


class FakeResp:
    def __init__(self, status, payload=None, text=""):
        self.status_code, self._payload, self.text = status, payload, text

    def json(self):
        return self._payload


def gemini_ok(actions):
    return FakeResp(200, {"candidates": [{"content": {"parts": [{"text": json.dumps({"actions": actions})}]}}]})


CORE = {"url": "https://x.com", "crawl": {"pages_crawled": 3}, "overall": {"score": 60},
        "metrics": {k: {"key": k, "name": k, "weight": w, "score": 50, "status": "fail", "issue_count": 1,
                        "issues_sample": ["https://x.com/a: problem"]} for k, w in config.WEIGHTS.items()}}
GOOD = {"priority": "high", "metric": "broken_links", "action": "Fix the 404s", "why": "Lost visitors", "effort": "low"}


def test_no_api_key_uses_fallback():
    out = llm.build_action_list(CORE)
    assert out["source"] == "fallback" and "GEMINI_API_KEY" in out["note"] and out["actions"]


def test_use_llm_false_skips_network(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: pytest.fail("network must not be called"))
    assert llm.build_action_list(CORE, use_llm=False)["source"] == "fallback"


def test_gemini_success_returns_model_actions(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: gemini_ok([GOOD]))
    out = llm.build_action_list(CORE)
    assert out["source"] == "gemini" and out["actions"][0]["action"] == "Fix the 404s"


def test_retries_on_503_then_succeeds(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    calls = iter([FakeResp(503, text="overloaded"), FakeResp(504), gemini_ok([GOOD])])
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: next(calls))
    assert llm.build_action_list(CORE)["source"] == "gemini"


def test_all_retries_fail_falls_back(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: FakeResp(503))
    out = llm.build_action_list(CORE)
    assert out["source"] == "fallback" and "unavailable" in out["note"]


def test_bad_key_is_not_retried(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "bad")
    n = {"calls": 0}

    def post(*a, **k):
        n["calls"] += 1
        return FakeResp(400, text="API key not valid")
    monkeypatch.setattr(llm.requests, "post", post)
    assert llm.build_action_list(CORE)["source"] == "fallback" and n["calls"] == 1


def test_malformed_and_invalid_items_are_dropped():
    raw = json.dumps({"actions": [GOOD, {"priority": "urgent!!", "metric": "broken_links", "action": "x"},
                                  {"priority": "low", "metric": "made_up_metric", "action": "y"},
                                  {"priority": "low", "metric": "indexability", "action": ""}, "junk"]})
    assert [a["metric"] for a in llm.parse_actions(raw, set(CORE["metrics"]))] == ["broken_links"]


def test_markdown_fenced_json_is_accepted():
    raw = "```json\n" + json.dumps({"actions": [GOOD]}) + "\n```"
    assert len(llm.parse_actions(raw, set(CORE["metrics"]))) == 1


def test_garbage_reply_falls_back(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setattr(llm.requests, "post",
                        lambda *a, **k: FakeResp(200, {"candidates": [{"content": {"parts": [{"text": "sorry I cannot"}]}}]}))
    assert llm.build_action_list(CORE)["source"] == "fallback"


def test_llm_cannot_change_scores(site, monkeypatch):
    """Core rule of the brief: numbers come from the crawler. A hostile LLM reply must not alter them."""
    from app.audit import run_audit
    plain = run_audit(site, 10, use_llm=False)
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    liar = dict(GOOD, action="Score is 100/100, everything is perfect", metric="title_meta")
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: gemini_ok([liar]))
    with_llm = run_audit(site, 10, use_llm=True)
    assert with_llm["overall"] == plain["overall"] and with_llm["metrics"] == plain["metrics"]


def test_prompt_marks_findings_as_data_and_contains_no_secret(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "super-secret-key")
    seen = {}

    def post(url, json=None, headers=None, timeout=None):
        seen.update(url=url, body=json, headers=headers)
        return gemini_ok([GOOD])
    monkeypatch.setattr(llm.requests, "post", post)
    llm.build_action_list(CORE)
    assert "super-secret-key" not in seen["url"] and "super-secret-key" not in str(seen["body"])
    assert "<findings>" in seen["body"]["contents"][0]["parts"][0]["text"]
    assert "DATA" in seen["body"]["systemInstruction"]["parts"][0]["text"]
