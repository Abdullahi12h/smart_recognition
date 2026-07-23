import logging
from datetime import date, datetime
from django.conf import settings
from django.utils import timezone
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

logger = logging.getLogger("recognition")


class AttendanceService:
    def mark_attendance(self, student, session=None, confidence=0.0, camera=None, marked_by=None, is_auto=True):
        from attendance.models import Attendance, AttendanceSession

        today = date.today()
        now = timezone.now()

        window_minutes = settings.ATTENDANCE_SETTINGS["DUPLICATE_WINDOW_MINUTES"]

        recent = Attendance.objects.filter(
            student=student,
            date=today,
            time_in__gte=(now - timezone.timedelta(minutes=window_minutes)).time(),
        ).exists()

        if recent:
            logger.info(f"Duplicate attendance blocked for {student.full_name}")
            return None

        session_to_use = session
        if session_to_use is None:
            session_to_use = AttendanceSession.objects.filter(
                status="active"
            ).first()

        attendance = Attendance.objects.create(
            student=student,
            session=session_to_use,
            date=today,
            time_in=now.time(),
            status="present",
            confidence=confidence,
            camera=camera,
            marked_by=marked_by,
            is_auto=is_auto,
        )

        self._broadcast_attendance(attendance)
        logger.info(f"Attendance marked for {student.full_name} with confidence {confidence:.2f}")
        return attendance

    def _broadcast_attendance(self, attendance):
        try:
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                "attendance",
                {
                    "type": "attendance_update",
                    "student_id": str(attendance.student.id),
                    "student_name": attendance.student.full_name,
                    "student_code": attendance.student.student_id,
                    "status": attendance.status,
                    "confidence": attendance.confidence,
                    "timestamp": attendance.time_in.isoformat(),
                },
            )
        except Exception as e:
            logger.warning(f"Broadcast error: {e}")
