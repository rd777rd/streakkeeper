from django.urls import path

from . import views

app_name = "habits"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("add/", views.add_habit, name="add"),
    path("<int:pk>/", views.habit_detail, name="detail"),
    path("<int:pk>/edit/", views.edit_habit, name="edit"),
    path("<int:pk>/delete/", views.delete_habit, name="delete"),
    path("<int:pk>/toggle/", views.toggle_checkin, name="toggle"),
]
