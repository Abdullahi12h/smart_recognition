from datetime import date
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from attendance.models import Attendance, AttendanceSession
from .serializers import AttendanceSerializer, AttendanceSessionSerializer, AttendanceMarkSerializer


class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.all().select_related("student", "session", "camera")
    serializer_class = AttendanceSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["student", "date", "status", "session", "camera", "is_auto"]
    search_fields = ["student__full_name", "student__student_id"]


class SessionViewSet(viewsets.ModelViewSet):
    queryset = AttendanceSession.objects.all()
    serializer_class = AttendanceSessionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["status"]


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def mark_attendance_api(request):
    serializer = AttendanceMarkSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    from students.models import Student
    try:
        student = Student.objects.get(student_id=serializer.validated_data["student_id"])
    except Student.DoesNotExist:
        return Response({"error": "Student not found"}, status=status.HTTP_404_NOT_FOUND)

    session_id = serializer.validated_data.get("session_id")
    confidence = serializer.validated_data.get("confidence", 0.0)
    camera_id = serializer.validated_data.get("camera_id")

    from services.attendance.attendance_service import AttendanceService
    from attendance.models import AttendanceSession
    from cameras.models import Camera

    session = None
    if session_id:
        try:
            session = AttendanceSession.objects.get(id=session_id)
        except AttendanceSession.DoesNotExist:
            pass

    camera = None
    if camera_id:
        try:
            camera = Camera.objects.get(id=camera_id)
        except Camera.DoesNotExist:
            pass

    service = AttendanceService()
    attendance = service.mark_attendance(
        student=student,
        session=session,
        confidence=confidence,
        camera=camera,
        marked_by=request.user,
    )

    if attendance:
        return Response(AttendanceSerializer(attendance).data, status=status.HTTP_201_CREATED)
    return Response({"message": "Already marked"}, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def today_attendance_api(request):
    today = date.today()
    qs = Attendance.objects.filter(date=today).select_related("student", "session")
    serializer = AttendanceSerializer(qs, many=True)
    return Response(serializer.data)
