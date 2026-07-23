import logging
from celery import shared_task
from django.utils import timezone
from datetime import date, timedelta

logger = logging.getLogger("recognition")


@shared_task
def process_recognition_frame(camera_id, frame_data):
    from services.camera.camera_service import CameraService
    from services.face.face_engine import FaceEngine
    import cv2
    import numpy as np
    import base64

    try:
        frame_bytes = base64.b64decode(frame_data)
        frame_array = np.frombuffer(frame_bytes, dtype=np.uint8)
        frame = cv2.imdecode(frame_array, cv2.IMREAD_COLOR)

        engine = FaceEngine()
        service = CameraService(camera_id)
        processed_frame, results = service.process_frame(frame, engine)
        return {"status": "success", "faces": len(results)}
    except Exception as e:
        logger.error(f"Task processing error: {e}")
        return {"status": "error", "error": str(e)}


@shared_task
def generate_daily_attendance_report():
    from reports.services import ReportGenerator
    today = date.today()
    yesterday = today - timedelta(days=1)
    generator = ReportGenerator()
    generator.generate(
        report_type="daily_attendance",
        date_from=yesterday,
        date_to=today,
        file_format="pdf",
        title=f"Daily Attendance Report - {yesterday}",
    )
    logger.info("Daily attendance report generated")


@shared_task
def generate_weekly_attendance_report():
    from reports.services import ReportGenerator
    today = date.today()
    week_ago = today - timedelta(days=7)
    generator = ReportGenerator()
    generator.generate(
        report_type="weekly_attendance",
        date_from=week_ago,
        date_to=today,
        file_format="pdf",
        title=f"Weekly Attendance Report - {week_ago} to {today}",
    )
    logger.info("Weekly attendance report generated")


@shared_task
def cleanup_old_logs():
    from recognition.models import RecognitionLog, UnknownPerson, NewFace
    from datetime import timedelta
    cutoff = timezone.now() - timedelta(days=90)
    RecognitionLog.objects.filter(recognized_at__lt=cutoff).delete()
    UnknownPerson.objects.filter(detected_at__lt=cutoff).delete()
    NewFace.objects.filter(detected_at__lt=cutoff).delete()
    logger.info("Old logs cleaned up")


@shared_task
def check_idle_sessions():
    from attendance.models import AttendanceSession
    from datetime import timedelta
    idle_cutoff = timezone.now() - timedelta(hours=8)
    idle_sessions = AttendanceSession.objects.filter(
        status="active", started_at__lt=idle_cutoff
    )
    count = idle_sessions.update(status="closed", ended_at=timezone.now())
    if count:
        logger.info(f"Closed {count} idle session(s)")
