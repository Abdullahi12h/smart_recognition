from rest_framework import serializers
from security.models import Classroom, Enrollment, SecurityIncident


class ClassroomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Classroom
        fields = "__all__"


class EnrollmentSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True)
    classroom_name = serializers.CharField(source="classroom.name", read_only=True)

    class Meta:
        model = Enrollment
        fields = "__all__"


class SecurityIncidentSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True, allow_null=True)
    classroom_name = serializers.CharField(source="classroom.name", read_only=True, allow_null=True)
    camera_name = serializers.CharField(source="camera.name", read_only=True, allow_null=True)

    class Meta:
        model = SecurityIncident
        fields = "__all__"
