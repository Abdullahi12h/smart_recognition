from django.urls import path
from . import views

urlpatterns = [
    path("", views.StudentListView.as_view(), name="student_list"),
    path("add/", views.StudentCreateView.as_view(), name="student_add"),
    path("<uuid:pk>/", views.StudentDetailView.as_view(), name="student_detail"),
    path("<uuid:pk>/edit/", views.StudentUpdateView.as_view(), name="student_edit"),
    path("<uuid:pk>/delete/", views.StudentDeleteView.as_view(), name="student_delete"),
    path("<uuid:pk>/register-face/", views.register_face, name="register_face"),
    path("faculties/", views.faculty_list, name="faculty_list"),
    path("departments/", views.department_list, name="department_list"),
    path("classes/", views.class_list, name="class_list"),
]
