from django.urls import path
from . import views

urlpatterns = [
    path("incidents/", views.IncidentViewSet.as_view({"get": "list", "post": "create"})),
    path("incidents/<int:pk>/", views.IncidentViewSet.as_view({"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"})),
    path("classrooms/", views.ClassroomViewSet.as_view({"get": "list", "post": "create"})),
    path("classrooms/<int:pk>/", views.ClassroomViewSet.as_view({"get": "retrieve"})),
    path("enrollments/", views.EnrollmentViewSet.as_view({"get": "list", "post": "create"})),
]
