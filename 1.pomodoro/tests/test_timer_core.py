from datetime import datetime, timezone

from pomodoro.timer.clock import FakeClock
from pomodoro.timer.core import Timer, TimerState


def test_timer_start_pause_resume_complete():
    clock = FakeClock(start=datetime(2026, 1, 1, tzinfo=timezone.utc))
    t = Timer(duration_seconds=15, time_provider=clock)

    assert t.state() == TimerState.IDLE
    t.start()
    assert t.state() == TimerState.RUNNING

    clock.advance(3)
    assert int(t.elapsed_seconds()) == 3

    t.pause()
    assert t.state() == TimerState.PAUSED
    clock.advance(5)
    assert int(t.elapsed_seconds()) == 3

    t.resume()
    assert t.state() == TimerState.RUNNING
    clock.advance(12)
    # elapsed should cap at duration and become completed
    assert t.is_completed()
    assert t.state() == TimerState.COMPLETED
    assert int(t.elapsed_seconds()) == 15


def test_cancel_resets():
    clock = FakeClock(start=datetime(2026, 1, 1, tzinfo=timezone.utc))
    t = Timer(duration_seconds=10, time_provider=clock)
    t.start()
    clock.advance(2)
    t.cancel()
    assert t.state() == TimerState.CANCELED
    assert int(t.elapsed_seconds()) == 0
