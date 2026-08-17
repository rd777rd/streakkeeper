from django.contrib import admin

from .models import CheckIn, Habit


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "color", "is_archived", "created_at")
    list_filter = ("color", "is_archived")
    search_fields = ("name", "user__username")


@admin.register(CheckIn)
class CheckInAdmin(admin.ModelAdmin):
    list_display = ("habit", "date", "created_at")
    list_filter = ("date",)
