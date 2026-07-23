from django.contrib import admin
from .models import Classroom, Enrollment, SecurityIncident


class EnrollmentInline(admin.TabularInline):
    model = Enrollment
    extra = 0
    readonly_fields = ["enrolled_at"]


@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "location", "capacity", "camera", "is_active"]
    list_filter = ["is_active"]
    search_fields = ["name", "code", "location"]
    inlines = [EnrollmentInline]


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ["student", "classroom", "enrolled_by", "enrolled_at", "is_active"]
    list_filter = ["is_active"]
    search_fields = ["student__full_name", "classroom__name"]


@admin.register(SecurityIncident)
class SecurityIncidentAdmin(admin.ModelAdmin):
    list_display = ["category", "severity", "status", "student", "classroom", "camera", "detected_at"]
    list_filter = ["category", "severity", "status"]
    search_fields = ["description", "student__full_name"]
    readonly_fields = ["detected_at", "created_at", "updated_at"]
    date_hierarchy = "detected_at"
