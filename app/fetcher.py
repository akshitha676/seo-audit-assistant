"""HTTP layer. Redirects are followed by hand so every hop can be re-validated (SSRF)."""
import time
from dataclasses import dataclass, field
from urllib.parse import urljoin, urlsplit

import requests

from app import config
from app.security import InvalidURL, assert_public_host

REDIRECT_CODES = {301, 302, 303, 307, 308}
HTML_TYPES = ("text/html", "application/xhtml")


@dataclass
class FetchResult:
    url: str                       # what we asked for
    final_url: str                 # after redirects
    status: int | None = None      # None = no HTTP response at all (DNS, timeout, blocked...)
    headers: dict = field(default_factory=dict)
    body: bytes | None = None
    error: str | None = None

    @property
    def is_html(self) -> bool:
        return any(t in self.headers.get("content-type", "").lower() for t in HTML_TYPES)


class Fetcher:
    def __init__(self, session: requests.Session | None = None, timeout: float | None = None,
                 retry_sleep: float | None = None):
        self.session = session or requests.Session()
        self.session.headers["User-Agent"] = config.USER_AGENT
        self.timeout = timeout or config.REQUEST_TIMEOUT
        self.retry_sleep = config.RETRY_SLEEP if retry_sleep is None else retry_sleep

    def _get_once(self, url: str) -> requests.Response:
        # stream=True: we get headers first and only download the body if we want it.
        return self.session.get(url, timeout=self.timeout, allow_redirects=False, stream=True)

    def _get(self, url: str) -> requests.Response:
        """One retry for network errors and transient 5xx - a single blip should not
        make a healthy link look broken."""
        try:
            resp = self._get_once(url)
        except requests.RequestException:
            time.sleep(self.retry_sleep)
            return self._get_once(url)          # second failure propagates
        if resp.status_code in (502, 503, 504):
            resp.close()
            time.sleep(self.retry_sleep)
            return self._get_once(url)
        return resp

    def fetch(self, url: str, body_types: tuple | None = None) -> FetchResult:
        """body_types=None -> status only. Otherwise download the body when the
        Content-Type contains any of these substrings (e.g. ('text/html',))."""
        current = url
        for _ in range(config.MAX_REDIRECTS + 1):
            try:
                assert_public_host(urlsplit(current).hostname)
                resp = self._get(current)
            except InvalidURL as exc:
                return FetchResult(url, current, error=f"blocked: {exc}")
            except requests.RequestException as exc:
                return FetchResult(url, current, error=f"{type(exc).__name__}: {str(exc)[:120]}")

            headers = {k.lower(): v for k, v in resp.headers.items()}
            if resp.status_code in REDIRECT_CODES and headers.get("location"):
                resp.close()
                current = urljoin(current, headers["location"])
                continue

            body = None
            ctype = headers.get("content-type", "").lower()
            if body_types and resp.status_code == 200 and any(t in ctype for t in body_types):
                try:
                    chunks, size = [], 0
                    for chunk in resp.iter_content(8192):
                        chunks.append(chunk)
                        size += len(chunk)
                        if size >= config.MAX_BODY_BYTES:
                            break
                    body = b"".join(chunks)
                except requests.RequestException as exc:
                    resp.close()
                    return FetchResult(url, current, resp.status_code, headers,
                                       error=f"read failed: {type(exc).__name__}")
            resp.close()
            return FetchResult(url, current, resp.status_code, headers, body)
        return FetchResult(url, current, error="too many redirects (possible loop)")
