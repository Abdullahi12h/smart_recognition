from django.urls import path
from . import views

urlpatterns = [
    path("", views.ReportListView.as_view(), name="report_list"),
    path("generate/", views.generate_report, name="generate_report"),
    path("daily/", views.daily_report, name="daily_report"),
    path("weekly/", views.weekly_report, name="weekly_report"),
    path("monthly/", views.monthly_report, name="monthly_report"),
    path("<int:pk>/download/", views.download_report, name="download_report"),
    path("<int:pk>/delete/", views.delete_report, name="delete_report"),
]
