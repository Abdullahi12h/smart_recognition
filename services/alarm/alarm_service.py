import os
import logging
import threading
from django.conf import settings
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

logger = logging.getLogger("security")


class AlarmService:
    _instance = None
    _alarm_thread = None
    _is_playing = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def play_alarm(self, alarm_type="default"):
        if self._is_playing:
            return

        self._is_playing = True
        self._alarm_thread = threading.Thread(
            target=self._play_sound,
            args=(alarm_type,),
            daemon=True,
        )
        self._alarm_thread.start()

        self._send_websocket_alert(alarm_type)

    def stop_alarm(self):
        self._is_playing = False
        if self._alarm_thread and self._alarm_thread.is_alive():
            self._alarm_thread.join(timeout=1.0)

        try:
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                "alerts",
                {"type": "alarm_stop", "message": "Alarm stopped"},
            )
        except Exception as e:
            logger.warning(f"WebSocket alarm stop error: {e}")

    def _play_sound(self, alarm_type):
        if not settings.ALERT_SETTINGS["ENABLE_SOUND"]:
            return

        alarm_file = settings.ALERT_SETTINGS["ALARM_FILE"]
        if alarm_type == "intruder":
            alarm_file = settings.ALERT_SETTINGS["INTRUDER_ALARM_FILE"]

        if not os.path.exists(alarm_file):
            logger.warning(f"Alarm file not found: {alarm_file}")
            return

        try:
            import pygame
            pygame.mixer.init()
            pygame.mixer.music.load(alarm_file)
            pygame.mixer.music.play(-1)

            while self._is_playing and pygame.mixer.music.get_busy():
                import time
                time.sleep(0.1)

            pygame.mixer.music.stop()
        except ImportError:
            logger.warning("pygame not available for sound playback")
        except Exception as e:
            logger.error(f"Sound playback error: {e}")

    def _send_websocket_alert(self, alarm_type):
        try:
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                "alerts",
                {
                    "type": "alarm_trigger",
                    "alarm_type": alarm_type,
                    "message": f"{alarm_type.title()} alarm triggered!",
                },
            )
        except Exception as e:
            logger.warning(f"WebSocket alarm error: {e}")

    def trigger_intruder_alert(self, incident=None):
        self.play_alarm("intruder")

        from alerts.models import Alert
        alert = Alert.objects.create(
            title="INTRUDER ALERT",
            message="An unauthorized person has been detected!",
            alert_type="danger",
            status="active",
            incident=incident,
            is_global=True,
        )
        self._notify_users(alert)
        return alert

    def trigger_unknown_alert(self, incident=None):
        self.play_alarm("default")

        from alerts.models import Alert
        alert = Alert.objects.create(
            title="Unknown Person Detected",
            message="An unknown person has been detected on camera.",
            alert_type="warning",
            status="active",
            incident=incident,
            is_global=True,
        )
        self._notify_users(alert)
        return alert

    def _notify_users(self, alert):
        from alerts.models import Notification
        from accounts.models import User

        recipients = User.objects.filter(is_active=True, role__in=["admin", "security_officer"])
        notifications = [
            Notification(recipient=user, alert=alert, title=alert.title, message=alert.message)
            for user in recipients
        ]
        Notification.objects.bulk_create(notifications)

        if settings.ALERT_SETTINGS["ENABLE_EMAIL"]:
            self._send_email_notifications(recipients, alert)

    def _send_email_notifications(self, recipients, alert):
        from django.core.mail import send_mail
        try:
            send_mail(
                subject=f"ALERT: {alert.title}",
                message=alert.message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[u.email for u in recipients if u.email],
                fail_silently=True,
            )
        except Exception as e:
            logger.error(f"Email notification error: {e}")
