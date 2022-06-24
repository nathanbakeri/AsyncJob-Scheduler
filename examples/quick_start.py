"""A quick-start reference for booting ChronoPulse."""

import asyncio
import time

from chronopulse import AsyncJob, ChronoScheduler


async def send_digest(payload: dict) -> None:
    """Pretend to send a digest email after a short delay."""

    await asyncio.sleep(payload["delay"])
    print(f"{payload['user']} digest sent")


async def main() -> None:
    scheduler = ChronoScheduler(concurrency=1)

    async def log_completion(job: AsyncJob, **_: dict) -> None:
        print(f"{job.name} completed with metadata {job.metadata}")

    scheduler.register_trigger("job_completed", log_completion)

    job = AsyncJob(
        name="daily-digest",
        action=send_digest,
        payload={"user": "alice@example.com", "delay": 1},
        scheduled_at=time.time() + 2,
        repeat_interval=86400,
    )
    await scheduler.schedule_job(job)
    await scheduler.run_once()


if __name__ == "__main__":
    asyncio.run(main())
