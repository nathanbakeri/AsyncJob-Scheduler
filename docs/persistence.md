# Persistence notes

The future Redis/SQLite adapter should obey a few principles:

1. **Durable storage** – once a job is acknowledged by the scheduler, persist the job metadata and scheduled timestamp outside Python memory.
2. **Recovery path** – when the process restarts, load jobs that were due or overdue and rehydrate `AsyncJob` instances with the original metadata.
3. **Cursor management** – keep a pointer to the last snapshot the adapter pushed; the snapshot store can rely on this to know where to continue replaying metrics.
4. **Lightweight APIs** – expose two slim functions: `def persist(job: AsyncJob)` and `def drain_due(now: float) -> List[AsyncJob]`. The scheduler can call these from within its loop.

The adapter should ideally have its own backoff so transient Redis hiccups do not block the event loop.
