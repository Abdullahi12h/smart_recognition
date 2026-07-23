from django.contrib import admin
from .models import Alert, Notification


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ["title", "alert_type", "status", "incident", "camera", "is_global", "created_at"]
    list_filter = ["alert_type", "status"]
    search_fields = ["title", "message"]
    readonly_fields = ["created_at"]
    date_hierarchy = "created_at"


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ["recipient", "title", "is_read", "is_emailed", "created_at"]
    list_filter = ["is_read", "is_emailed"]
    search_fields = ["recipient__username", "title"]
