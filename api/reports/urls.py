from django.urls import path
from . import views

urlpatterns = [
    path("", views.ReportViewSet.as_view({"get": "list"})),
    path("generate/", views.generate_report_api, name="api_generate_report"),
    path("<int:pk>/download/", views.download_report_api, name="api_download_report"),
]
