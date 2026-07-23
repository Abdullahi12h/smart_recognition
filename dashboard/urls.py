from django.urls import path
from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.dashboard_home, name="home"),
    path("stats/", views.dashboard_stats_json, name="stats_json"),
    path("alerts-feed/", views.alerts_feed, name="alerts_feed"),
]
