from django.contrib import admin
from django.db.models import Count
from django.urls import reverse


class EventHubAdminSite(admin.AdminSite):
    site_header = "EventHub administration"
    site_title = "EventHub admin"
    index_title = "Dashboard"

    # Show the things people use every day first, technical sections last.
    ORDER = {"events": 0, "users": 1, "authtoken": 2, "auth": 3}
    NAMES = {"events": "Events", "users": "People", "authtoken": "API access", "auth": "Permissions"}

    BLURBS = {"Category": "Topics that events belong to", "Event": "Create and manage events",
              "Registration": "Who joined which event", "User": "Accounts, roles and passwords",
              "TokenProxy": "Keys used by the REST API", "Group": "Sets of permissions"}

    def get_app_list(self, request, app_label=None):
        apps = super().get_app_list(request, app_label)
        for app in apps:
            app["name"] = self.NAMES.get(app["app_label"], app["name"])
        return sorted(apps, key=lambda a: self.ORDER.get(a["app_label"], 9))

    def index(self, request, extra_context=None):
        from events.models import Event, Registration
        from users.models import User

        events_url = reverse("admin:events_event_changelist")
        regs_url = reverse("admin:events_registration_changelist")
        extra = {"stats": [
            {"label": "Users", "icon": "users", "value": User.objects.count(), "url": reverse("admin:users_user_changelist")},
            {"label": "Active events", "icon": "calendar", "value": Event.objects.active().count(), "url": events_url + "?is_active__exact=1"},
            {"label": "Registrations", "icon": "check", "value": Registration.objects.count(), "url": regs_url},
            {"label": "Over capacity", "icon": "alert", "value": Event.objects.over_capacity().count(), "url": events_url + "?capacity=over", "warn": True},
        ]}

        events = (Event.objects.active().select_related("category")
                  .annotate(registered_total=Count("registrations")).order_by("start_date")[:6])
        extra["event_rows"] = [{
            "event": e,
            "taken": e.registered_total,
            "cap": e.max_capacity,
            "pct": min(100, round(e.registered_total * 100 / max(1, e.max_capacity))),
            "over": e.registered_total > e.max_capacity,
            "full": e.registered_total == e.max_capacity,
            "edit_url": reverse("admin:events_event_change", args=[e.pk]),
            "regs_url": f"{regs_url}?event__id__exact={e.pk}",
        } for e in events]
        extra["recent"] = Registration.objects.select_related("attendee", "event").order_by("-registered_at", "-pk")[:5]
        extra["regs_url"] = regs_url
        extra["events_url"] = events_url

        app_list = self.get_app_list(request)
        for app in app_list:
            for m in app["models"]:
                m["count"] = m["model"]._default_manager.count() if m.get("model") else ""
                m["blurb"] = self.BLURBS.get(m.get("object_name"), app["name"])
        extra["app_list"] = app_list
        return super().index(request, {**extra, **(extra_context or {})})
