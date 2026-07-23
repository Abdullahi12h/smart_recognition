from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, DetailView, CreateView
from django.contrib import messages
from django.utils import timezone
from .models import SecurityIncident, Classroom, Enrollment


class IncidentListView(LoginRequiredMixin, ListView):
    model = SecurityIncident
    template_name = "security/incident_list.html"
    context_object_name = "incidents"
    paginate_by = 20

    def get_queryset(self):
        qs = SecurityIncident.objects.all().select_related("student", "classroom", "camera")
        category = self.request.GET.get("category")
        severity = self.request.GET.get("severity")
        status = self.request.GET.get("status")
        if category:
            qs = qs.filter(category=category)
        if severity:
            qs = qs.filter(severity=severity)
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = SecurityIncident.CATEGORY_CHOICES
        ctx["severities"] = SecurityIncident.SEVERITY_CHOICES
        ctx["statuses"] = SecurityIncident.STATUS_CHOICES
        return ctx


class IncidentDetailView(LoginRequiredMixin, DetailView):
    model = SecurityIncident
    template_name = "security/incident_detail.html"
    context_object_name = "incident"


@login_required
def resolve_incident(request, pk=None):
    incident = get_object_or_404(SecurityIncident, pk=pk)
    if request.method == "POST":
        incident.status = "resolved"
        incident.resolved_by = request.user
        incident.resolved_at = timezone.now()
        incident.resolution_notes = request.POST.get("notes", "")
        incident.save(update_fields=["status", "resolved_by", "resolved_at", "resolution_notes"])
        messages.success(request, "Incident resolved")
        return redirect("incident_detail", pk=incident.pk)
    return render(request, "security/resolve_incident.html", {"incident": incident})


class ClassroomListView(LoginRequiredMixin, ListView):
    model = Classroom
    template_name = "security/classroom_list.html"
    context_object_name = "classrooms"


class ClassroomCreateView(LoginRequiredMixin, CreateView):
    model = Classroom
    template_name = "security/classroom_form.html"
    fields = ["name", "code", "location", "capacity", "camera", "is_active"]
    success_url = reverse_lazy("classroom_list")

    def form_valid(self, form):
        messages.success(self.request, "Classroom created")
        return super().form_valid(form)


class ClassroomDetailView(LoginRequiredMixin, DetailView):
    model = Classroom
    template_name = "security/classroom_detail.html"
    context_object_name = "classroom"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["enrollments"] = Enrollment.objects.filter(classroom=self.object).select_related("student")
        return ctx


class EnrollmentListView(LoginRequiredMixin, ListView):
    model = Enrollment
    template_name = "security/enrollment_list.html"
    context_object_name = "enrollments"

    def get_queryset(self):
        return Enrollment.objects.all().select_related("student", "classroom", "enrolled_by")


@login_required
def add_enrollment(request):
    if request.method == "POST":
        student_id = request.POST.get("student_id")
        classroom_id = request.POST.get("classroom_id")
        from students.models import Student
        student = get_object_or_404(Student, pk=student_id)
        classroom = get_object_or_404(Classroom, pk=classroom_id)
        if not Enrollment.objects.filter(student=student, classroom=classroom).exists():
            Enrollment.objects.create(
                student=student,
                classroom=classroom,
                enrolled_by=request.user,
            )
            messages.success(request, f"{student.full_name} enrolled in {classroom.name}")
        else:
            messages.info(request, "Already enrolled")
        return redirect("classroom_detail", pk=classroom.pk)
    from students.models import Student
    students = Student.objects.filter(is_active=True)
    classrooms = Classroom.objects.filter(is_active=True)
    return render(request, "security/enrollment_form.html", {
        "students": students,
        "classrooms": classrooms,
    })
