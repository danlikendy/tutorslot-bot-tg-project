import asyncio
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch

from app.services import slot_service as slots


def test_daily_view_matches_calendar():
    now = datetime(2026, 12, 25, 17)
    with patch.object(slots, "_occupied_datetimes", new_callable=AsyncMock, return_value=set()) as busy:
        days = asyncio.run(slots.SlotService.available_days(None, now=now))
        for offset in range(-1, slots.WINDOW_DAYS + 2):
            day = now.date() + timedelta(days=offset)
            times = asyncio.run(slots.SlotService.available_times_for_day(None, day, now=now))
            assert len(times) == days.get(day, 0)
            assert all(t >= now and t.weekday() < 5 for t in times)
        busy.assert_called_with(None, now)


def test_study_window_with_single_and_recurring_bookings():
    now = datetime(2027, 1, 4, 17)
    busy = {now.replace(minute=45), now.replace(hour=19, minute=30),
            now.replace(minute=45) + timedelta(days=7)}
    with patch.object(slots, "_occupied_datetimes", new_callable=AsyncMock, return_value=busy):
        days = asyncio.run(slots.SlotService.available_days(None, now=now))
        assert now.date() not in days
        assert days[now.date() + timedelta(days=7)] == 2
        assert sum(days.values()) == 26


def test_off_grid_start_does_not_block_a_different_start():
    now = datetime(2027, 1, 4, 17)
    with patch.object(slots, "_occupied_datetimes", new_callable=AsyncMock,
                      return_value={now.replace(minute=50)}):
        times = asyncio.run(slots.SlotService.available_times_for_day(None, now.date(), now=now))
        assert times == [now.replace(minute=45), now.replace(hour=19, minute=30)]
