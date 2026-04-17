from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from enum import Enum, auto
from typing import Optional

from .clock import TimeProvider


class TimerState(Enum):
    IDLE = auto()
    RUNNING = auto()
    PAUSED = auto()
    COMPLETED = auto()
    CANCELED = auto()


@dataclass
class Timer:
    duration_seconds: int
    time_provider: TimeProvider

    _state: TimerState = TimerState.IDLE
    _start_ts: Optional[datetime] = None
    _paused_elapsed: float = 0.0

    def start(self) -> None:
        if self._state == TimerState.RUNNING:
            return
        self._start_ts = self.time_provider.now()
        self._paused_elapsed = 0.0
        self._state = TimerState.RUNNING

    def pause(self) -> None:
        if self._state != TimerState.RUNNING:
            return
        now = self.time_provider.now()
        assert self._start_ts is not None
        self._paused_elapsed += (now - self._start_ts).total_seconds()
        self._start_ts = None
        self._state = TimerState.PAUSED

    def resume(self) -> None:
        if self._state != TimerState.PAUSED:
            return
        self._start_ts = self.time_provider.now()
        self._state = TimerState.RUNNING

    def cancel(self) -> None:
        self._state = TimerState.CANCELED
        self._start_ts = None
        self._paused_elapsed = 0.0

    def _elapsed(self) -> float:
        if self._state == TimerState.RUNNING and self._start_ts is not None:
            now = self.time_provider.now()
            return self._paused_elapsed + (now - self._start_ts).total_seconds()
        if self._state == TimerState.PAUSED:
            return self._paused_elapsed
        if self._state == TimerState.COMPLETED:
            return float(self.duration_seconds)
        return 0.0

    def elapsed_seconds(self) -> float:
        e = self._elapsed()
        if e >= self.duration_seconds and self._state == TimerState.RUNNING:
            self._state = TimerState.COMPLETED
            self._start_ts = None
            self._paused_elapsed = float(self.duration_seconds)
            return float(self.duration_seconds)
        return e

    def remaining_seconds(self) -> float:
        rem = max(0.0, self.duration_seconds - self.elapsed_seconds())
        return rem

    def state(self) -> TimerState:
        # ensure state updates when queried
        _ = self.elapsed_seconds()
        return self._state

    def is_completed(self) -> bool:
        return self.state() == TimerState.COMPLETED
