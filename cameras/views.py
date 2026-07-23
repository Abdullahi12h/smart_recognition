import json
from django.shortcuts import render, redirect, get_object_or_404
from django.http import StreamingHttpResponse, JsonResponse
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib import messages
from .models import Camera


class CameraListView(LoginRequiredMixin, ListView):
    model = Camera
    template_name = "cameras/camera_list.html"
    context_object_name = "cameras"


class CameraDetailView(LoginRequiredMixin, DetailView):
    model = Camera
    template_name = "cameras/camera_detail.html"
    context_object_name = "camera"


class CameraCreateView(LoginRequiredMixin, CreateView):
    model = Camera
    template_name = "cameras/camera_form.html"
    fields = [
        "name", "camera_id", "camera_type", "location", "stream_url",
        "username", "password", "rtsp_port", "status", "is_active",
    ]
    success_url = reverse_lazy("camera_list")

    def form_valid(self, form):
        messages.success(self.request, "Camera added successfully")
        return super().form_valid(form)


class CameraUpdateView(LoginRequiredMixin, UpdateView):
    model = Camera
    template_name = "cameras/camera_form.html"
    fields = [
        "name", "camera_id", "camera_type", "location", "stream_url",
        "username", "password", "rtsp_port", "status", "is_active",
    ]
    success_url = reverse_lazy("camera_list")

    def form_valid(self, form):
        messages.success(self.request, "Camera updated successfully")
        return super().form_valid(form)


class CameraDeleteView(LoginRequiredMixin, DeleteView):
    model = Camera
    template_name = "cameras/camera_confirm_delete.html"
    success_url = reverse_lazy("camera_list")

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Camera deleted")
        return super().delete(request, *args, **kwargs)


@login_required
def start_camera(request, pk=None):
    camera = get_object_or_404(Camera, pk=pk)
    from services.camera.camera_service import CameraService
    service = CameraService(camera.id)
    if service.open(stream_url=camera.stream_url, camera_type=camera.camera_type):
        service.start_stream()
        camera.status = "active"
        camera.save(update_fields=["status"])
        messages.success(request, f"Camera {camera.name} started")
    else:
        messages.error(request, f"Failed to start camera {camera.name}")
    return redirect("camera_detail", pk=camera.pk)


@login_required
def stop_camera(request, pk=None):
    camera = get_object_or_404(Camera, pk=pk)
    from services.camera.camera_service import CameraService
    service = CameraService(camera.id)
    service.stop()
    camera.status = "inactive"
    camera.save(update_fields=["status"])
    messages.success(request, f"Camera {camera.name} stopped")
    return redirect("camera_detail", pk=camera.pk)


def camera_stream(request, pk=None):
    camera = get_object_or_404(Camera, pk=pk)
    return render(request, "cameras/stream.html", {"camera": camera})


def camera_feed(request, pk=None):
    camera = get_object_or_404(Camera, pk=pk)
    from services.camera.camera_service import CameraService
    service = CameraService(camera.id)
    frame = service.read_frame()
    if frame is None:
        return JsonResponse({"error": "No frame available"}, status=503)
    encoded = service.encode_frame(frame)
    return JsonResponse({"frame": encoded, "camera_id": camera.id})
