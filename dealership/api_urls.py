from django.urls import path
from . import api_views

urlpatterns = [
    path("login/", api_views.api_login),
    path("home/", api_views.api_home),
    path("profile/", api_views.api_profile),
    path("profile/update/",api_views.api_profile_update, name="api_profile_update"),
    path("services/", api_views.api_services, name="api_services"),
    path("vehicles/", api_views.api_vehicles, name="api_vehicles"),
    path("services/book/", api_views.api_book_service, name="api_book_service"),
    path("notifications/", api_views.api_notifications, name="api_notifications"),
    path("notifications/<int:notif_id>/read/", api_views.api_mark_notification_read, name="api_mark_notification_read"),
    path("documents/", api_views.api_documents, name="api_documents"),
    path("documents/upload/", api_views.api_document_upload, name="api_document_upload"),

    path("bills/", api_views.api_bills, name="api_bills"),
    path("bills/generate/<int:job_id>/", api_views.api_generate_bill, name="api_generate_bill"),
]