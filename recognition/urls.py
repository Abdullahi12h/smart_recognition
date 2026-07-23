from django.urls import path
from . import views

urlpatterns = [
    path("logs/", views.RecognitionLogListView.as_view(), name="recognition_logs"),
    path("unknown/", views.UnknownPersonListView.as_view(), name="unknown_persons"),
    path("unknown/<int:pk>/review/", views.review_unknown, name="review_unknown"),
    path("new-faces/", views.NewFaceListView.as_view(), name="new_faces"),
    path("start/", views.start_recognition, name="start_recognition"),
    path("stop/<int:camera_id>/", views.stop_recognition, name="stop_recognition"),
    path("live/", views.live_recognition, name="live_recognition"),
]
