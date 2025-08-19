# sched.py
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import os
import logging

# ── Core autopilot (research → draft → post/dry-run)
try:
    from autopilot import autopilot_cycle  # your async function from autopilot.py
except Exception as e:
    autopilot_cycle = None
    logging.warning("autopilot_cycle not available: %s", e)

# ── Optional agent jobs (only scheduled if modules exist)
def _import_optional_jobs():
    weekly_outreach_job = None
    daily_report_job = None

    # Outreach (KOL discovery + message sequence)
    try:
        from agents.outreach import OutreachAgent

        async def weekly_outreach():
            oa = OutreachAgent()
            result = await oa.discover(["L2 fees", "DeFi"], ["US", "EU"])
            # Optionally DM yourself a summary on Telegram
            try:
                from tools.telegram import send_telegram
                await send_telegram(f"[Outreach prospects]\n{result}")
            except Exception:
                pass

        weekly_outreach_job = weekly_outreach
    except Exception:
        pass

    # Analytics (daily KPI summary + next tests)
    try:
        from agents.analytics import AnalyticsAgent

        async def daily_report():
            aa = AnalyticsAgent()
            report = await aa.report({"social": {}, "onchain": {}})
            try:
                from tools.telegram import send_telegram
                await send_telegram(f"[Daily KPIs]\n{report}")
            except Exception:
                pass

        daily_report_job = daily_report
    except Exception:
        pass

    return weekly_outreach_job, daily_report_job


# One global scheduler instance
scheduler = AsyncIOScheduler()  # uses the current event loop


def setup_jobs():
    """
    Call this once at app startup (e.g., in app.py @app.on_event('startup')).
    Respects simple ENV overrides so you can tweak timing without code changes.
    """
    if scheduler.running:
        return scheduler  # already started, avoid duplicates

    # ── Autopilot cadence (default every :00 and :30)
    cron_minutes = os.getenv("AUTOPILOT_CRON_MINUTES", "0,30")
    if autopilot_cycle:
        scheduler.add_job(
            autopilot_cycle,
            CronTrigger(minute=cron_minutes),
            id="autopilot",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
            misfire_grace_time=60,
        )

    # ── Optional jobs
    weekly_outreach_job, daily_report_job = _import_optional_jobs()

    # Weekly Outreach (default Monday 09:00 local)
    if weekly_outreach_job:
        scheduler.add_job(
            weekly_outreach_job,
            CronTrigger(
                day_of_week=os.getenv("OUTREACH_DOW", "mon"),
                hour=int(os.getenv("OUTREACH_HOUR", "9")),
                minute=int(os.getenv("OUTREACH_MINUTE", "0")),
            ),
            id="weekly_outreach",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
            misfire_grace_time=300,
        )

    # Daily Analytics (default 23:00 local)
    if daily_report_job:
        scheduler.add_job(
            daily_report_job,
            CronTrigger(
                hour=int(os.getenv("REPORT_HOUR", "23")),
                minute=int(os.getenv("REPORT_MINUTE", "0")),
            ),
            id="daily_report",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
            misfire_grace_time=300,
        )

    scheduler.start()
    try:
        job_ids = [job.id for job in scheduler.get_jobs()]
        logging.info("Scheduler started with jobs: %s", job_ids)
    except Exception:
        pass
    return scheduler


def shutdown_jobs():
    """Optional helper to stop the scheduler cleanly."""
    if scheduler.running:
        scheduler.shutdown(wait=False)


# Allow running this file directly (manual testing)
if __name__ == "__main__":
    import asyncio

    logging.basicConfig(level=logging.INFO)
    setup_jobs()
    try:
        asyncio.get_event_loop().run_forever()
    except KeyboardInterrupt:
        shutdown_jobs()
