"""M15 - reminders and timers. Stored in memory (SQLite) so they survive a restart."""
from __future__ import annotations
import time

MAX_AHEAD_S = 7 * 24 * 3600
DAY_S = 24 * 3600


class Scheduler:
    def __init__(self, memory, clock=time.time, utc_offset_minutes=330):
        self.memory, self._clock, self.offset_s = memory, clock, utc_offset_minutes * 60

    def add_in(self, seconds, text) -> tuple[bool, str]:
        if type(seconds) not in (int, float) or not 5 <= seconds <= MAX_AHEAD_S:
            return False, "time must be between 5 seconds and 7 days"
        try:
            self.memory.add_reminder(self._clock() + seconds, text)
        except ValueError as exc:
            return False, str(exc)
        return True, "reminder saved"

    def add_at(self, hour, minute, text, daily=False, tomorrow=False, either=False) -> tuple[bool, str]:
        """Clock-time reminder. Returns (True, "HH:MM") or (False, reason).
        `either` means the person gave a 12-hour time without morning/evening."""
        if type(hour) is not int or type(minute) is not int or not (0 <= hour <= 23 and 0 <= minute <= 59):
            return False, "time must be HH:MM"
        hours = [hour]
        if either and 1 <= hour <= 12:
            if daily or tomorrow:
                hours = [hour if hour >= 7 else hour + 12]      # daytime reading: 8 -> 08:00, 2 -> 14:00
            else:
                hours = [hour % 12, hour % 12 + 12]             # whichever comes next
        now = self._clock()
        midnight = (now + self.offset_s) // DAY_S * DAY_S - self.offset_s
        options = []
        for h in hours:
            due = midnight + h * 3600 + minute * 60
            if tomorrow:
                due += DAY_S
            elif due <= now:
                due += DAY_S
            options.append((due, h))
        due, chosen = min(options)
        try:
            self.memory.add_reminder(max(due, now + 5), text, DAY_S if daily else 0)
        except ValueError as exc:
            return False, str(exc)
        return True, f"{chosen:02d}:{minute:02d}"

    def next_due(self) -> dict | None:
        return self.memory.next_due(self._clock())

    def pending(self) -> list[dict]:
        now = self._clock()
        return [{"id": r["id"], "in_s": max(0, int(r["due"] - now)), "text": r["text"],
                 "announced": r["announced"]} for r in self.memory.pending_reminders()]
