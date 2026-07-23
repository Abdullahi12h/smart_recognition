from rest_framework import serializers
from reports.models import Report


class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = "__all__"


class ReportGenerateSerializer(serializers.Serializer):
    report_type = serializers.ChoiceField(choices=[
        "daily_attendance", "weekly_attendance", "monthly_attendance",
        "security_incidents", "recognition_summary",
    ])
    date_from = serializers.DateField()
    date_to = serializers.DateField()
    file_format = serializers.ChoiceField(choices=["pdf", "excel", "csv"])
    title = serializers.CharField(required=False)
