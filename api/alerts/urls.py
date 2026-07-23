from django.urls import path
from . import views

urlpatterns = [
    path("", views.AlertViewSet.as_view({"get": "list", "post": "create"})),
    path("<int:pk>/", views.AlertViewSet.as_view({"get": "retrieve", "patch": "partial_update"})),
    path("notifications/", views.NotificationViewSet.as_view({"get": "list"})),
    path("notifications/<int:pk>/read/", views.mark_notification_read, name="api_mark_read"),
]
