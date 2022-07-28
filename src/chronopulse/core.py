"""Core scheduling primitives for ChronoPulse."""

import asyncio
import time
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Dict, List, Optional

from .state import SchedulerSnapshot, SnapshotStore
from .triggers import TriggerBus

JobAction = Callable[[Dict[str, Any]], Awaitable[None]]


@dataclass(order=True)
class AsyncJob:
    scheduled_at: float = field()
    name: str = field(compare=False)
    action: JobAction = field(compare=False)
    payload: Dict[str, Any] = field(default_factory=dict, compare=False)
    repeat_interval: Optional[float] = field(default=None, compare=False)
    timeout: Optional[float] = field(default=None, compare=False)
    metadata: Dict[str, Any] = field(default_factory=dict, compare=False)

    def is_recurring(self) -> bool:
        return self.repeat_interval is not None

    def next_run(self) -> float:
        if not self.is_recurring():
            return self.scheduled_at
        return self.scheduled_at + self.repeat_interval


class ChronoScheduler:
    """Lightweight async job loop that exposes hooks and snapshots."""

    def __init__(
        self,
        *,
        concurrency: int = 2,
        snapshot_store: Optional[SnapshotStore] = None,
        trigger_bus: Optional[TriggerBus] = None,
    ):
        self._pending = asyncio.PriorityQueue()
        self._active_tasks: Dict[str, asyncio.Task] = {}
        self._running = False
        self._concurrency = concurrency
        self._snapshot_store = snapshot_store or SnapshotStore()
        self._trigger_bus = trigger_bus or TriggerBus()
        self._last_processed: Optional[AsyncJob] = None

    async def schedule_job(self, job: AsyncJob) -> None:
        """Queue a job for future execution."""
        await self._pending.put((job.scheduled_at, job))
        await self._trigger_bus.emit("job_queued", job=job)
        self._snapshot_store.capture(self.snapshot())

    async def _execute_job(self, job: AsyncJob) -> None:
        start = time.time()
        try:
            await asyncio.wait_for(job.action(job.payload), timeout=job.timeout)
            await self._trigger_bus.emit("job_completed", job=job)
        except asyncio.TimeoutError:
            await self._trigger_bus.emit("job_timeout", job=job)
        except Exception as exc:  # pragma: no cover
            await self._trigger_bus.emit("job_failed", job=job, error=exc)
        finally:
            duration = time.time() - start
            self._last_processed = AsyncJob(
                scheduled_at=job.scheduled_at,
                name=job.name,
                action=job.action,
                payload=job.payload,
                repeat_interval=job.repeat_interval,
                timeout=job.timeout,
                metadata={"duration": duration, **job.metadata},
            )

    async def run_once(self) -> None:
        """Process pending items once respecting scheduled times."""
        now = time.time()
        scheduled_items: List[AsyncJob] = []
        while not self._pending.empty():
            scheduled_at, job = await self._pending.get()
            if scheduled_at > now:
                scheduled_items.append(job)
                continue
            task = asyncio.create_task(self._execute_job(job))
            self._active_tasks[job.name] = task
            if job.is_recurring():
                job.scheduled_at = job.next_run()
                await self._pending.put((job.scheduled_at, job))
        for job in scheduled_items:
            await self._pending.put((job.scheduled_at, job))
        done = [name for name, task in self._active_tasks.items() if task.done()]
        for name in done:
            self._active_tasks.pop(name, None)
        self._snapshot_store.capture(self.snapshot())

    async def run(self) -> None:
        """Run the scheduler until explicitly stopped."""
        if self._running:
            return
        self._running = True
        try:
            while self._running:
                await self.run_once()
                await asyncio.sleep(0.5)
        finally:
            self._running = False

    def stop(self) -> None:
        """Terminate the scheduler loop."""
        self._running = False

    def snapshot(self) -> SchedulerSnapshot:
        pending = self._pending.qsize()
        active = len(self._active_tasks)
        last_job = self._last_processed.name if self._last_processed else None
        snapshot = SchedulerSnapshot(
            pending=pending,
            active=active,
            last_job=last_job,
            concurrency=self._concurrency,
        )
        return snapshot

    def register_trigger(self, event: str, hook: Callable[..., Awaitable[None]]) -> None:
        self._trigger_bus.register(event, hook)

    @property
    def trigger_bus(self) -> TriggerBus:
        return self._trigger_bus
