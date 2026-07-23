import json
from datetime import date, timedelta
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Count
from django.utils import timezone


@login_required
def dashboard_home(request):
    from students.models import Student
    from attendance.models import Attendance
    from recognition.models import UnknownPerson, RecognitionLog
    from security.models import SecurityIncident
    from cameras.models import Camera
    from alerts.models import Alert

    today = date.today()
    week_ago = today - timedelta(days=7)

    context = {
        "total_students": Student.objects.filter(is_active=True).count(),
        "registered_students": Student.objects.filter(is_registered=True).count(),
        "present_today": Attendance.objects.filter(date=today, status="present").count(),
        "absent_today": Attendance.objects.filter(date=today, status__in=["absent", "late"]).count(),
        "unknown_detections": UnknownPerson.objects.count(),
        "pending_review": UnknownPerson.objects.filter(is_reviewed=False).count(),
        "active_incidents": SecurityIncident.objects.filter(status="new").count(),
        "active_cameras": Camera.objects.filter(status="active").count(),
        "total_cameras": Camera.objects.count(),
        "active_alerts": Alert.objects.filter(status="active").count(),
        "recent_alerts": Alert.objects.filter(status="active")[:5],
        "recent_recognitions": RecognitionLog.objects.select_related("student").order_by("-recognized_at")[:10],
        "recent_incidents": SecurityIncident.objects.select_related("student", "camera").filter(status="new")[:5],
    }

    # Charts data
    last_7_days = [(today - timedelta(days=i)) for i in range(6, -1, -1)]
    context["attendance_chart_labels"] = [d.strftime("%a") for d in last_7_days]
    context["attendance_chart_data"] = [
        Attendance.objects.filter(date=d, status="present").count() for d in last_7_days
    ]

    return render(request, "dashboard/home.html", context)


@login_required
def dashboard_stats_json(request):
    from attendance.models import Attendance
    from security.models import SecurityIncident
    from alerts.models import Alert, Notification

    today = date.today()
    return JsonResponse({
        "present_today": Attendance.objects.filter(date=today, status="present").count(),
        "active_incidents": SecurityIncident.objects.filter(status="new").count(),
        "active_alerts": Alert.objects.filter(status="active").count(),
        "unread_notifications": Notification.objects.filter(recipient=request.user, is_read=False).count(),
    })


@login_required
def alerts_feed(request):
    from alerts.models import Alert
    alerts = Alert.objects.filter(status="active")[:10]
    data = [
        {
            "id": a.id,
            "title": a.title,
            "message": a.message,
            "type": a.alert_type,
            "time": a.created_at.isoformat(),
        }
        for a in alerts
    ]
    return JsonResponse({"alerts": data})
