from rest_framework import viewsets, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from students.models import Student, StudentFace, Faculty, Department, StudentClass
from .serializers import (
    StudentListSerializer, StudentDetailSerializer, StudentWriteSerializer,
    FacultySerializer, DepartmentSerializer, StudentClassSerializer, StudentFaceSerializer,
)


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all().select_related("faculty", "department", "student_class")
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["faculty", "department", "student_class", "is_active", "is_registered", "gender"]
    search_fields = ["full_name", "student_id", "email", "phone"]

    def get_serializer_class(self):
        if self.action == "list":
            return StudentListSerializer
        if self.action == "retrieve":
            return StudentDetailSerializer
        return StudentWriteSerializer


class FacultyViewSet(viewsets.ModelViewSet):
    queryset = Faculty.objects.all()
    serializer_class = FacultySerializer
    permission_classes = [permissions.IsAuthenticated]


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["faculty"]


class ClassViewSet(viewsets.ModelViewSet):
    queryset = StudentClass.objects.all()
    serializer_class = StudentClassSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["department"]


class FaceViewSet(viewsets.ModelViewSet):
    queryset = StudentFace.objects.all()
    serializer_class = StudentFaceSerializer
    permission_classes = [permissions.IsAuthenticated]


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def register_face_api(request, pk=None):
    try:
        student = Student.objects.get(pk=pk)
    except Student.DoesNotExist:
        return Response({"error": "Student not found"}, status=status.HTTP_404_NOT_FOUND)

    if "image" not in request.FILES:
        return Response({"error": "No image provided"}, status=status.HTTP_400_BAD_REQUEST)

    import cv2
    import numpy as np
    from django.core.files.base import ContentFile

    uploaded = request.FILES["image"]
    raw_bytes = uploaded.read()
    file_array = np.frombuffer(raw_bytes, np.uint8)
    img_array = cv2.imdecode(file_array, cv2.IMREAD_COLOR)

    if img_array is None:
        return Response({"error": "Failed to decode image"}, status=status.HTTP_400_BAD_REQUEST)

    face = StudentFace.objects.create(student=student, image=ContentFile(raw_bytes, name=uploaded.name))

    from services.face.face_engine import FaceEngine
    engine = FaceEngine()
    embedding = engine.generate_embedding(img_array)
    if embedding is not None:
        from students.models import FaceEmbedding
        import pickle
        FaceEmbedding.objects.create(
            student=student,
            face=face,
            embedding=pickle.dumps(embedding),
        )
        student.is_registered = True
        student.save(update_fields=["is_registered"])

    return Response(StudentFaceSerializer(face).data, status=status.HTTP_201_CREATED)
