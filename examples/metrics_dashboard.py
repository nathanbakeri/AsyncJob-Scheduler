"""Quick script showing how to bind telemetry to lifecycle triggers."""

import asyncio
import time

from chronopulse import AsyncJob, ChronoScheduler
from chronopulse.metrics import MetricsCollector


async def run_job(payload: dict) -> None:
    await asyncio.sleep(payload["sleep"])
    print(f"job {payload['id']} done")


async def main() -> None:
    scheduler = ChronoScheduler(concurrency=1)
    collector = MetricsCollector()
    collector.bind(scheduler.trigger_bus)

    for idx in range(3):
        job = AsyncJob(
            name=f"work-{idx}",
            action=run_job,
            payload={"id": idx, "sleep": 0.2},
            scheduled_at=time.time(),
        )
        await scheduler.schedule_job(job)

    await scheduler.run_once()
    print("metrics summary:", collector.summary())


if __name__ == "__main__":
    asyncio.run(main())
