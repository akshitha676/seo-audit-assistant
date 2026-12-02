"""Turn one page of HTML into the handful of facts the metrics need. No scoring here."""
import json
import re
from urllib.parse import urljoin, urldefrag

from bs4 import BeautifulSoup


def _clean(text: str | None) -> str | None:
    """Collapse whitespace/newlines; '' becomes None. Length rules apply to *this* cleaned
    text, i.e. what a searcher would see, not the raw source with indentation."""
    if text is None:
        return None
    text = re.sub(r"\s+", " ", text).strip()
    return text or None


def _jsonld_types(node) -> list[str]:
    """Collect @type values from a JSON-LD blob, including @graph and nested lists."""
    found = []
    if isinstance(node, list):
        for item in node:
            found += _jsonld_types(item)
    elif isinstance(node, dict):
        t = node.get("@type")
        if isinstance(t, str):
            found.append(t)
        elif isinstance(t, list):
            found += [x for x in t if isinstance(x, str)]
        if "@graph" in node:
            found += _jsonld_types(node["@graph"])
    return found


def parse_page(html: bytes | str, page_url: str, headers: dict | None = None) -> dict:
    headers = headers or {}
    soup = BeautifulSoup(html, "html.parser")   # bytes in -> bs4 detects the encoding itself

    title_tag = soup.find("title")
    title = _clean(title_tag.get_text()) if title_tag else None

    meta = soup.find("meta", attrs={"name": re.compile(r"^description$", re.I)})
    meta_description = _clean(meta.get("content")) if meta else None

    # robots directives: <meta name="robots|googlebot"> and the X-Robots-Tag header
    directives = []
    for m in soup.find_all("meta", attrs={"name": re.compile(r"^(robots|googlebot)$", re.I)}):
        directives += [d.strip().lower() for d in (m.get("content") or "").split(",")]
    directives += [d.strip().lower() for d in headers.get("x-robots-tag", "").split(",")]
    noindex = any(d in {"noindex", "none"} or d.endswith(":noindex") for d in directives if d)

    base = soup.find("base", href=True)
    base_url = urljoin(page_url, base["href"]) if base else page_url

    canonical = None
    for link in soup.find_all("link", href=True):
        if "canonical" in [r.lower() for r in (link.get("rel") or [])]:
            canonical = urljoin(base_url, link["href"].strip())
            break

    jsonld_types, jsonld_valid, jsonld_invalid = [], 0, 0
    for script in soup.find_all("script", type=re.compile(r"^application/ld\+json$", re.I)):
        try:
            data = json.loads(script.string or script.get_text() or "")
        except (ValueError, TypeError):
            jsonld_invalid += 1
            continue
        types = _jsonld_types(data)
        if types:
            jsonld_valid += 1
            jsonld_types += types
        else:
            jsonld_invalid += 1     # parses, but has no @type, so engines can't use it

    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
            continue
        absolute, _frag = urldefrag(urljoin(base_url, href))
        if absolute.startswith(("http://", "https://")):
            links.append(absolute)

    return {
        "title": title,
        "title_length": len(title) if title else 0,
        "meta_description": meta_description,
        "meta_length": len(meta_description) if meta_description else 0,
        "noindex": noindex,
        "canonical": canonical,
        "jsonld_types": sorted(set(jsonld_types)),
        "jsonld_valid_blocks": jsonld_valid,
        "jsonld_invalid_blocks": jsonld_invalid,
        "links": links,
    }
