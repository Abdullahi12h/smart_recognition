from django.urls import path, include

urlpatterns = [
    path("students/", include("api.students.urls")),
    path("attendance/", include("api.attendance.urls")),
    path("recognition/", include("api.recognition.urls")),
    path("security/", include("api.security.urls")),
    path("alerts/", include("api.alerts.urls")),
    path("reports/", include("api.reports.urls")),
]
