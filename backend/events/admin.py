from django.contrib import admin, messages
from django.db.models import Count, F
from django.utils.html import format_html

from eventhub.admin_mixins import ListHeadMixin

from .models import Category, Event, Registration


@admin.register(Category)
class CategoryAdmin(ListHeadMixin, admin.ModelAdmin):
    eh_title = "Categories"
    eh_sub = "Group events by topic so people can filter them."
    list_display = ("name", "slug", "event_count")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_events=Count("events"))

    @admin.display(description="Events", ordering="_events")
    def event_count(self, obj):
        return obj._events


class CapacityFilter(admin.SimpleListFilter):
    title = "capacity"
    parameter_name = "capacity"

    def lookups(self, request, model_admin):
        return [("over", "Over capacity"), ("full", "Exactly full"), ("space", "Has free places")]

    def queryset(self, request, queryset):
        if self.value() == "over":
            return queryset.filter(registered_total__gt=F("max_capacity"))
        if self.value() == "full":
            return queryset.filter(registered_total=F("max_capacity"))
        if self.value() == "space":
            return queryset.filter(registered_total__lt=F("max_capacity"))


class RegistrationInline(admin.TabularInline):
    model = Registration
    extra = 0
    autocomplete_fields = ["attendee"]
    readonly_fields = ["registered_at"]
    verbose_name = "attendee"
    verbose_name_plural = "attendees registered for this event"


@admin.register(Event)
class EventAdmin(ListHeadMixin, admin.ModelAdmin):
    eh_title = "Event management"
    eh_sub = "Create events, watch how full they are and see who signed up."

    def eh_stats(self, request):
        qs = Event.objects
        return [
            {"label": "Total events", "icon": "calendar", "value": qs.count()},
            {"label": "Active events", "icon": "check", "value": qs.filter(is_active=True).count()},
            {"label": "Inactive events", "icon": "folder", "value": qs.filter(is_active=False).count()},
            {"label": "Over capacity", "icon": "alert", "value": qs.over_capacity().count(), "warn": True},
        ]

    list_display = ("title", "category", "organizer", "start_date", "price_display", "places", "is_active")
    list_filter = ("is_active", "category", CapacityFilter, "start_date")
    search_fields = ("title", "location", "organizer__email")
    date_hierarchy = "start_date"
    list_per_page = 20
    list_select_related = ("category", "organizer")
    autocomplete_fields = ["organizer"]
    inlines = [RegistrationInline]
    actions = ["mark_active", "mark_inactive"]
    fieldsets = (
        ("What is it?", {"fields": ("title", "description", "category")}),
        ("When and where", {"fields": ("start_date", "location")}),
        ("Price and places", {"fields": ("price", "max_capacity")}),
        ("Who runs it", {"fields": ("organizer", "is_active")}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(registered_total=Count("registrations"))

    @admin.display(description="Price", ordering="price")
    def price_display(self, obj):
        return "Free" if obj.price == 0 else f"${obj.price}"

    @admin.display(description="Places taken", ordering="registered_total")
    def places(self, obj):
        css = "pill-bad" if obj.registered_total > obj.max_capacity else "pill-warn" if obj.registered_total == obj.max_capacity else "pill-ok"
        label = "Over capacity" if obj.registered_total > obj.max_capacity else "Full" if obj.registered_total == obj.max_capacity else "Open"
        return format_html('<span class="pill {}">{} / {} &middot; {}</span>', css, obj.registered_total, obj.max_capacity, label)

    @admin.action(description="Mark selected events as active")
    def mark_active(self, request, queryset):
        self.message_user(request, f"{queryset.update(is_active=True)} event(s) are now active.", messages.SUCCESS)

    @admin.action(description="Mark selected events as inactive (hide from the website)")
    def mark_inactive(self, request, queryset):
        self.message_user(request, f"{queryset.update(is_active=False)} event(s) are now inactive.", messages.SUCCESS)


@admin.register(Registration)
class RegistrationAdmin(ListHeadMixin, admin.ModelAdmin):
    eh_title = "Registrations"
    eh_sub = "Who joined which event, and when."
    list_display = ("attendee", "event", "registered_at")
    list_filter = ("event__category", "event")
    search_fields = ("attendee__email", "event__title")
    date_hierarchy = "registered_at"
    list_select_related = ("attendee", "event")
    autocomplete_fields = ["attendee", "event"]
