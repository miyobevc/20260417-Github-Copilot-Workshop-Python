from __future__ import annotations
from datetime import datetime, timezone, timedelta
from typing import Protocol


class TimeProvider(Protocol):
    def now(self) -> datetime:
        ...


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(timezone.utc)


class FakeClock:
    """A simple controllable clock for tests."""

    def __init__(self, start: datetime | None = None):
        self._now = start or datetime(1970, 1, 1, tzinfo=timezone.utc)

    def now(self) -> datetime:
        return self._now

    def advance(self, seconds: float) -> None:
        self._now = self._now + timedelta(seconds=seconds)
