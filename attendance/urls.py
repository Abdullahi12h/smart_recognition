from django.urls import path
from . import views

urlpatterns = [
    path("", views.AttendanceListView.as_view(), name="attendance_list"),
    path("sessions/", views.SessionListView.as_view(), name="session_list"),
    path("sessions/create/", views.SessionCreateView.as_view(), name="session_create"),
    path("sessions/<int:pk>/", views.SessionDetailView.as_view(), name="session_detail"),
    path("sessions/<int:pk>/close/", views.close_session, name="session_close"),
    path("mark/<uuid:student_id>/", views.mark_attendance, name="mark_attendance"),
    path("today/", views.today_attendance, name="today_attendance"),
    path("realtime/", views.realtime_attendance, name="realtime_attendance"),
]
