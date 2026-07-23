from django.contrib import admin
from .models import AttendanceSession, Attendance


class AttendanceInline(admin.TabularInline):
    model = Attendance
    extra = 0
    readonly_fields = ["time_in", "time_out", "confidence", "created_at"]


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    list_display = ["name", "started_by", "started_at", "ended_at", "status"]
    list_filter = ["status"]
    search_fields = ["name"]
    inlines = [AttendanceInline]
    readonly_fields = ["started_at"]
    date_hierarchy = "started_at"


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ["student", "date", "time_in", "status", "confidence", "camera", "is_auto"]
    list_filter = ["status", "date", "is_auto"]
    search_fields = ["student__full_name", "student__student_id"]
    readonly_fields = ["time_in", "created_at", "updated_at"]
    date_hierarchy = "date"
