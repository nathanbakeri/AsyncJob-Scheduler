# Roadmap

ChronoPulse is intentionally lean, but there are a few adjacent improvements to track:

1. **Persistence adapter** – add a plug-in for job snapshots stored in Redis or SQLite so the queue survives restarts.
2. **CLI helpers** – create a thin CLI for enqueueing jobs, checking snapshots, and gracefully shutting down the loop.
3. **Dashboard sync** – export snapshot summaries to JSON so SPA dashboards can pull them from a small HTTP microservice.
4. **Retry policies** – allow `AsyncJob` to declare one or more retry attempts with backoff logic.
5. **Community templates** – ship a handful of ready-made job definitions for e-mail, trading signals, or bot health checks.
