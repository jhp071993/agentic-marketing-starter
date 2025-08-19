from .base import Agent
import json, os
SYSTEM = "Output campaign_id, channel_variants{x,telegram}, assets[], schedule{start}"
class ContentAgent(Agent):
    def __init__(self): super().__init__(name="content", system_prompt=SYSTEM)
    async def draft(self, research_brief: dict, brand_voice: str) -> dict:
        link = os.getenv("PUBLIC_DOCS_LINK", "https://yourdomain/docs")
        out = await self.llm([{"role":"system","content":self.system_prompt},{"role":"user","content":json.dumps({"research":research_brief,"brand_voice":brand_voice,"link":link})}])
        try: return json.loads(out)
        except: return {"campaign_id":"launch-001","channel_variants":{"x":{"text":f"Fast, low fees. Learn → {link}"},"telegram":{"text":f"Roadmap AMA soon → {link}"}}, "assets":[{"type":"image","prompt":"fee compare"}], "schedule":{"start":"2025-08-18T14:00:00Z"}}
