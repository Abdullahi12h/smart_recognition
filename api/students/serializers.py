from rest_framework import serializers
from students.models import Student, StudentFace, FaceEmbedding, Faculty, Department, StudentClass


class FacultySerializer(serializers.ModelSerializer):
    class Meta:
        model = Faculty
        fields = "__all__"


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = "__all__"


class StudentClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentClass
        fields = "__all__"


class StudentFaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentFace
        fields = ["id", "image", "is_primary", "uploaded_at"]


class FaceEmbeddingSerializer(serializers.ModelSerializer):
    class Meta:
        model = FaceEmbedding
        fields = ["id", "student", "face", "model_name", "created_at"]


class StudentListSerializer(serializers.ModelSerializer):
    faculty_name = serializers.CharField(source="faculty.name", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True)
    class_name = serializers.CharField(source="student_class.name", read_only=True)
    face_count = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = [
            "id", "student_id", "full_name", "email", "phone", "gender",
            "faculty", "faculty_name", "department", "department_name",
            "student_class", "class_name", "is_active", "is_registered",
            "enrollment_date", "face_count",
        ]

    def get_face_count(self, obj):
        return obj.faces.count()


class StudentDetailSerializer(serializers.ModelSerializer):
    faculty = FacultySerializer(read_only=True)
    department = DepartmentSerializer(read_only=True)
    student_class = StudentClassSerializer(read_only=True)
    faces = StudentFaceSerializer(many=True, read_only=True)

    class Meta:
        model = Student
        fields = "__all__"


class StudentWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = [
            "student_id", "full_name", "email", "phone", "gender",
            "date_of_birth", "address", "faculty", "department",
            "student_class", "is_active",
        ]
