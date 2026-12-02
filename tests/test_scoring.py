from app import config
from app.metrics import overall, _status
from app.llm import fallback_actions


def fake(score_by_key, status_by_key=None):
    status_by_key = status_by_key or {}
    return {k: {"key": k, "weight": config.WEIGHTS[k], "score": s,
                "status": status_by_key.get(k, _status(s))} for k, s in score_by_key.items()}


def test_overall_is_weighted_average():
    m = fake({"title_meta": 100, "broken_links": 0, "indexability": 100, "structured_data": 100,
              "ai_crawler_access": 100})
    # 100 total weight: everything except broken_links (25) is 100 -> 75
    assert overall(m)["score"] == 75.0


def test_overall_all_perfect_is_100_and_pass():
    m = fake({k: 100 for k in config.WEIGHTS})
    assert overall(m) == {**overall(m), "score": 100.0, "status": "pass"}


def test_weights_sum_to_100():
    assert sum(config.WEIGHTS.values()) == 100


def test_fallback_actions_skip_passing_metrics_and_rank_by_lost_points():
    m = fake({"title_meta": 100, "broken_links": 50, "indexability": 80, "structured_data": 0,
              "ai_crawler_access": 100})
    acts = fallback_actions({"metrics": m})
    assert [a["metric"] for a in acts] == ["structured_data", "broken_links", "indexability"]   # 15*100 > 25*50 > 20*20
