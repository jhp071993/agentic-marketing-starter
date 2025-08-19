from .base import Agent
from tools.telegram import send_telegram
from tools.twitter import post_x
class CommunityAgent(Agent):
    def __init__(self): super().__init__(name="community", system_prompt="post drafts")
    async def schedule_and_post(self, draft: dict):
        v = draft.get("channel_variants", {}); res = {}
        if "x" in v: res["x"] = await post_x(v["x"].get("text",""))
        if "telegram" in v: res["telegram"] = await send_telegram(v["telegram"].get("text",""))
        return {"status":"posted","results":res}
