import pytest

from app.security import InvalidURL, normalize_input_url, validate_target_url


@pytest.mark.parametrize("bad", ["", "   ", None, 123, "ftp://example.com", "javascript:alert(1)",
                                 "https://", "not a url", "http://user:pw@example.com", "https://a.com:99999",
                                 "https://" + "a" * 2100 + ".com"])
def test_invalid_urls_rejected(bad):
    with pytest.raises(InvalidURL):
        normalize_input_url(bad)


def test_missing_scheme_defaults_to_https():
    assert normalize_input_url("example.com/page") == "https://example.com/page"


@pytest.mark.parametrize("target", ["http://127.0.0.1", "http://localhost:8000", "http://169.254.169.254/latest",
                                    "http://10.0.0.5", "http://192.168.1.1", "http://[::1]/"])
def test_private_and_internal_hosts_blocked(target, monkeypatch):
    monkeypatch.delenv("ALLOW_PRIVATE_HOSTS", raising=False)     # undo the test-suite default
    with pytest.raises(InvalidURL, match="private|internal"):
        validate_target_url(target)
