import datetime

from django.conf import settings
from django.db import models


class Habit(models.Model):
    """A daily habit a user is tracking."""

    COLOR_CHOICES = [
        ("coral", "Coral"),
        ("teal", "Teal"),
        ("amber", "Amber"),
        ("violet", "Violet"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="habits"
    )
    name = models.CharField(max_length=80)
    description = models.CharField(max_length=200, blank=True)
    color = models.CharField(max_length=20, choices=COLOR_CHOICES, default="coral")
    created_at = models.DateTimeField(auto_now_add=True)
    is_archived = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def checkin_dates(self):
        """Set of dates (as date objects) this habit has a check-in for."""
        return set(self.checkins.values_list("date", flat=True))

    def current_streak(self, today=None):
        """
        Consecutive days checked in, counting backward from today.
        A streak survives one day of grace: if today isn't checked in yet
        but yesterday was, the streak still counts (so a user who hasn't
        logged today doesn't see their streak zeroed out before the day ends).
        """
        today = today or datetime.date.today()
        dates = self.checkin_dates()
        if not dates:
            return 0

        cursor = today
        if cursor not in dates:
            cursor -= datetime.timedelta(days=1)
            if cursor not in dates:
                return 0

        streak = 0
        while cursor in dates:
            streak += 1
            cursor -= datetime.timedelta(days=1)
        return streak

    def longest_streak(self):
        dates = sorted(self.checkin_dates())
        if not dates:
            return 0
        longest = current = 1
        for prev, nxt in zip(dates, dates[1:]):
            if (nxt - prev).days == 1:
                current += 1
                longest = max(longest, current)
            else:
                current = 1
        return longest

    def checked_in_today(self, today=None):
        today = today or datetime.date.today()
        return self.checkins.filter(date=today).exists()

    def total_checkins(self):
        return self.checkins.count()


class CheckIn(models.Model):
    """A single day's completion of a habit."""

    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name="checkins")
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]
        constraints = [
            models.UniqueConstraint(fields=["habit", "date"], name="unique_habit_checkin_per_day")
        ]

    def __str__(self):
        return f"{self.habit.name} — {self.date.isoformat()}"
