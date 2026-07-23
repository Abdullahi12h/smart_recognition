from django.db import models
from django.conf import settings


class Alert(models.Model):
    TYPE_CHOICES = [
        ("info", "Information"),
        ("warning", "Warning"),
        ("danger", "Danger"),
        ("success", "Success"),
    ]

    STATUS_CHOICES = [
        ("active", "Active"),
        ("acknowledged", "Acknowledged"),
        ("resolved", "Resolved"),
        ("dismissed", "Dismissed"),
    ]

    title = models.CharField(max_length=200)
    message = models.TextField()
    alert_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="warning")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    incident = models.ForeignKey("security.SecurityIncident", on_delete=models.SET_NULL, null=True, blank=True, related_name="alerts")
    camera = models.ForeignKey("cameras.Camera", on_delete=models.SET_NULL, null=True, blank=True, related_name="alerts")
    triggered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="alerts_triggered"
    )
    acknowledged_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="alerts_acknowledged"
    )
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    is_global = models.BooleanField(default=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "alerts"
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["alert_type"]),
            models.Index(fields=["created_at"]),
            models.Index(fields=["is_global"]),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.get_alert_type_display()}] {self.title}"


class Notification(models.Model):
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE, related_name="notifications", null=True, blank=True)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    is_emailed = models.BooleanField(default=False)
    is_sms_sent = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notifications"
        indexes = [
            models.Index(fields=["recipient", "is_read"]),
            models.Index(fields=["created_at"]),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"Notification for {self.recipient.username}: {self.title}"
