from django.contrib.admin.apps import AdminConfig


class EventHubAdminConfig(AdminConfig):
    default_site = "eventhub.admin_site.EventHubAdminSite"
