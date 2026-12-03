from datetime import date, timedelta
from dataclasses import dataclass

@dataclass(frozen=True)
class Streak:
    current: int
    longest: int
    active_days: int

def calculate_streak(days, today: date) -> Streak:
    active = {d for d in days if d <= today}
    cursor = today if today in active else today - timedelta(days=1)
    current = 0
    while cursor in active:
        current += 1
        cursor -= timedelta(days=1)
    longest = run = 0
    previous = None
    for day in sorted(active):
        run = run + 1 if previous and day - previous == timedelta(days=1) else 1
        longest = max(longest, run)
        previous = day
    return Streak(current, longest, len(active))
