from datetime import datetime, timezone

from pomodoro.timer.clock import FakeClock


def test_fakeclock_now_and_advance():
    start = datetime(2020, 1, 1, tzinfo=timezone.utc)
    c = FakeClock(start=start)
    assert c.now() == start
    c.advance(10)
    assert c.now().timestamp() == start.timestamp() + 10
