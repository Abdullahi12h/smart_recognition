from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib import messages
from .models import Student, Faculty, Department, StudentClass, StudentFace


class StudentListView(LoginRequiredMixin, ListView):
    model = Student
    template_name = "students/student_list.html"
    context_object_name = "students"
    paginate_by = 20

    def get_queryset(self):
        qs = Student.objects.all().select_related("faculty", "department", "student_class")
        search = self.request.GET.get("search")
        faculty = self.request.GET.get("faculty")
        department = self.request.GET.get("department")
        if search:
            qs = qs.filter(full_name__icontains=search) | qs.filter(student_id__icontains=search)
        if faculty:
            qs = qs.filter(faculty_id=faculty)
        if department:
            qs = qs.filter(department_id=department)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["faculties"] = Faculty.objects.all()
        return ctx


class StudentDetailView(LoginRequiredMixin, DetailView):
    model = Student
    template_name = "students/student_detail.html"
    context_object_name = "student"


class StudentCreateView(LoginRequiredMixin, CreateView):
    model = Student
    template_name = "students/student_form.html"
    fields = [
        "student_id", "full_name", "email", "phone", "gender",
        "date_of_birth", "address", "faculty", "department",
        "student_class", "is_active",
    ]
    success_url = reverse_lazy("student_list")

    def form_valid(self, form):
        messages.success(self.request, "Student created successfully")
        return super().form_valid(form)


class StudentUpdateView(LoginRequiredMixin, UpdateView):
    model = Student
    template_name = "students/student_form.html"
    fields = [
        "student_id", "full_name", "email", "phone", "gender",
        "date_of_birth", "address", "faculty", "department",
        "student_class", "is_active",
    ]
    success_url = reverse_lazy("student_list")

    def form_valid(self, form):
        messages.success(self.request, "Student updated successfully")
        return super().form_valid(form)


class StudentDeleteView(LoginRequiredMixin, DeleteView):
    model = Student
    template_name = "students/student_confirm_delete.html"
    success_url = reverse_lazy("student_list")

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Student deleted successfully")
        return super().delete(request, *args, **kwargs)


@login_required
def register_face(request, pk=None):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST" and request.FILES.get("image"):
        import cv2
        import numpy as np
        from io import BytesIO
        from django.core.files.base import ContentFile
        from services.face.face_engine import FaceEngine

        uploaded = request.FILES["image"]
        raw_bytes = uploaded.read()
        file_array = np.frombuffer(raw_bytes, np.uint8)
        img_array = cv2.imdecode(file_array, cv2.IMREAD_COLOR)

        if img_array is None:
            messages.error(request, "Failed to decode image")
            return redirect("student_detail", pk=student.pk)

        face = StudentFace.objects.create(student=student, image=ContentFile(raw_bytes, name=uploaded.name))

        engine = FaceEngine()
        embedding = engine.generate_embedding(img_array)
        if embedding is not None:
            from .models import FaceEmbedding
            import pickle
            FaceEmbedding.objects.create(
                student=student,
                face=face,
                embedding=pickle.dumps(embedding),
            )
            student.is_registered = True
            student.save(update_fields=["is_registered"])
            messages.success(request, "Face registered successfully")
        else:
            messages.error(request, "No face detected in the image")
        return redirect("student_detail", pk=student.pk)
    return render(request, "students/register_face.html", {"student": student})


@login_required
def faculty_list(request):
    faculties = Faculty.objects.all()
    return render(request, "students/faculty_list.html", {"faculties": faculties})


@login_required
def department_list(request):
    departments = Department.objects.all().select_related("faculty")
    return render(request, "students/department_list.html", {"departments": departments})


@login_required
def class_list(request):
    classes = StudentClass.objects.all().select_related("department__faculty")
    return render(request, "students/class_list.html", {"classes": classes})
