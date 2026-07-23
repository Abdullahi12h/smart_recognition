from rest_framework import viewsets, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.http import FileResponse
from reports.models import Report
from .serializers import ReportSerializer, ReportGenerateSerializer


class ReportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["report_type", "is_ready"]


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def generate_report_api(request):
    serializer = ReportGenerateSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    from reports.services import ReportGenerator
    generator = ReportGenerator()
    report = generator.generate(
        report_type=serializer.validated_data["report_type"],
        date_from=serializer.validated_data["date_from"],
        date_to=serializer.validated_data["date_to"],
        file_format=serializer.validated_data["file_format"],
        title=serializer.validated_data.get("title", ""),
        user=request.user,
    )
    return Response(ReportSerializer(report).data, status=status.HTTP_201_CREATED)


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def download_report_api(request, pk=None):
    try:
        report = Report.objects.get(pk=pk, is_ready=True)
    except Report.DoesNotExist:
        return Response({"error": "Report not found or not ready"}, status=status.HTTP_404_NOT_FOUND)
    return FileResponse(report.file.open(), as_attachment=True, filename=report.file.name.split("/")[-1])
