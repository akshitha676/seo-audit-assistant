"""Render an audit dict as Markdown (used for RESULTS.md and the CLI)."""
ICON = {"pass": "PASS", "warn": "WARN", "fail": "FAIL"}


def to_markdown(a: dict) -> str:
    o = a["overall"]
    out = [f"## SEO report for {a['url']}", "",
           f"- Audited: {a['audited_at']} ({a['crawl']['duration_seconds']}s)",
           f"- Pages crawled: {a['crawl']['pages_crawled']} (limit {a['crawl']['pages_requested_limit']})",
           f"- **Overall SEO score: {o['score']}/100 ({ICON[o['status']]})** - {o['formula']}", "",
           "| Metric | Weight | Score | Status | Issues |", "|---|---|---|---|---|"]
    for m in a["metrics"].values():
        out.append(f"| {m['name']} | {m['weight']} | {m['score']} | {ICON[m['status']]} | {m['issue_count']} |")
    for m in a["metrics"].values():
        out += ["", f"### {m['name']} - {m['score']}/100 ({ICON[m['status']]})",
                f"- **Why it matters:** {m['why_it_matters']}",
                f"- **How measured:** {m['how_measured']}", f"- **Good / bad:** {m['good_bad']}"]
        if m["issues_sample"]:
            out.append("- **Examples of issues:**")
            out += [f"  - {i}" for i in m["issues_sample"]]
    b = a["metrics"]["broken_links"]["details"]["broken"]
    if b:
        out += ["", "### All broken internal links", "", "| Broken URL | Status | Found on |", "|---|---|---|"]
        out += [f"| {x['url']} | {x['status'] or x['error']} | {', '.join(x['found_on'])} |" for x in b]
    al = a["action_list"]
    out += ["", f"### Prioritised action list (written by {al['source']}"
            + (f", model {al['model']}" if al.get("model") else "") + ")", ""]
    if al.get("note"):
        out += [f"_{al['note']}_", ""]
    for i, x in enumerate(al["actions"], 1):
        out.append(f"{i}. **[{x['priority'].upper()}]** ({x['metric']}, effort: {x['effort']}) {x['action']} - {x['why']}")
    return "\n".join(out) + "\n"
