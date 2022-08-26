"""Launcher script that wires the scheduler for a quick manual demo."""

import asyncio
import signal
import time

from chronopulse import AsyncJob, ChronoScheduler
from chronopulse.metrics import MetricsCollector


async def sample_task(payload: dict) -> None:
    await asyncio.sleep(payload.get("sleep", 0.5))
    print(f"completed {payload['name']}")


async def main() -> None:
    scheduler = ChronoScheduler(concurrency=2)
    metrics = MetricsCollector()
    metrics.bind(scheduler.trigger_bus)

    async def stop_on_signal(*_: tuple) -> None:
        scheduler.stop()

    scheduler.register_trigger("job_failed", stop_on_signal)

    for idx in range(5):
        job = AsyncJob(
            name=f"task-{idx}",
            action=sample_task,
            payload={"name": f"task-{idx}", "sleep": idx * 0.1 + 0.2},
            scheduled_at=time.time() + idx * 0.5,
        )
        await scheduler.schedule_job(job)

    await scheduler.run()
    print("Metrics", metrics.summary())


def _handle_signal(loop: asyncio.AbstractEventLoop):
    loop.stop()


if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, lambda: _handle_signal(loop))
    loop.run_until_complete(main())
