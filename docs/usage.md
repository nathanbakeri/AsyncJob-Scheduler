# ChronoPulse Usage Notes

ChronoPulse is meant to live inside a background service or a CLI that keeps an asyncio loop running. This note captures the essential workflow for integrating the scheduler into a hobby project.

## Bootstrapping
1. Create a `ChronoScheduler` with a snapshot store to retain execution history.
2. Register triggers for events such as `job_completed` to print or persist telemetry.
3. Schedule `AsyncJob` instances by providing a coroutine action and payload metadata.
4. Run the scheduler loop from an async entry point that can stop on signal.

## Sample hook (pseudocode)

```python
async def report_job(job, **context):
    print(f"Job {job.name} finished after {job.metadata.get('duration'):.2f}s")

scheduler = ChronoScheduler()
scheduler.register_trigger("job_completed", report_job)
```

## Simple job declaration

```python
async def notify(payload):
    await asyncio.sleep(payload["delay"])
    logger.info("Reminder sent %s", payload["label"])

await scheduler.schedule_job(
    AsyncJob(
        name="daily-reminder",
        action=notify,
        payload={"delay": 3, "label": "Water plants"},
        scheduled_at=time.time() + 5,
        repeat_interval=86400,
    )
)
```

## What to watch for
- Never block the scheduler thread; always wrap blocking work inside `run_in_executor`.
- Capture snapshots frequently to keep the UI or CLI in sync with the queue size.
- Use the trigger bus to adaptively throttle job submission when the queue backs up.
