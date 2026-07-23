import cv2
import logging
import numpy as np
from datetime import datetime
from django.conf import settings

logger = logging.getLogger("recognition")


class RecognitionService:
    def process_frame(self, frame, face_engine):
        if face_engine is None:
            logger.error("Face engine not provided")
            return []

        try:
            results = face_engine.recognize_faces_in_image(frame)
            return results
        except Exception as e:
            logger.error(f"Frame processing error: {e}")
            return []

    def log_recognition(self, result, camera=None, face_engine=None, mark_attendance=True):
        from recognition.models import RecognitionLog, UnknownPerson, NewFace

        student = result.get("student")
        confidence = result.get("confidence", 0.0)
        bbox = result.get("bbox")
        landmarks = result.get("landmarks")
        is_known = result.get("is_known", False)

        snapshot = None

        if is_known and student:
            log = RecognitionLog.objects.create(
                student=student,
                is_known=True,
                confidence=confidence,
                camera=camera,
                bounding_box=bbox,
                landmarks=landmarks,
            )

            if mark_attendance and confidence >= settings.ATTENDANCE_SETTINGS["MIN_CONFIDENCE"]:
                from services.attendance.attendance_service import AttendanceService
                att_service = AttendanceService()
                att_service.mark_attendance(
                    student=student,
                    confidence=confidence,
                    camera=camera,
                    is_auto=True,
                )

            return log

        else:
            log = RecognitionLog.objects.create(
                is_known=False,
                confidence=confidence,
                camera=camera,
                bounding_box=bbox,
                landmarks=landmarks,
            )

            if confidence > 0.2:
                unknown = UnknownPerson.objects.create(
                    camera=camera,
                    bounding_box=bbox,
                    is_alerted=False,
                )

                new_face = NewFace.objects.create(
                    camera=camera,
                    bounding_box=bbox,
                    is_registered=False,
                )

                if face_engine and not unknown.is_alerted:
                    from services.alarm.alarm_service import AlarmService
                    alarm = AlarmService()

                    from security.models import SecurityIncident
                    incident = SecurityIncident.objects.create(
                        category="unknown_person",
                        severity="medium",
                        status="new",
                        camera=camera,
                        description=f"Unknown person detected with confidence {confidence:.2f}",
                    )

                    alarm.trigger_unknown_alert(incident=incident)
                    unknown.is_alerted = True
                    unknown.save(update_fields=["is_alerted"])

            return log
