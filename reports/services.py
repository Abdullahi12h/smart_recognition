import csv
import io
import logging
import os
from datetime import date, timedelta
from django.conf import settings
from django.template.loader import render_to_string

logger = logging.getLogger("reports")


class ReportGenerator:
    def generate(self, report_type, date_from, date_to, file_format, title="", user=None):
        from .models import Report

        report = Report.objects.create(
            title=title or f"{report_type} Report",
            report_type=report_type,
            file_format=file_format,
            generated_by=user,
            date_from=date_from,
            date_to=date_to,
            is_ready=False,
        )

        try:
            data = self._collect_data(report_type, date_from, date_to)
            filename = f"{report_type}_{date_from}_{date_to}.{file_format}"
            filepath = os.path.join(settings.MEDIA_ROOT, "reports", filename)

            if file_format == "csv":
                self._generate_csv(data, filepath)
            elif file_format == "excel":
                self._generate_excel(data, filepath)
            elif file_format == "pdf":
                self._generate_pdf(data, filepath, report.title)

            report.file.name = f"reports/{filename}"
            report.is_ready = True
            report.save(update_fields=["file", "is_ready"])

        except Exception as e:
            logger.error(f"Report generation error: {e}")
            report.error_message = str(e)
            report.save(update_fields=["error_message"])

        return report

    def _collect_data(self, report_type, date_from, date_to):
        if report_type == "daily_attendance":
            return self._daily_attendance_data(date_from, date_to)
        elif report_type == "weekly_attendance":
            return self._weekly_attendance_data(date_from, date_to)
        elif report_type == "monthly_attendance":
            return self._monthly_attendance_data(date_from, date_to)
        elif report_type == "security_incidents":
            return self._security_incidents_data(date_from, date_to)
        elif report_type == "recognition_summary":
            return self._recognition_summary_data(date_from, date_to)
        return []

    def _daily_attendance_data(self, date_from, date_to):
        from attendance.models import Attendance
        qs = Attendance.objects.filter(
            date__gte=date_from, date__lte=date_to
        ).select_related("student").order_by("date")
        return [
            {
                "Date": att.date,
                "Student ID": att.student.student_id,
                "Name": att.student.full_name,
                "Time In": att.time_in,
                "Status": att.status,
                "Confidence": f"{att.confidence:.2f}",
            }
            for att in qs
        ]

    def _weekly_attendance_data(self, date_from, date_to):
        from django.db.models import Count, Q
        from attendance.models import Attendance
        data = (
            Attendance.objects.filter(date__gte=date_from, date__lte=date_to)
            .values("student__student_id", "student__full_name")
            .annotate(present=Count("id", filter=Q(status="present")))
            .order_by("-present")
        )
        return [
            {
                "Student ID": d["student__student_id"],
                "Name": d["student__full_name"],
                "Present Days": d["present"],
            }
            for d in data
        ]

    def _monthly_attendance_data(self, date_from, date_to):
        return self._weekly_attendance_data(date_from, date_to)

    def _security_incidents_data(self, date_from, date_to):
        from security.models import SecurityIncident
        qs = SecurityIncident.objects.filter(
            detected_at__date__gte=date_from, detected_at__date__lte=date_to
        ).select_related("student", "camera").order_by("-detected_at")
        return [
            {
                "Date": inc.detected_at,
                "Category": inc.get_category_display(),
                "Severity": inc.get_severity_display(),
                "Status": inc.get_status_display(),
                "Student": inc.student.full_name if inc.student else "N/A",
                "Camera": inc.camera.name if inc.camera else "N/A",
                "Description": inc.description,
            }
            for inc in qs
        ]

    def _recognition_summary_data(self, date_from, date_to):
        from recognition.models import RecognitionLog
        known = RecognitionLog.objects.filter(
            recognized_at__date__gte=date_from, recognized_at__date__lte=date_to, is_known=True
        ).count()
        unknown = RecognitionLog.objects.filter(
            recognized_at__date__gte=date_from, recognized_at__date__lte=date_to, is_known=False
        ).count()
        return [
            {"Metric": "Known Recognitions", "Count": known},
            {"Metric": "Unknown Detections", "Count": unknown},
            {"Metric": "Total", "Count": known + unknown},
        ]

    def _generate_csv(self, data, filepath):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", newline="") as f:
            if data:
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)

    def _generate_excel(self, data, filepath):
        import openpyxl
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        wb = openpyxl.Workbook()
        ws = wb.active
        if data:
            ws.append(list(data[0].keys()))
            for row in data:
                ws.append(list(row.values()))
        wb.save(filepath)

    def _generate_pdf(self, data, filepath, title):
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet

        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        doc = SimpleDocTemplate(filepath, pagesize=landscape(A4))
        styles = getSampleStyleSheet()
        elements = []

        elements.append(Paragraph(title, styles["Title"]))
        elements.append(Spacer(1, 20))

        if data:
            headers = list(data[0].keys())
            rows = [headers]
            for row in data:
                rows.append([str(v) for v in row.values()])

            table = Table(rows)
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a1a2e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f5f5")]),
            ]))
            elements.append(table)

        doc.build(elements)
