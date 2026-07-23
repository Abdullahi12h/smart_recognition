import logging
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.conf import settings

logger = logging.getLogger("security")


class NotificationService:
    def send_alert(self, alert):
        try:
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                "alerts",
                {
                    "type": "new_alert",
                    "alert_id": alert.id,
                    "title": alert.title,
                    "message": alert.message,
                    "alert_type": alert.alert_type,
                    "timestamp": alert.created_at.isoformat(),
                },
            )
        except Exception as e:
            logger.warning(f"WebSocket alert send error: {e}")

    def send_notification(self, notification):
        try:
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                f"user_{notification.recipient.id}",
                {
                    "type": "new_notification",
                    "notification_id": notification.id,
                    "title": notification.title,
                    "message": notification.message,
                    "timestamp": notification.created_at.isoformat(),
                },
            )
        except Exception as e:
            logger.warning(f"WebSocket notification error: {e}")

    def broadcast_attendance(self, data):
        try:
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                "attendance",
                {
                    "type": "attendance_update",
                    **data,
                },
            )
        except Exception as e:
            logger.warning(f"Attendance broadcast error: {e}")

    def broadcast_camera_frame(self, camera_id, frame_data, results):
        try:
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                f"camera_{camera_id}",
                {
                    "type": "camera_frame",
                    "frame": frame_data,
                    "results": results,
                },
            )
        except Exception as e:
            logger.warning(f"Camera broadcast error: {e}")
