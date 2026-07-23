from django.contrib import admin
from .models import Faculty, Department, StudentClass, Student, StudentFace, FaceEmbedding


class StudentFaceInline(admin.TabularInline):
    model = StudentFace
    extra = 1


class FaceEmbeddingInline(admin.TabularInline):
    model = FaceEmbedding
    extra = 0
    readonly_fields = ["dimension", "model_name", "created_at"]


@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "created_at"]
    search_fields = ["name", "code"]


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "faculty"]
    list_filter = ["faculty"]
    search_fields = ["name", "code"]


@admin.register(StudentClass)
class StudentClassAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "department", "year"]
    list_filter = ["department", "year"]
    search_fields = ["name", "code"]


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ["student_id", "full_name", "faculty", "department", "student_class", "is_active", "is_registered"]
    list_filter = ["faculty", "department", "student_class", "is_active", "is_registered"]
    search_fields = ["student_id", "full_name", "email", "phone"]
    inlines = [StudentFaceInline, FaceEmbeddingInline]
    readonly_fields = ["id", "created_at", "updated_at"]
    date_hierarchy = "enrollment_date"


@admin.register(StudentFace)
class StudentFaceAdmin(admin.ModelAdmin):
    list_display = ["student", "is_primary", "uploaded_at"]
    list_filter = ["is_primary"]
    search_fields = ["student__full_name", "student__student_id"]


@admin.register(FaceEmbedding)
class FaceEmbeddingAdmin(admin.ModelAdmin):
    list_display = ["student", "model_name", "dimension", "created_at"]
    list_filter = ["model_name"]
    search_fields = ["student__full_name"]
    readonly_fields = ["created_at"]
