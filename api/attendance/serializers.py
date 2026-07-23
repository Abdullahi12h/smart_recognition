from rest_framework import serializers
from attendance.models import Attendance, AttendanceSession


class AttendanceSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttendanceSession
        fields = "__all__"


class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True)
    student_id = serializers.CharField(source="student.student_id", read_only=True)

    class Meta:
        model = Attendance
        fields = [
            "id", "student", "student_name", "student_id", "session",
            "date", "time_in", "time_out", "status", "confidence",
            "camera", "is_auto", "created_at",
        ]


class AttendanceMarkSerializer(serializers.Serializer):
    student_id = serializers.CharField()
    session_id = serializers.IntegerField(required=False)
    confidence = serializers.FloatField(default=0.0)
    camera_id = serializers.IntegerField(required=False)
