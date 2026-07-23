from django.urls import path
from . import views

urlpatterns = [
    path("", views.StudentViewSet.as_view({"get": "list", "post": "create"})),
    path("<uuid:pk>/", views.StudentViewSet.as_view({"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"})),
    path("faculties/", views.FacultyViewSet.as_view({"get": "list", "post": "create"})),
    path("departments/", views.DepartmentViewSet.as_view({"get": "list", "post": "create"})),
    path("classes/", views.ClassViewSet.as_view({"get": "list", "post": "create"})),
    path("faces/", views.FaceViewSet.as_view({"post": "create"})),
    path("<uuid:pk>/register-face/", views.register_face_api, name="api_register_face"),
]
