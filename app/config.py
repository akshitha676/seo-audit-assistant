"""All tunable numbers live here so every threshold in the report can be traced to one line."""
import os
from pathlib import Path


def _load_dotenv() -> None:
    """Tiny .env reader (avoids adding a dependency). Real env vars win over the file."""
    path = Path(__file__).resolve().parent.parent / ".env"
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_dotenv()

# --- crawler -----------------------------------------------------------------
USER_AGENT = "RSGSeoAuditBot/1.0 (student SEO audit; polite crawler)"
ROBOTS_TOKEN = "RSGSeoAuditBot"          # name matched against robots.txt rules
DEFAULT_MAX_PAGES = 25
HARD_MAX_PAGES = 100                     # API refuses more: protects the target site and us
REQUEST_TIMEOUT = 10                     # seconds per request
CRAWL_DELAY = float(os.getenv("CRAWL_DELAY", "0.25"))   # pause between page fetches
LINK_CHECK_WORKERS = 4                   # parallel status checks (small = polite)
MAX_EXTRA_LINK_CHECKS = 300              # internal links found but not crawled
MAX_REDIRECTS = 5
MAX_BODY_BYTES = 2_000_000
TIME_BUDGET_SECONDS = 120                # whole crawl stops after this
RETRY_SLEEP = 0.5

# --- pass rules from the brief -------------------------------------------------
TITLE_RANGE = (30, 60)       # inclusive, characters
META_RANGE = (70, 160)       # inclusive, characters

# --- scoring -------------------------------------------------------------------
WEIGHTS = {
    "title_meta": 25,
    "broken_links": 25,
    "indexability": 20,
    "structured_data": 15,
    "ai_crawler_access": 15,
}
PASS_AT = 90     # metric score >= 90 -> pass
WARN_AT = 60     # 60..89 -> warn, below -> fail
BROKEN_LINK_PENALTY = 10   # each broken internal link costs 10 points (floor 0)

# --- AI search crawlers -----------------------------------------------------------
# Scored: bots that fetch pages so an AI *answer* can cite you.
AI_ANSWER_BOTS = ["OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "Claude-SearchBot", "Googlebot"]
# Informational only: model-training crawlers. Blocking these is a legitimate business choice.
AI_TRAINING_BOTS = ["GPTBot", "ClaudeBot", "Google-Extended", "CCBot"]

# --- LLM ---------------------------------------------------------------------------
GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta"
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
GEMINI_CONNECT_TIMEOUT = 10
GEMINI_READ_TIMEOUT = 90     # generous: a 503/504 earlier came from a too-short timeout
GEMINI_RETRIES = 3
