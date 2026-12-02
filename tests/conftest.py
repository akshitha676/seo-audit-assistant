"""A tiny local website with known problems, so crawler tests are deterministic and offline."""
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from app import config

T_OK = "Acme Widgets - Fast Reliable Widgets"                       # 36 chars
M_OK = "Acme Widgets makes durable widgets for teams that need speed, quality and honest pricing."  # 87 chars


def page(title=None, meta=None, canonical=None, robots=None, jsonld=None, links=(), extra=""):
    head = ""
    if title is not None:
        head += f"<title>{title}</title>"
    if meta is not None:
        head += f'<meta name="description" content="{meta}">'
    if canonical:
        head += f'<link rel="canonical" href="{canonical}">'
    if robots:
        head += f'<meta name="robots" content="{robots}">'
    if jsonld:
        head += f'<script type="application/ld+json">{jsonld}</script>'
    body = "".join(f'<a href="{h}">link</a>' for h in links)
    return f"<html><head>{head}</head><body>{body}{extra}</body></html>"


ORG = '{"@context":"https://schema.org","@type":"Organization","name":"Acme"}'

ROUTES = {
    "/": (200, "text/html", page(T_OK, M_OK, "/", jsonld=ORG,
          links=["/about", "/pricing", "/missing", "/noindex", "/redirect", "/secret/page", "/loop",
                 "/file.pdf", "https://example.org/external", "mailto:a@b.com", "#top"])),
    "/about": (200, "text/html", page("About", None, None, links=["/server-error", "/missing"])),   # short title, no meta
    "/pricing": (200, "text/html", page("x" * 61, "y" * 70, "/pricing", jsonld="{not json")),          # 61-char title, 70-char meta
    "/noindex": (200, "text/html", page(T_OK, M_OK, "/noindex", robots="noindex, follow")),
    "/server-error": (500, "text/html", "oops"),
    "/file.pdf": (200, "application/pdf", "%PDF-1.4"),
    "/secret/page": (200, "text/html", page(T_OK, M_OK, "/secret/page")),
    "/robots.txt": (200, "text/plain", "User-agent: PerplexityBot\nDisallow: /\n\nUser-agent: *\nDisallow: /secret/\n"),
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/redirect":
            self.send_response(301); self.send_header("Location", "/about"); self.end_headers(); return
        if path == "/loop":
            self.send_response(302); self.send_header("Location", "/loop"); self.end_headers(); return
        status, ctype, body = ROUTES.get(path, (404, "text/html", "not found"))
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


@pytest.fixture(scope="session")
def site():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


@pytest.fixture(autouse=True)
def local_env(monkeypatch):
    """Tests talk to 127.0.0.1, so allow private hosts, skip politeness delays, no real LLM."""
    monkeypatch.setenv("ALLOW_PRIVATE_HOSTS", "1")
    monkeypatch.setattr(config, "CRAWL_DELAY", 0)
    monkeypatch.setattr(config, "RETRY_SLEEP", 0)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
