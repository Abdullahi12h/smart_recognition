from django.urls import path
from . import views

urlpatterns = [
    path("", views.AttendanceViewSet.as_view({"get": "list", "post": "create"})),
    path("<int:pk>/", views.AttendanceViewSet.as_view({"get": "retrieve", "put": "update", "delete": "destroy"})),
    path("mark/", views.mark_attendance_api, name="api_mark_attendance"),
    path("today/", views.today_attendance_api, name="api_today_attendance"),
    path("sessions/", views.SessionViewSet.as_view({"get": "list", "post": "create"})),
    path("sessions/<int:pk>/", views.SessionViewSet.as_view({"get": "retrieve", "post": "close"})),
]
