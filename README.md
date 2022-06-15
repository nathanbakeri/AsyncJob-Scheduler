# ChronoPulse

ChronoPulse is a solo-developed asynchronous job scheduler that tracks work queues, runtime metrics, and custom completion triggers. It is a lightweight toolkit meant for hobbyist automation and experimentation with deferred job handling.

## Highlights
- **Async-friendly queue**: schedule tasks with delay or recurrence and chain follow-up handlers.
- **Runtime perspective**: capture state snapshots, last run times, and execution context for better introspection.
- **Trigger hooks**: configure callbacks when jobs finish, fail, or exceed a timeout.

## Layers
1. `chronopulse.core` defines the scheduler, job metadata, and execution loop.
2. `chronopulse.state` maintains serialized snapshots and exposes inspection helpers.
3. `chronopulse.triggers` wires event hooks that fire on job lifecycle events.

## Next phases
1. Build Redis persistence plug-in so jobs survive restarts.
2. Author CLI utilities that make it painless to push job payloads from cron scripts.
3. Capture telemetry and alerting for stalled jobs.
