from pydantic import BaseModel
from typing import Dict, List
import os, httpx

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

class Agent(BaseModel):
    name: str
    system_prompt: str
    async def llm(self, messages: List[Dict[str, str]], model: str = "gpt-5.1-mini"):
        if not OPENAI_API_KEY:
            return messages[-1]["content"]
        headers = {"Authorization": f"Bearer {OPENAI_API_KEY}", "Content-Type": "application/json"}
        payload = {"model": model, "messages": messages}
        async with httpx.AsyncClient(timeout=60) as cx:
            r = await cx.post("https://api.openai.com/v1/chat/completions", json=payload, headers=headers)
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
