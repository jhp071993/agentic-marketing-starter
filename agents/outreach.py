# agents/outreach.py
from .base import Agent
import json

SYSTEM = (
  "You discover relevant influencers/KOLs from keywords and propose a 3-step outreach sequence. "
  "Return JSON: prospects[{handle, platform, reason}], sequence[{day, message_template}]."
)

class OutreachAgent(Agent):
    def __init__(self):
        super().__init__(name="outreach", system_prompt=SYSTEM)

    async def discover(self, keywords: list[str], regions: list[str] = None) -> dict:
        payload = {"keywords": keywords, "regions": regions or []}
        out = await self.llm(
            [{"role":"system","content": self.system_prompt},
             {"role":"user","content": json.dumps(payload)}]
        )
        try:
            return json.loads(out)
        except Exception:
            return {
              "prospects":[{"handle":"@exampleKOL","platform":"X","reason":"talks about low fees"}],
              "sequence":[
                {"day":0,"message_template":"Hey {name}, loved your take on fees…"},
                {"day":3,"message_template":"Quick case study…"},
                {"day":7,"message_template":"Open to a Space/AMA next week?"}
              ]
            }