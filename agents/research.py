from .base import Agent
from typing import Dict
import json, datetime

SYSTEM = "Return JSON: date, insights[], hooks[], sources[], risks[], recommended_assets[]"
class ResearchAgent(Agent):
    def __init__(self): super().__init__(name="research", system_prompt=SYSTEM)
    async def run(self, context: Dict) -> Dict:
        brief = await self.llm([{"role":"system","content":self.system_prompt},{"role":"user","content":json.dumps(context)}])
        try: data = json.loads(brief)
        except: data = {"date": datetime.date.today().isoformat(),"insights":["Example"],"hooks":["Hook"],"sources":["https://example.com"],"risks":["Risk"],"recommended_assets":["infographic"]}
        data["date"] = datetime.date.today().isoformat(); return data
