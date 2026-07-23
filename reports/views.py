from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView
from django.contrib import messages
from django.http import FileResponse
from datetime import date, timedelta
from .models import Report


class ReportListView(LoginRequiredMixin, ListView):
    model = Report
    template_name = "reports/report_list.html"
    context_object_name = "reports"
    ordering = ["-generated_at"]


@login_required
def generate_report(request):
    if request.method == "POST":
        report_type = request.POST.get("report_type")
        file_format = request.POST.get("file_format", "pdf")
        date_from = request.POST.get("date_from")
        date_to = request.POST.get("date_to")
        title = request.POST.get("title", "")

        if not all([report_type, date_from, date_to]):
            messages.error(request, "All fields are required")
            return redirect("report_list")

        from .services import ReportGenerator
        generator = ReportGenerator()
        report = generator.generate(
            report_type=report_type,
            date_from=date_from,
            date_to=date_to,
            file_format=file_format,
            title=title,
            user=request.user,
        )

        if report.is_ready:
            messages.success(request, "Report generated successfully")
        else:
            messages.error(request, f"Report generation failed: {report.error_message}")
        return redirect("report_list")

    return render(request, "reports/generate_report.html")


@login_required
def daily_report(request):
    today = date.today()
    return render(request, "reports/daily.html", {
        "today": today,
        "yesterday": today - timedelta(days=1),
    })


@login_required
def weekly_report(request):
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    return render(request, "reports/weekly.html", {
        "week_start": week_start,
        "week_end": week_start + timedelta(days=6),
    })


@login_required
def monthly_report(request):
    today = date.today()
    month_start = today.replace(day=1)
    return render(request, "reports/monthly.html", {
        "month_start": month_start,
        "month_end": today,
    })


@login_required
def download_report(request, pk=None):
    report = get_object_or_404(Report, pk=pk, is_ready=True)
    return FileResponse(
        report.file.open(),
        as_attachment=True,
        filename=report.file.name.split("/")[-1],
    )


@login_required
def delete_report(request, pk=None):
    report = get_object_or_404(Report, pk=pk)
    report.delete()
    messages.success(request, "Report deleted")
    return redirect("report_list")
