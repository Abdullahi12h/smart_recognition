from django.db import models
from django.conf import settings


class RecognitionLog(models.Model):
    student = models.ForeignKey(
        "students.Student", on_delete=models.SET_NULL, null=True, blank=True, related_name="recognition_logs"
    )
    is_known = models.BooleanField(default=False)
    confidence = models.FloatField(default=0.0)
    camera = models.ForeignKey("cameras.Camera", on_delete=models.SET_NULL, null=True, blank=True, related_name="recognition_logs")
    snapshot = models.ImageField(upload_to="recognition/%Y/%m/%d/", null=True, blank=True)
    bounding_box = models.JSONField(null=True, blank=True)
    landmarks = models.JSONField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    recognized_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "recognition_logs"
        indexes = [
            models.Index(fields=["student"]),
            models.Index(fields=["is_known"]),
            models.Index(fields=["recognized_at"]),
            models.Index(fields=["confidence"]),
            models.Index(fields=["camera"]),
        ]
        ordering = ["-recognized_at"]

    def __str__(self):
        name = self.student.full_name if self.student else "Unknown"
        return f"{name} @ {self.recognized_at}"


class UnknownPerson(models.Model):
    detected_at = models.DateTimeField(auto_now_add=True)
    camera = models.ForeignKey("cameras.Camera", on_delete=models.SET_NULL, null=True, blank=True, related_name="unknown_persons")
    snapshot = models.ImageField(upload_to="unknown/%Y/%m/%d/")
    bounding_box = models.JSONField(null=True, blank=True)
    is_alerted = models.BooleanField(default=False)
    is_reviewed = models.BooleanField(default=False)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "unknown_persons"
        verbose_name_plural = "Unknown Persons"
        indexes = [
            models.Index(fields=["detected_at"]),
            models.Index(fields=["is_alerted"]),
            models.Index(fields=["is_reviewed"]),
            models.Index(fields=["camera"]),
        ]
        ordering = ["-detected_at"]

    def __str__(self):
        return f"Unknown @ {self.detected_at}"


class NewFace(models.Model):
    detected_at = models.DateTimeField(auto_now_add=True)
    camera = models.ForeignKey("cameras.Camera", on_delete=models.SET_NULL, null=True, blank=True, related_name="new_faces")
    snapshot = models.ImageField(upload_to="new_faces/%Y/%m/%d/")
    bounding_box = models.JSONField(null=True, blank=True)
    embedding_hash = models.CharField(max_length=64, db_index=True, null=True, blank=True)
    is_registered = models.BooleanField(default=False)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "new_faces"
        indexes = [
            models.Index(fields=["detected_at"]),
            models.Index(fields=["is_registered"]),
        ]
        ordering = ["-detected_at"]

    def __str__(self):
        return f"New Face @ {self.detected_at}"
