import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import HabitForm
from .models import CheckIn, Habit

HEATMAP_DAYS = 84  # 12 weeks, matches the dashboard + detail calendar grid


def _heatmap(habit, days=HEATMAP_DAYS):
    """Last `days` days as a list of {date, checked} dicts, oldest first."""
    today = datetime.date.today()
    checked_dates = habit.checkin_dates()
    start = today - datetime.timedelta(days=days - 1)
    return [
        {
            "date": start + datetime.timedelta(days=i),
            "checked": (start + datetime.timedelta(days=i)) in checked_dates,
        }
        for i in range(days)
    ]


@login_required
def dashboard(request):
    habits = request.user.habits.filter(is_archived=False)
    today = datetime.date.today()
    habit_rows = [
        {
            "habit": habit,
            "checked_today": habit.checked_in_today(today),
            "streak": habit.current_streak(today),
        }
        for habit in habits
    ]
    return render(
        request,
        "habits/dashboard.html",
        {"habit_rows": habit_rows, "today": today, "has_habits": habits.exists()},
    )


@login_required
def add_habit(request):
    if request.method == "POST":
        form = HabitForm(request.POST)
        if form.is_valid():
            habit = form.save(commit=False)
            habit.user = request.user
            habit.save()
            messages.success(request, f'"{habit.name}" is on your list. Check in whenever you do it.')
            return redirect("habits:dashboard")
    else:
        form = HabitForm()
    return render(request, "habits/habit_form.html", {"form": form, "mode": "add"})


@login_required
def edit_habit(request, pk):
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    if request.method == "POST":
        form = HabitForm(request.POST, instance=habit)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{habit.name}" updated.')
            return redirect("habits:detail", pk=habit.pk)
    else:
        form = HabitForm(instance=habit)
    return render(request, "habits/habit_form.html", {"form": form, "mode": "edit", "habit": habit})


@login_required
@require_POST
def delete_habit(request, pk):
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    name = habit.name
    habit.delete()
    messages.info(request, f'"{name}" was removed.')
    return redirect("habits:dashboard")


@login_required
def habit_detail(request, pk):
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    today = datetime.date.today()
    weeks = [_heatmap(habit)[i : i + 7] for i in range(0, HEATMAP_DAYS, 7)]
    return render(
        request,
        "habits/habit_detail.html",
        {
            "habit": habit,
            "weeks": weeks,
            "checked_today": habit.checked_in_today(today),
            "streak": habit.current_streak(today),
            "longest": habit.longest_streak(),
            "total": habit.total_checkins(),
        },
    )


@login_required
@require_POST
def toggle_checkin(request, pk):
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    today = datetime.date.today()
    checkin = CheckIn.objects.filter(habit=habit, date=today).first()
    if checkin:
        checkin.delete()
        checked = False
    else:
        CheckIn.objects.create(habit=habit, date=today)
        checked = True

    payload = {"checked": checked, "streak": habit.current_streak(today)}

    if request.headers.get("Accept") == "application/json" or request.headers.get(
        "X-Requested-With"
    ) == "XMLHttpRequest":
        return JsonResponse(payload)

    return redirect(request.POST.get("next") or "habits:dashboard")
