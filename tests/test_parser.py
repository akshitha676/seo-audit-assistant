import pytest

from app.parser import parse_page


def doc(head="", body=""):
    return f"<html><head>{head}</head><body>{body}</body></html>"


def test_title_and_meta_extracted_with_lengths():
    d = parse_page(doc('<title>Hello World</title><meta name="description" content="A short one">'),
                   "https://x.com/")
    assert d["title"] == "Hello World" and d["title_length"] == 11
    assert d["meta_description"] == "A short one" and d["meta_length"] == 11


@pytest.mark.parametrize("n,expected", [(29, False), (30, True), (60, True), (61, False)])
def test_title_boundaries_match_pass_rule(n, expected):
    from app import config
    d = parse_page(doc(f"<title>{'a' * n}</title>"), "https://x.com/")
    assert (config.TITLE_RANGE[0] <= d["title_length"] <= config.TITLE_RANGE[1]) is expected


def test_missing_title_and_meta_are_none_not_empty_string():
    d = parse_page(doc(), "https://x.com/")
    assert d["title"] is None and d["meta_description"] is None and d["title_length"] == 0


def test_edge_whitespace_and_entities_are_normalised():
    """Indented multi-line titles and &amp; must be measured as a searcher sees them."""
    d = parse_page(doc("<title>\n   Fish &amp;   Chips\n  </title>"), "https://x.com/")
    assert d["title"] == "Fish & Chips" and d["title_length"] == 12


def test_empty_title_tag_counts_as_missing():
    assert parse_page(doc("<title>   </title>"), "https://x.com/")["title"] is None


def test_meta_name_is_case_insensitive():
    d = parse_page(doc('<META NAME="Description" CONTENT="Upper case tag">'), "https://x.com/")
    assert d["meta_description"] == "Upper case tag"


def test_noindex_from_meta_and_header():
    assert parse_page(doc('<meta name="robots" content="index, NOINDEX">'), "https://x.com/")["noindex"]
    assert parse_page(doc(), "https://x.com/", {"x-robots-tag": "noindex"})["noindex"]
    assert not parse_page(doc('<meta name="robots" content="index,follow">'), "https://x.com/")["noindex"]


def test_jsonld_types_graph_and_invalid_blocks():
    good = '<script type="application/ld+json">{"@graph":[{"@type":"Product"},{"@type":["Organization","Brand"]}]}</script>'
    bad = '<script type="application/ld+json">{oops</script>'
    d = parse_page(doc(good + bad), "https://x.com/")
    assert d["jsonld_types"] == ["Brand", "Organization", "Product"]
    assert d["jsonld_valid_blocks"] == 1 and d["jsonld_invalid_blocks"] == 1


def test_links_resolved_and_noise_removed():
    html = doc(body='<a href="/a#frag">1</a><a href="b">2</a><a href="mailto:x@y.z">3</a>'
                    '<a href="javascript:void(0)">4</a><a href="#top">5</a><a href="https://o.com/x">6</a>')
    d = parse_page(html, "https://x.com/dir/")
    assert d["links"] == ["https://x.com/a", "https://x.com/dir/b", "https://o.com/x"]


def test_canonical_resolved_to_absolute():
    d = parse_page(doc('<link rel="canonical" href="/home">'), "https://x.com/page")
    assert d["canonical"] == "https://x.com/home"
