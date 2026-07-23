from django.urls import path
from . import views

urlpatterns = [
    path("incidents/", views.IncidentListView.as_view(), name="incident_list"),
    path("incidents/<int:pk>/", views.IncidentDetailView.as_view(), name="incident_detail"),
    path("incidents/<int:pk>/resolve/", views.resolve_incident, name="resolve_incident"),
    path("classrooms/", views.ClassroomListView.as_view(), name="classroom_list"),
    path("classrooms/add/", views.ClassroomCreateView.as_view(), name="classroom_add"),
    path("classrooms/<int:pk>/", views.ClassroomDetailView.as_view(), name="classroom_detail"),
    path("enrollments/", views.EnrollmentListView.as_view(), name="enrollment_list"),
    path("enrollments/add/", views.add_enrollment, name="add_enrollment"),
]
