from django.contrib import admin
from django.urls import include, path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("robots.txt", views.robots_txt, name="robots"),
    path("sitemap.xml", views.sitemap_xml, name="sitemap"),
    path("accounts/", include("accounts.urls")),
    path("habits/", include("habits.urls")),
    path("admin/", admin.site.urls),
]
