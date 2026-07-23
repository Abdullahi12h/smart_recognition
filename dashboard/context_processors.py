from datetime import date
from django.db.models import Count


def dashboard_stats(request):
    if not request.user.is_authenticated:
        return {}
    from students.models import Student
    from attendance.models import Attendance
    from recognition.models import UnknownPerson
    from security.models import SecurityIncident
    from cameras.models import Camera
    from alerts.models import Alert, Notification

    today = date.today()

    return {
        "stats_total_students": Student.objects.filter(is_active=True).count(),
        "stats_present_today": Attendance.objects.filter(date=today, status="present").count(),
        "stats_absent_today": Attendance.objects.filter(date=today, status="absent").count(),
        "stats_unknown_detections": UnknownPerson.objects.count(),
        "stats_incidents": SecurityIncident.objects.filter(status="new").count(),
        "stats_active_cameras": Camera.objects.filter(status="active").count(),
        "stats_active_alerts": Alert.objects.filter(status="active").count(),
        "stats_unread_notifications": Notification.objects.filter(recipient=request.user, is_read=False).count(),
    }
