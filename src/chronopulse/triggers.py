"""Trigger handling for ChronoPulse job lifecycle events."""

from collections import defaultdict
from typing import Any, Awaitable, Callable, Dict, List

Trigger = Callable[..., Awaitable[None]]


class TriggerBus:
    """Simple pub/sub surface for scheduler hooks."""

    def __init__(self):
        self._hooks: Dict[str, List[Trigger]] = defaultdict(list)

    def register(self, event: str, hook: Trigger) -> None:
        self._hooks[event].append(hook)

    async def emit(self, event: str, **context: Any) -> None:
        hooks = list(self._hooks.get(event, []))
        for hook in hooks:
            try:
                await hook(**context)
            except Exception:  # pragma: no cover
                # Keep emit resilient; hooks should not stop the loop.
                continue
