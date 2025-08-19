# autopilot.py
import os, re, asyncio, datetime as dt
from agents.research import ResearchAgent
from agents.content import ContentAgent
from agents.community import CommunityAgent

BLOCKLIST = [r"\bguarantee(d|s)?\b", r"risk[-\s]?free", r"profit\s+sure", r"get\s+rich", r"\b100%\b"]
REQUIRE_LINK = True  # require a docs link in content

def violates_policy(text: str) -> str | None:
    for pat in BLOCKLIST:
        if re.search(pat, text, re.I):
            return f"blocked: '{pat}'"
    if REQUIRE_LINK and "http" not in text.lower():
        return "blocked: missing link"
    return None

async def autopilot_cycle(topics=None):
    topics = topics or ["L2 fees", "partnerships", "roadmap"]
    ra, ca, cm = ResearchAgent(), ContentAgent(), CommunityAgent()

    # 1) Research
    brief = await ra.run({"topics": topics, "docs": "<RAG snippets>"})

    # 2) Draft content (brand voice from .env or default)
    voice = os.getenv("DEFAULT_BRAND_VOICE", "confident, transparent, helpful")
    draft = await ca.draft(brief, voice)

    # 3) Guardrails (scan every channel’s text)
    variants = (draft or {}).get("channel_variants", {})
    texts = [v.get("text", "") for v in variants.values() if isinstance(v, dict)]
    problems = [violates_policy(t) for t in texts if t]
    problems = [p for p in problems if p]
    if problems:
        print("[autopilot] ❌ policy block:", problems)
        return {"status": "blocked", "reasons": problems, "draft": draft}

    # 4) Post or dry-run
    autopost = os.getenv("AUTOPILOT_POST", "false").lower() == "true"
    if autopost:
        print("[autopilot] 🚀 posting…")
        result = await cm.schedule_and_post(draft)
        return {"status": "posted", "result": result}

    print("[autopilot] 📝 dry-run (set AUTOPILOT_POST=true to post):")
    print(variants)
    return {"status": "dry_run", "draft": draft}
