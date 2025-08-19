import httpx, os
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN"); CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
async def send_telegram(text: str):
    if not TOKEN or not CHAT_ID:
        print("[Telegram draft]", text); return {"ok": True, "dry_run": True}
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    async with httpx.AsyncClient(timeout=30) as cx:
        r = await cx.post(url, json={"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"}); r.raise_for_status(); return r.json()
