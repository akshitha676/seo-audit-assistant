"""Input validation. The API fetches URLs that a stranger supplies, which is the textbook
SSRF (server-side request forgery) setup: someone could ask us to 'audit'
http://169.254.169.254/ (cloud metadata) or http://localhost:8080/admin. So we refuse any host
that resolves to a non-public IP, and the fetcher re-checks every redirect hop."""
import ipaddress
import os
import socket
from functools import lru_cache
from urllib.parse import urlsplit

MAX_URL_LENGTH = 2048


class InvalidURL(ValueError):
    """Raised with a message that is safe to show to the API caller."""


def allow_private() -> bool:
    # Read at call time so tests can flip it. Never set this on a public server.
    return os.getenv("ALLOW_PRIVATE_HOSTS", "").lower() in {"1", "true", "yes"}


def normalize_input_url(raw) -> str:
    if not isinstance(raw, str) or not raw.strip():
        raise InvalidURL("'url' is required, e.g. https://example.com")
    raw = raw.strip()
    if len(raw) > MAX_URL_LENGTH:
        raise InvalidURL(f"URL is longer than {MAX_URL_LENGTH} characters")
    if any(ch.isspace() for ch in raw):
        raise InvalidURL("URL must not contain spaces")
    if "://" not in raw:           # marketers type 'example.com'; assume https
        raw = "https://" + raw
    parts = urlsplit(raw)
    if parts.scheme not in {"http", "https"}:
        raise InvalidURL("Only http:// and https:// URLs are supported")
    if not parts.hostname:
        raise InvalidURL("URL has no host name")
    if parts.username or parts.password:
        raise InvalidURL("URLs containing credentials are not allowed")
    try:
        parts.port
    except ValueError:
        raise InvalidURL("URL has an invalid port")
    return raw


@lru_cache(maxsize=256)
def _resolve(host: str) -> tuple:
    return tuple({info[4][0] for info in socket.getaddrinfo(host, None)})


def assert_public_host(host: str) -> None:
    if allow_private():
        return
    try:
        addresses = _resolve(host)
    except socket.gaierror:
        raise InvalidURL(f"Could not resolve host '{host}'")
    for address in addresses:
        if not ipaddress.ip_address(address).is_global:
            raise InvalidURL("That host points to a private or internal address, which is not allowed")


def validate_target_url(raw) -> str:
    url = normalize_input_url(raw)
    assert_public_host(urlsplit(url).hostname)
    return url
