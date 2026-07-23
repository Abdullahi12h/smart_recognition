from django.db import models


class Camera(models.Model):
    STATUS_CHOICES = [
        ("active", "Active"),
        ("inactive", "Inactive"),
        ("error", "Error"),
        ("maintenance", "Maintenance"),
    ]

    TYPE_CHOICES = [
        ("webcam", "Webcam"),
        ("rtsp", "RTSP Camera"),
        ("ip", "IP Camera"),
        ("usb", "USB Camera"),
        ("file", "Video File"),
    ]

    name = models.CharField(max_length=200)
    camera_id = models.CharField(max_length=50, unique=True)
    camera_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="webcam")
    location = models.CharField(max_length=200, blank=True)
    stream_url = models.URLField(max_length=500, blank=True)
    username = models.CharField(max_length=100, blank=True)
    password = models.CharField(max_length=100, blank=True)
    rtsp_port = models.IntegerField(default=554)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="inactive")
    is_recording = models.BooleanField(default=False)
    fps = models.IntegerField(default=30)
    resolution_width = models.IntegerField(default=640)
    resolution_height = models.IntegerField(default=480)
    is_active = models.BooleanField(default=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "cameras"
        verbose_name_plural = "Cameras"
        indexes = [
            models.Index(fields=["camera_id"]),
            models.Index(fields=["status"]),
            models.Index(fields=["camera_type"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.get_camera_type_display()})"


class CameraFeed(models.Model):
    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name="feeds")
    frame_data = models.TextField(blank=True)
    detected_faces_count = models.IntegerField(default=0)
    fps_current = models.FloatField(default=0.0)
    is_streaming = models.BooleanField(default=False)
    last_frame_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "camera_feeds"
        indexes = [
            models.Index(fields=["camera"]),
            models.Index(fields=["is_streaming"]),
        ]

    def __str__(self):
        return f"Feed: {self.camera.name}"
