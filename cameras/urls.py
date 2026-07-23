from django.urls import path
from . import views

urlpatterns = [
    path("", views.CameraListView.as_view(), name="camera_list"),
    path("add/", views.CameraCreateView.as_view(), name="camera_add"),
    path("<int:pk>/", views.CameraDetailView.as_view(), name="camera_detail"),
    path("<int:pk>/edit/", views.CameraUpdateView.as_view(), name="camera_edit"),
    path("<int:pk>/delete/", views.CameraDeleteView.as_view(), name="camera_delete"),
    path("<int:pk>/start/", views.start_camera, name="start_camera"),
    path("<int:pk>/stop/", views.stop_camera, name="stop_camera"),
    path("<int:pk>/stream/", views.camera_stream, name="camera_stream"),
    path("<int:pk>/feed/", views.camera_feed, name="camera_feed"),
]
