import cv2
import logging
import threading
import base64
import numpy as np
from datetime import datetime
from django.conf import settings
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

logger = logging.getLogger("recognition")


class CameraService:
    _instances = {}

    def __new__(cls, camera_id):
        if camera_id not in cls._instances:
            instance = super().__new__(cls)
            instance._initialized = False
            cls._instances[camera_id] = instance
        return cls._instances[camera_id]

    def __init__(self, camera_id):
        if self._initialized:
            return
        self._initialized = True
        self.camera_id = camera_id
        self.cap = None
        self.is_running = False
        self.thread = None
        self.frame_skip = settings.FACE_RECOGNITION["SKIP_FRAMES"]
        self.frame_count = 0
        self.lock = threading.Lock()

    def open(self, stream_url=None, camera_type="webcam"):
        try:
            if camera_type == "webcam":
                self.cap = cv2.VideoCapture(0)
            elif camera_type in ("rtsp", "ip"):
                self.cap = cv2.VideoCapture(stream_url)
            elif camera_type == "file":
                self.cap = cv2.VideoCapture(stream_url)
            else:
                self.cap = cv2.VideoCapture(0)

            if not self.cap.isOpened():
                logger.error(f"Failed to open camera {self.camera_id}")
                return False

            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            logger.info(f"Camera {self.camera_id} opened successfully")
            return True
        except Exception as e:
            logger.error(f"Camera open error: {e}")
            return False

    def read_frame(self):
        if self.cap is None:
            return None
        with self.lock:
            ret, frame = self.cap.read()
        if ret:
            return frame
        return None

    def encode_frame(self, frame, quality=80):
        _, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
        return base64.b64encode(buffer).decode("utf-8")

    def draw_detection(self, frame, results):
        for result in results:
            bbox = result.get("bbox")
            if bbox is None:
                continue
            x1, y1, x2, y2 = [int(v) for v in bbox[:4]]
            student = result.get("student")
            confidence = result.get("confidence", 0)
            is_known = result.get("is_known", False)

            if is_known and student:
                color = (0, 255, 0)
                label = f"{student.full_name} ({confidence:.2f})"
            else:
                color = (0, 0, 255)
                label = f"UNKNOWN ({confidence:.2f})"

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, label, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        return frame

    def process_frame(self, frame, face_engine, mark_attendance=True):
        from services.recognition.recognition_service import RecognitionService
        recog_service = RecognitionService()

        results = recog_service.process_frame(frame, face_engine)

        if results:
            from recognition.models import RecognitionLog
            from cameras.models import Camera
            from django.utils import timezone

            try:
                camera = Camera.objects.get(id=self.camera_id)
            except Camera.DoesNotExist:
                camera = None

            for result in results:
                recog_service.log_recognition(
                    result=result,
                    camera=camera,
                    face_engine=face_engine,
                    mark_attendance=mark_attendance,
                )

        frame = self.draw_detection(frame, results)
        return frame, results

    def start_stream(self, callback=None, face_engine=None, mark_attendance=True):
        if self.is_running:
            return

        self.is_running = True
        self.thread = threading.Thread(
            target=self._stream_loop,
            args=(callback, face_engine, mark_attendance),
            daemon=True,
        )
        self.thread.start()
        logger.info(f"Camera {self.camera_id} stream started")

    def _stream_loop(self, callback, face_engine, mark_attendance):
        from services.face.face_engine import FaceEngine
        if face_engine is None:
            face_engine = FaceEngine()

        channel_layer = get_channel_layer()

        while self.is_running:
            frame = self.read_frame()
            if frame is None:
                continue

            self.frame_count += 1
            results = []

            if self.frame_count % (self.frame_skip + 1) == 0:
                frame, results = self.process_frame(frame, face_engine, mark_attendance)

            encoded = self.encode_frame(frame)

            try:
                async_to_sync(channel_layer.group_send)(
                    f"camera_{self.camera_id}",
                    {
                        "type": "camera_frame",
                        "frame": encoded,
                        "timestamp": datetime.now().isoformat(),
                        "results": [
                            {
                                "is_known": r.get("is_known", False),
                                "confidence": r.get("confidence", 0.0),
                                "student_name": r["student"].full_name if r.get("student") else None,
                                "bbox": r.get("bbox"),
                            }
                            for r in results
                        ],
                    },
                )
            except Exception as e:
                logger.warning(f"WebSocket send error: {e}")

            if callback:
                callback(frame, results)

    def stop(self):
        self.is_running = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=2.0)
        if self.cap:
            self.cap.release()
            self.cap = None
        logger.info(f"Camera {self.camera_id} stopped")

    def release(self):
        self.stop()
        if self.camera_id in self._instances:
            del self._instances[self.camera_id]
