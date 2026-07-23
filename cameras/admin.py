from django.contrib import admin
from .models import Camera, CameraFeed


class CameraFeedInline(admin.TabularInline):
    model = CameraFeed
    extra = 0
    readonly_fields = ["detected_faces_count", "fps_current", "is_streaming", "last_frame_at", "started_at"]


@admin.register(Camera)
class CameraAdmin(admin.ModelAdmin):
    list_display = ["name", "camera_id", "camera_type", "location", "status", "is_active", "is_recording"]
    list_filter = ["camera_type", "status", "is_active"]
    search_fields = ["name", "camera_id", "location"]
    inlines = [CameraFeedInline]


@admin.register(CameraFeed)
class CameraFeedAdmin(admin.ModelAdmin):
    list_display = ["camera", "detected_faces_count", "fps_current", "is_streaming", "last_frame_at", "started_at"]
    list_filter = ["is_streaming"]
