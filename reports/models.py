from django.db import models
from django.conf import settings


class Report(models.Model):
    REPORT_TYPE_CHOICES = [
        ("daily_attendance", "Daily Attendance"),
        ("weekly_attendance", "Weekly Attendance"),
        ("monthly_attendance", "Monthly Attendance"),
        ("security_incidents", "Security Incidents"),
        ("recognition_summary", "Recognition Summary"),
        ("custom", "Custom Report"),
    ]

    FORMAT_CHOICES = [
        ("pdf", "PDF"),
        ("excel", "Excel"),
        ("csv", "CSV"),
        ("html", "HTML"),
    ]

    title = models.CharField(max_length=200)
    report_type = models.CharField(max_length=30, choices=REPORT_TYPE_CHOICES)
    file_format = models.CharField(max_length=10, choices=FORMAT_CHOICES, default="pdf")
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="generated_reports"
    )
    file = models.FileField(upload_to="reports/%Y/%m/%d/", null=True, blank=True)
    date_from = models.DateField()
    date_to = models.DateField()
    parameters = models.JSONField(default=dict, blank=True)
    is_ready = models.BooleanField(default=False)
    error_message = models.TextField(blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "reports"
        indexes = [
            models.Index(fields=["report_type"]),
            models.Index(fields=["generated_at"]),
            models.Index(fields=["is_ready"]),
        ]
        ordering = ["-generated_at"]

    def __str__(self):
        return f"{self.title} ({self.get_report_type_display()})"
