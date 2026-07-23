from django.urls import path
from . import views

urlpatterns = [
    path("logs/", views.RecognitionLogViewSet.as_view({"get": "list"})),
    path("unknown/", views.UnknownPersonViewSet.as_view({"get": "list", "post": "create"})),
    path("unknown/<int:pk>/review/", views.review_unknown_api, name="api_review_unknown"),
    path("new-faces/", views.NewFaceViewSet.as_view({"get": "list"})),
    path("detect/", views.detect_faces_api, name="api_detect_faces"),
]
