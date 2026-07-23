from django.contrib import admin
from .models import RecognitionLog, UnknownPerson, NewFace


@admin.register(RecognitionLog)
class RecognitionLogAdmin(admin.ModelAdmin):
    list_display = ["student", "is_known", "confidence", "camera", "recognized_at"]
    list_filter = ["is_known", "recognized_at"]
    search_fields = ["student__full_name"]
    readonly_fields = ["recognized_at"]
    date_hierarchy = "recognized_at"


@admin.register(UnknownPerson)
class UnknownPersonAdmin(admin.ModelAdmin):
    list_display = ["detected_at", "camera", "is_alerted", "is_reviewed"]
    list_filter = ["is_alerted", "is_reviewed"]
    date_hierarchy = "detected_at"


@admin.register(NewFace)
class NewFaceAdmin(admin.ModelAdmin):
    list_display = ["detected_at", "camera", "is_registered"]
    list_filter = ["is_registered"]
    date_hierarchy = "detected_at"
