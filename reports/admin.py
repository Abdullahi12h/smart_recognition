from django.contrib import admin
from .models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ["title", "report_type", "file_format", "generated_by", "is_ready", "generated_at"]
    list_filter = ["report_type", "file_format", "is_ready"]
    search_fields = ["title"]
    readonly_fields = ["generated_at"]
