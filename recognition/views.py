from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView
from django.contrib import messages
from .models import RecognitionLog, UnknownPerson, NewFace


class RecognitionLogListView(LoginRequiredMixin, ListView):
    model = RecognitionLog
    template_name = "recognition/log_list.html"
    context_object_name = "logs"
    paginate_by = 30
    ordering = ["-recognized_at"]

    def get_queryset(self):
        qs = super().get_queryset().select_related("student", "camera")
        known = self.request.GET.get("known")
        if known is not None:
            qs = qs.filter(is_known=known.lower() == "true")
        return qs


class UnknownPersonListView(LoginRequiredMixin, ListView):
    model = UnknownPerson
    template_name = "recognition/unknown_list.html"
    context_object_name = "unknowns"
    ordering = ["-detected_at"]

    def get_queryset(self):
        return super().get_queryset().select_related("camera")


class NewFaceListView(LoginRequiredMixin, ListView):
    model = NewFace
    template_name = "recognition/newface_list.html"
    context_object_name = "new_faces"
    ordering = ["-detected_at"]

    def get_queryset(self):
        return super().get_queryset().select_related("camera")


@login_required
def review_unknown(request, pk=None):
    unknown = get_object_or_404(UnknownPerson, pk=pk)
    unknown.is_reviewed = True
    unknown.save(update_fields=["is_reviewed"])
    messages.success(request, "Unknown person marked as reviewed")
    return redirect("unknown_persons")


@login_required
def live_recognition(request):
    return render(request, "recognition/live.html")


@login_required
def start_recognition(request):
    camera_id = request.GET.get("camera_id")
    if not camera_id:
        messages.error(request, "Camera ID required")
        return redirect("camera_list")
    from services.camera.camera_service import CameraService
    from cameras.models import Camera
    try:
        camera = Camera.objects.get(id=camera_id)
        service = CameraService(camera_id)
        service.open(stream_url=camera.stream_url, camera_type=camera.camera_type)
        service.start_stream()
        messages.success(request, f"Recognition started on {camera.name}")
    except Exception as e:
        messages.error(request, f"Error starting recognition: {e}")
    return redirect("camera_detail", pk=camera_id)


@login_required
def stop_recognition(request, camera_id=None):
    from services.camera.camera_service import CameraService
    try:
        service = CameraService(camera_id)
        service.stop()
        messages.success(request, "Recognition stopped")
    except Exception as e:
        messages.error(request, f"Error: {e}")
    return redirect("camera_detail", pk=camera_id)
