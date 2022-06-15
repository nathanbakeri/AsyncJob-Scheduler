"""State tracking helpers for ChronoPulse."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass(frozen=True)
class SchedulerSnapshot:
    pending: int
    active: int
    last_job: Optional[str]
    concurrency: int
    captured_at: datetime = field(default_factory=datetime.utcnow)


class SnapshotStore:
    """Keeps the most recent snapshots and exposes quick helpers."""

    def __init__(self, history_size: int = 16):
        self._history: List[SchedulerSnapshot] = []
        self._history_size = history_size

    def capture(self, snapshot: SchedulerSnapshot) -> None:
        """Record a snapshot for future inspection."""
        self._history.append(snapshot)
        if len(self._history) > self._history_size:
            self._history.pop(0)

    def latest(self) -> Optional[SchedulerSnapshot]:
        if not self._history:
            return None
        return self._history[-1]

    def all(self) -> List[SchedulerSnapshot]:
        return list(self._history)
