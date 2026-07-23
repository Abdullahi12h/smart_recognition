from django.urls import path
from . import views

urlpatterns = [
    path("", views.AlertListView.as_view(), name="alert_list"),
    path("<int:pk>/acknowledge/", views.acknowledge_alert, name="acknowledge_alert"),
    path("<int:pk>/dismiss/", views.dismiss_alert, name="dismiss_alert"),
    path("notifications/", views.NotificationListView.as_view(), name="notification_list"),
    path("notifications/read-all/", views.mark_all_read, name="mark_all_read"),
    path("notifications/<int:pk>/read/", views.mark_read, name="mark_read"),
]
