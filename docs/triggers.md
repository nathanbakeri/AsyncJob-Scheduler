# Trigger Bus Details

ChronoPulse relies on the `TriggerBus` so hobby projects can react when jobs finish, fail, or time out. The bus accepts async hook functions and keeps emitting even if a single handler fails.

## Events
- `job_queued`: fired when a job enters the priority queue.
- `job_completed`: fired after `AsyncJob.action` finishes normally.
- `job_failed`: fired if the action raises an unhandled exception.
- `job_timeout`: fired when an action runs longer than its configured timeout.

## Hook design
Hooks should be `async def` callables. ChronoPulse avoids raising from inside `emit` so the scheduler remains resilient.

```python
async def notify(job, **context):
    await some_notifier(job.metadata)

scheduler.register_trigger("job_failed", notify)
```

## Observability
Pair triggers with `SnapshotStore` or `MetricsCollector` so each hook can push metrics into dashboards or loggers without touching scheduler internals.
