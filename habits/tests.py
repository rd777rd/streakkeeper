import datetime

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from .models import CheckIn, Habit


def _d(days_ago):
    return datetime.date.today() - datetime.timedelta(days=days_ago)


class HabitStreakTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("dana", password="testpass123")
        self.habit = Habit.objects.create(user=self.user, name="Read")

    def _checkin(self, days_ago):
        CheckIn.objects.create(habit=self.habit, date=_d(days_ago))

    def test_no_checkins_zero_streak(self):
        self.assertEqual(self.habit.current_streak(), 0)
        self.assertEqual(self.habit.longest_streak(), 0)

    def test_checked_in_today_counts_as_one(self):
        self._checkin(0)
        self.assertEqual(self.habit.current_streak(), 1)

    def test_consecutive_days_streak(self):
        for i in range(5):
            self._checkin(i)
        self.assertEqual(self.habit.current_streak(), 5)

    def test_grace_window_yesterday_still_counts(self):
        # No check-in today, but yesterday and the day before were checked —
        # streak should still read 2, not 0.
        self._checkin(1)
        self._checkin(2)
        self.assertEqual(self.habit.current_streak(), 2)

    def test_gap_two_days_ago_breaks_streak(self):
        # Today missing AND yesterday missing -> streak is broken even if
        # there's a check-in two days ago.
        self._checkin(2)
        self.assertEqual(self.habit.current_streak(), 0)

    def test_longest_streak_survives_a_broken_current_streak(self):
        for i in [10, 9, 8, 7, 0]:
            self._checkin(i)
        self.assertEqual(self.habit.longest_streak(), 4)
        self.assertEqual(self.habit.current_streak(), 1)

    def test_unique_constraint_one_checkin_per_day(self):
        self._checkin(0)
        with self.assertRaises(Exception):
            CheckIn.objects.create(habit=self.habit, date=_d(0))


class HabitViewAccessTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("dana", password="testpass123")
        self.other = User.objects.create_user("sam", password="testpass123")
        self.habit = Habit.objects.create(user=self.user, name="Meditate")
        self.client = Client()

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("habits:dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)

    def test_dashboard_lists_own_habits(self):
        self.client.login(username="dana", password="testpass123")
        response = self.client.get(reverse("habits:dashboard"))
        self.assertContains(response, "Meditate")

    def test_cannot_view_another_users_habit(self):
        self.client.login(username="sam", password="testpass123")
        response = self.client.get(reverse("habits:detail", args=[self.habit.pk]))
        self.assertEqual(response.status_code, 404)

    def test_toggle_checkin_creates_and_removes(self):
        self.client.login(username="dana", password="testpass123")
        url = reverse("habits:toggle", args=[self.habit.pk])

        response = self.client.post(url, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["checked"])
        self.assertEqual(self.habit.checkins.count(), 1)

        response = self.client.post(url, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertFalse(response.json()["checked"])
        self.assertEqual(self.habit.checkins.count(), 0)

    def test_toggle_checkin_requires_login(self):
        url = reverse("habits:toggle", args=[self.habit.pk])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)

    def test_add_habit(self):
        self.client.login(username="dana", password="testpass123")
        response = self.client.post(
            reverse("habits:add"), {"name": "Stretch", "description": "", "color": "teal"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Habit.objects.filter(user=self.user, name="Stretch").exists())

    def test_delete_habit_removes_it(self):
        self.client.login(username="dana", password="testpass123")
        response = self.client.post(reverse("habits:delete", args=[self.habit.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Habit.objects.filter(pk=self.habit.pk).exists())


class SignUpTests(TestCase):
    def test_signup_creates_user_and_logs_in(self):
        client = Client()
        response = client.post(
            reverse("accounts:signup"),
            {"username": "newuser", "password1": "a-strong-pass-1", "password2": "a-strong-pass-1"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_home_redirects_authenticated_user_to_dashboard(self):
        User.objects.create_user("dana", password="testpass123")
        client = Client()
        client.login(username="dana", password="testpass123")
        response = client.get(reverse("home"))
        self.assertRedirects(response, reverse("habits:dashboard"))
