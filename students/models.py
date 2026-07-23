import uuid
from django.db import models
from django.core.validators import RegexValidator, EmailValidator


class Faculty(models.Model):
    name = models.CharField(max_length=200, unique=True)
    code = models.CharField(max_length=20, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "faculties"
        verbose_name_plural = "Faculties"
        indexes = [models.Index(fields=["name"])]

    def __str__(self):
        return self.name


class Department(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name="departments")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "departments"
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["faculty"]),
        ]
        unique_together = [("name", "faculty")]

    def __str__(self):
        return f"{self.name} ({self.faculty.code})"


class StudentClass(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="classes")
    year = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "student_classes"
        verbose_name_plural = "Student Classes"
        indexes = [models.Index(fields=["code"])]

    def __str__(self):
        return f"{self.name} ({self.code})"


class Student(models.Model):
    GENDER_CHOICES = [("M", "Male"), ("F", "Female"), ("O", "Other")]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student_id = models.CharField(max_length=50, unique=True, validators=[RegexValidator(r"^[A-Z0-9\-]+$")])
    full_name = models.CharField(max_length=200)
    email = models.EmailField(validators=[EmailValidator()], blank=True)
    phone = models.CharField(max_length=20, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, default="M")
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True)

    faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, related_name="students")
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name="students")
    student_class = models.ForeignKey(StudentClass, on_delete=models.SET_NULL, null=True, blank=True, related_name="students")

    is_active = models.BooleanField(default=True)
    is_registered = models.BooleanField(default=False)
    enrollment_date = models.DateField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "students"
        verbose_name = "Student"
        verbose_name_plural = "Students"
        indexes = [
            models.Index(fields=["student_id"]),
            models.Index(fields=["full_name"]),
            models.Index(fields=["faculty"]),
            models.Index(fields=["department"]),
            models.Index(fields=["is_active"]),
            models.Index(fields=["student_class"]),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.student_id})"


class StudentFace(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="faces")
    image = models.ImageField(upload_to="faces/%Y/%m/%d/")
    is_primary = models.BooleanField(default=False)
    metadata = models.JSONField(default=dict, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "student_faces"
        verbose_name = "Student Face"
        verbose_name_plural = "Student Faces"
        indexes = [
            models.Index(fields=["student"]),
            models.Index(fields=["is_primary"]),
        ]

    def __str__(self):
        return f"Face of {self.student.full_name}"


class FaceEmbedding(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="embeddings")
    face = models.ForeignKey(StudentFace, on_delete=models.CASCADE, related_name="embeddings")
    embedding = models.BinaryField()
    dimension = models.IntegerField(default=512)
    model_name = models.CharField(max_length=50, default="buffalo_l")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "face_embeddings"
        verbose_name = "Face Embedding"
        verbose_name_plural = "Face Embeddings"
        indexes = [
            models.Index(fields=["student"]),
            models.Index(fields=["model_name"]),
        ]

    def __str__(self):
        return f"Embedding of {self.student.full_name}"
