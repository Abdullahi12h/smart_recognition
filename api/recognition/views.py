from rest_framework import viewsets, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from recognition.models import RecognitionLog, UnknownPerson, NewFace
from .serializers import RecognitionLogSerializer, UnknownPersonSerializer, NewFaceSerializer


class RecognitionLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = RecognitionLog.objects.all().select_related("student", "camera")
    serializer_class = RecognitionLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["is_known", "student", "camera"]
    search_fields = ["student__full_name"]


class UnknownPersonViewSet(viewsets.ModelViewSet):
    queryset = UnknownPerson.objects.all().select_related("camera")
    serializer_class = UnknownPersonSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["is_alerted", "is_reviewed", "camera"]


class NewFaceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = NewFace.objects.all().select_related("camera")
    serializer_class = NewFaceSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["is_registered", "camera"]


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def review_unknown_api(request, pk=None):
    try:
        unknown = UnknownPerson.objects.get(pk=pk)
    except UnknownPerson.DoesNotExist:
        return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)
    unknown.is_reviewed = True
    unknown.save(update_fields=["is_reviewed"])
    return Response({"status": "reviewed"})


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def detect_faces_api(request):
    import base64
    import cv2
    import numpy as np
    from services.face.face_engine import FaceEngine
    from services.recognition.recognition_service import RecognitionService
    from services.alarm.alarm_service import AlarmService
    from django.conf import settings

    data = request.data
    image_data = data.get("image")
    if not image_data:
        return Response({"error": "No image data"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        if "," in image_data:
            image_data = image_data.split(",")[1]
        img_bytes = base64.b64decode(image_data)
        img_array = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        if frame is None:
            return Response({"error": "Failed to decode image"}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({"error": f"Image decode error: {e}"}, status=status.HTTP_400_BAD_REQUEST)

    engine = FaceEngine()
    if engine.model is None:
        return Response({"error": "Face model not loaded"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

    results = engine.recognize_faces_in_image(frame)

    unknown_detected = False
    alarm_triggered = False
    detection_results = []

    for r in results:
        student = r.get("student")
        is_known = r.get("is_known", False)
        confidence = r.get("confidence", 0.0)
        bbox = r.get("bbox")

        if is_known and student:
            detection_results.append({
                "is_known": True,
                "student_name": student.full_name,
                "student_id": student.student_id,
                "confidence": round(confidence, 3),
                "bbox": bbox,
            })
            if confidence >= settings.ATTENDANCE_SETTINGS["MIN_CONFIDENCE"]:
                from services.attendance.attendance_service import AttendanceService
                AttendanceService().mark_attendance(student=student, confidence=confidence, is_auto=True)
        else:
            unknown_detected = True
            detection_results.append({
                "is_known": False,
                "student_name": None,
                "confidence": round(confidence, 3),
                "bbox": bbox,
            })

    if unknown_detected and not alarm_triggered:
        alarm_triggered = True
        AlarmService().play_alarm("default")

    RecognitionService().log_recognition(
        {"is_known": False, "confidence": 0.0, "student": None, "bbox": None},
        camera=None,
    )

    return Response({
        "faces": detection_results,
        "face_count": len(results),
        "unknown_detected": unknown_detected,
        "alarm_triggered": alarm_triggered,
    })
