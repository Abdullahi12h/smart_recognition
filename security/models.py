from django.db import models
from django.conf import settings


class Classroom(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True)
    location = models.CharField(max_length=200, blank=True)
    capacity = models.IntegerField(default=0)
    camera = models.ForeignKey("cameras.Camera", on_delete=models.SET_NULL, null=True, blank=True, related_name="classrooms")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "classrooms"
        indexes = [
            models.Index(fields=["code"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"


class Enrollment(models.Model):
    student = models.ForeignKey("students.Student", on_delete=models.CASCADE, related_name="enrollments")
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="enrollments_made"
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "enrollments"
        indexes = [
            models.Index(fields=["student", "classroom"]),
            models.Index(fields=["is_active"]),
        ]
        unique_together = [("student", "classroom")]

    def __str__(self):
        return f"{self.student.full_name} enrolled in {self.classroom.name}"


class SecurityIncident(models.Model):
    CATEGORY_CHOICES = [
        ("unknown_person", "Unknown Person"),
        ("new_face", "New Face"),
        ("unauthorized_student", "Unauthorized Student"),
        ("suspicious_activity", "Suspicious Activity"),
        ("intrusion", "Intrusion"),
        ("other", "Other"),
    ]

    SEVERITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]

    STATUS_CHOICES = [
        ("new", "New"),
        ("investigating", "Investigating"),
        ("resolved", "Resolved"),
        ("dismissed", "Dismissed"),
    ]

    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="unknown_person")
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default="medium")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    student = models.ForeignKey("students.Student", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents")
    classroom = models.ForeignKey(Classroom, on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents")
    camera = models.ForeignKey("cameras.Camera", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents")
    description = models.TextField()
    evidence_image = models.ImageField(upload_to="incidents/%Y/%m/%d/", null=True, blank=True)
    detected_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents_detected"
    )
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents_resolved"
    )
    resolution_notes = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    detected_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "security_incidents"
        indexes = [
            models.Index(fields=["category"]),
            models.Index(fields=["severity"]),
            models.Index(fields=["status"]),
            models.Index(fields=["detected_at"]),
            models.Index(fields=["student"]),
            models.Index(fields=["camera"]),
        ]
        ordering = ["-detected_at"]

    def __str__(self):
        return f"{self.get_category_display()} - {self.get_severity_display()} @ {self.detected_at}"
