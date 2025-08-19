import os, json
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from sched import setup_jobs
from agents.research import ResearchAgent
from agents.content import ContentAgent
from agents.community import CommunityAgent
from agents.outreach import OutreachAgent
from agents.analytics import AnalyticsAgent
from fastapi import FastAPI

load_dotenv()
app = FastAPI(title="Agentic Marketing Starter")

@app.get("/health")
async def health():
    return {"ok": True}

@app.post("/research/run")
async def run_research(payload: dict):
    ra = ResearchAgent(); return await ra.run(payload)

@app.post("/content/draft")
async def content_draft(payload: dict):
    ca = ContentAgent(); return await ca.draft(payload.get("research", {}), payload.get("brand_voice","helpful"))

@app.post("/community/post")
async def community_post(payload: dict):
    cm = CommunityAgent(); return await cm.schedule_and_post(payload)

@app.post("/outreach/discover")
async def outreach_discover(payload: dict):
    oa = OutreachAgent()
    return await oa.discover(payload.get("keywords", []), payload.get("regions", []))

@app.post("/analytics/report")
async def analytics_report(payload: dict):
    aa = AnalyticsAgent()
    return await aa.report(payload or {"social": {}, "onchain": {}})

@app.on_event("startup")
async def _startup():
    setup_jobs()