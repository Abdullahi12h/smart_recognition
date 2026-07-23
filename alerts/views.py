from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView
from django.contrib import messages
from django.utils import timezone
from .models import Alert, Notification


class AlertListView(LoginRequiredMixin, ListView):
    model = Alert
    template_name = "alerts/alert_list.html"
    context_object_name = "alerts"
    paginate_by = 20
    ordering = ["-created_at"]

    def get_queryset(self):
        qs = Alert.objects.all().select_related("incident", "camera")
        status = self.request.GET.get("status")
        alert_type = self.request.GET.get("type")
        if status:
            qs = qs.filter(status=status)
        if alert_type:
            qs = qs.filter(alert_type=alert_type)
        return qs


@login_required
def acknowledge_alert(request, pk=None):
    alert = get_object_or_404(Alert, pk=pk)
    alert.status = "acknowledged"
    alert.acknowledged_by = request.user
    alert.acknowledged_at = timezone.now()
    alert.save(update_fields=["status", "acknowledged_by", "acknowledged_at"])
    messages.success(request, "Alert acknowledged")
    return redirect("alert_list")


@login_required
def dismiss_alert(request, pk=None):
    alert = get_object_or_404(Alert, pk=pk)
    alert.status = "dismissed"
    alert.save(update_fields=["status"])
    messages.success(request, "Alert dismissed")
    return redirect("alert_list")


class NotificationListView(LoginRequiredMixin, ListView):
    model = Notification
    template_name = "alerts/notification_list.html"
    context_object_name = "notifications"
    ordering = ["-created_at"]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)


@login_required
def mark_all_read(request):
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    messages.success(request, "All notifications marked as read")
    return redirect("notification_list")


@login_required
def mark_read(request, pk=None):
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notification.is_read = True
    notification.read_at = timezone.now()
    notification.save(update_fields=["is_read", "read_at"])
    return redirect("notification_list")
