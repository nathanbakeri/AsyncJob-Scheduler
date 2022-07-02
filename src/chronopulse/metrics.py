"""Basic telemetry collector that attaches to trigger events."""

import time
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict

from .triggers import TriggerBus


@dataclass
class JobMetric:
    name: str
    event: str
    timestamp: float = field(default_factory=time.time)


class MetricsCollector:
    """Collects counts for lifecycle events and keeps a lightweight log."""

    def __init__(self) -> None:
        self.counters: Counter[str] = Counter()
        self.timeline: Dict[str, JobMetric] = {}

    def bind(self, trigger_bus: TriggerBus) -> None:
        for event in ("job_completed", "job_failed", "job_timeout"):
            trigger_bus.register(event, self._make_hook(event))

    def _make_hook(self, event: str):
        async def _hook(job, **_: Dict[str, object]) -> None:
            self.counters[event] += 1
            metric = JobMetric(name=job.name, event=event)
            key = f"{event}:{job.name}:{metric.timestamp}"
            self.timeline[key] = metric

        return _hook

    def summary(self) -> Dict[str, int]:
        return dict(self.counters)
