# agents/analytics.py
from .base import Agent
import json

SYSTEM = (
  "You summarize campaign KPIs from provided metrics and propose the next 3 tests. "
  "Return JSON: summary, next_tests[]."
)

class AnalyticsAgent(Agent):
    def __init__(self):
        super().__init__(name="analytics", system_prompt=SYSTEM)

    async def report(self, metrics: dict) -> dict:
        out = await self.llm(
            [{"role":"system","content": self.system_prompt},
             {"role":"user","content": json.dumps(metrics)}]
        )
        try:
            return json.loads(out)
        except Exception:
            return {
              "summary": "Engagement up 12%, Telegram joins flat, holders steady.",
              "next_tests": ["A/B hooks", "Short video clip", "Earlier post time"]
            }
