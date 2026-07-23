from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, DetailView, CreateView
from django.contrib import messages
from datetime import date
from .models import Attendance, AttendanceSession


class AttendanceListView(LoginRequiredMixin, ListView):
    model = Attendance
    template_name = "attendance/attendance_list.html"
    context_object_name = "attendances"
    paginate_by = 30

    def get_queryset(self):
        qs = Attendance.objects.all().select_related("student", "session", "camera")
        date_from = self.request.GET.get("date_from")
        date_to = self.request.GET.get("date_to")
        status = self.request.GET.get("status")
        if date_from:
            qs = qs.filter(date__gte=date_from)
        if date_to:
            qs = qs.filter(date__lte=date_to)
        if status:
            qs = qs.filter(status=status)
        return qs.order_by("-date", "-time_in")


class SessionListView(LoginRequiredMixin, ListView):
    model = AttendanceSession
    template_name = "attendance/session_list.html"
    context_object_name = "sessions"


class SessionCreateView(LoginRequiredMixin, CreateView):
    model = AttendanceSession
    template_name = "attendance/session_form.html"
    fields = ["name", "camera", "notes"]
    success_url = reverse_lazy("session_list")

    def form_valid(self, form):
        form.instance.started_by = self.request.user
        messages.success(self.request, "Session created")
        return super().form_valid(form)


class SessionDetailView(LoginRequiredMixin, DetailView):
    model = AttendanceSession
    template_name = "attendance/session_detail.html"
    context_object_name = "session"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["attendances"] = Attendance.objects.filter(session=self.object).select_related("student")
        return ctx


@login_required
def close_session(request, pk=None):
    session = get_object_or_404(AttendanceSession, pk=pk)
    from django.utils import timezone
    session.status = "closed"
    session.ended_at = timezone.now()
    session.save(update_fields=["status", "ended_at"])
    messages.success(request, f"Session '{session.name}' closed")
    return redirect("session_detail", pk=session.pk)


@login_required
def mark_attendance(request, student_id=None):
    from students.models import Student
    from services.attendance.attendance_service import AttendanceService
    student = get_object_or_404(Student, pk=student_id)
    service = AttendanceService()
    attendance = service.mark_attendance(student=student, marked_by=request.user)
    if attendance:
        messages.success(request, f"Attendance marked for {student.full_name}")
    else:
        messages.info(request, f"{student.full_name} already has attendance recorded")
    return redirect(request.META.get("HTTP_REFERER", "attendance_list"))


@login_required
def today_attendance(request):
    today = date.today()
    attendances = Attendance.objects.filter(date=today).select_related("student")
    total = attendances.count()
    present = attendances.filter(status="present").count()
    absent = attendances.filter(status="absent").count()
    return render(request, "attendance/today.html", {
        "attendances": attendances,
        "total": total,
        "present": present,
        "absent": absent,
        "today": today,
    })


@login_required
def realtime_attendance(request):
    return render(request, "attendance/realtime.html")
