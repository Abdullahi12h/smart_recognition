from rest_framework import viewsets, permissions
from security.models import Classroom, Enrollment, SecurityIncident
from .serializers import ClassroomSerializer, EnrollmentSerializer, SecurityIncidentSerializer


class IncidentViewSet(viewsets.ModelViewSet):
    queryset = SecurityIncident.objects.all().select_related("student", "classroom", "camera")
    serializer_class = SecurityIncidentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["category", "severity", "status", "student", "camera"]
    search_fields = ["description"]


class ClassroomViewSet(viewsets.ModelViewSet):
    queryset = Classroom.objects.all()
    serializer_class = ClassroomSerializer
    permission_classes = [permissions.IsAuthenticated]


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all().select_related("student", "classroom")
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["student", "classroom", "is_active"]
