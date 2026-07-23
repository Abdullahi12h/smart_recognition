from django.urls import re_path
from attendance.consumers import AttendanceConsumer
from alerts.consumers import AlertConsumer
from recognition.consumers import RecognitionConsumer
from cameras.consumers import CameraConsumer

websocket_urlpatterns = [
    re_path(r"ws/attendance/$", AttendanceConsumer.as_asgi()),
    re_path(r"ws/alerts/$", AlertConsumer.as_asgi()),
    re_path(r"ws/recognition/$", RecognitionConsumer.as_asgi()),
    re_path(r"ws/camera/(?P<camera_id>\d+)/$", CameraConsumer.as_asgi()),
]
