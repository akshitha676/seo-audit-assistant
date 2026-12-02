"""Command line interface:  python cli.py https://example.com --max-pages 30 --format md"""
import argparse
import json
import sys

from app import config
from app.audit import AuditError, run_audit
from app.report import to_markdown
from app.security import InvalidURL


def main() -> int:
    ap = argparse.ArgumentParser(description="SEO audit of a website")
    ap.add_argument("url")
    ap.add_argument("--max-pages", type=int, default=config.DEFAULT_MAX_PAGES)
    ap.add_argument("--no-llm", action="store_true", help="skip Gemini, use rule-based action list")
    ap.add_argument("--format", choices=["json", "md"], default="json")
    ap.add_argument("--out", help="write to this file instead of stdout")
    args = ap.parse_args()
    try:
        audit = run_audit(args.url, args.max_pages, use_llm=not args.no_llm)
    except (InvalidURL, AuditError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    text = json.dumps(audit, indent=2) if args.format == "json" else to_markdown(audit)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
