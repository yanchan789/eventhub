from django.contrib import admin, messages
from django.contrib.auth.admin import GroupAdmin as DjangoGroupAdmin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.auth.models import Group
from django.db.models import Count
from django.urls import reverse
from django.utils.html import format_html

from rest_framework.authtoken.admin import TokenAdmin as DrfTokenAdmin
from rest_framework.authtoken.models import TokenProxy

from eventhub.admin_mixins import ListHeadMixin

from .models import User


@admin.register(User)
class UserAdmin(ListHeadMixin, DjangoUserAdmin):
    eh_title = "User management"
    eh_sub = "Manage website users, roles and permissions."

    def eh_stats(self, request):
        qs = User.objects
        return [
            {"label": "Total users", "icon": "users", "value": qs.count()},
            {"label": "Active users", "icon": "check", "value": qs.filter(is_active=True).count()},
            {"label": "Inactive users", "icon": "alert", "value": qs.filter(is_active=False).count(), "warn": True},
            {"label": "Administrators", "icon": "shield", "value": qs.filter(is_staff=True).count()},
        ]

    ordering = ("email",)
    list_display = ("email", "full_name", "role", "password_status", "events_joined", "status", "joined")
    list_filter = ("is_organizer", "is_staff", "is_superuser", "is_active")
    search_fields = ("email", "first_name", "last_name")
    list_per_page = 25
    actions = ["activate_users", "deactivate_users"]
    fieldsets = (
        ("Sign-in", {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("first_name", "last_name")}),
        ("Role", {"fields": ("is_organizer", "is_staff", "is_superuser", "is_active"),
                  "description": "Organizers create events. Staff can sign in to this admin. Superusers can do everything."}),
        ("Advanced permissions", {"classes": ("collapse",), "fields": ("groups", "user_permissions")}),
        ("History", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "password1", "password2")}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_joined=Count("registrations"))

    @admin.display(description="Name", ordering="first_name")
    def full_name(self, obj):
        name = obj.get_full_name()
        return format_html('<b class="eh-avatar">{}</b>{}', (name or obj.email)[:1].upper(), name or "-")

    @admin.display(description="Password")
    def password_status(self, obj):
        # Passwords are stored as one-way hashes, so the real value can never be shown.
        if not obj.has_usable_password():
            return format_html('<span class="pill pill-warn">Not set</span>')
        algo = obj.password.split("$", 1)[0].replace("_", " ")
        url = reverse("admin:auth_user_password_change", args=[obj.pk])
        return format_html('<span class="pw-dots">&bull;&bull;&bull;&bull;&bull;&bull;&bull;&bull;</span>'
                           '<small class="pw-algo">{}</small><a class="pw-reset" href="{}">Reset</a>', algo, url)

    @admin.display(description="Status", ordering="is_active")
    def status(self, obj):
        if obj.is_active:
            return format_html('<span class="pill pill-ok">Active</span>')
        return format_html('<span class="pill pill-bad">Inactive</span>')

    @admin.display(description="Joined", ordering="date_joined")
    def joined(self, obj):
        return obj.date_joined.strftime("%b %d, %Y")

    @admin.display(description="Role")
    def role(self, obj):
        if obj.is_superuser:
            return format_html('<span class="pill pill-bad">Super admin</span>')
        if obj.is_staff:
            return format_html('<span class="pill pill-blue">Staff</span>')
        if obj.is_organizer:
            return format_html('<span class="pill pill-warn">Organizer</span>')
        return format_html('<span class="pill">Attendee</span>')

    @admin.display(description="Events joined", ordering="_joined")
    def events_joined(self, obj):
        return obj._joined

    @admin.action(description="Activate selected users")
    def activate_users(self, request, queryset):
        self.message_user(request, f"{queryset.update(is_active=True)} user(s) activated.", messages.SUCCESS)

    @admin.action(description="Deactivate selected users (they can no longer log in)")
    def deactivate_users(self, request, queryset):
        queryset = queryset.exclude(pk=request.user.pk)
        self.message_user(request, f"{queryset.update(is_active=False)} user(s) deactivated.", messages.SUCCESS)


admin.site.unregister(Group)
admin.site.unregister(TokenProxy)


@admin.register(Group)
class GroupAdmin(ListHeadMixin, DjangoGroupAdmin):
    eh_title = "Groups"
    eh_sub = "Bundles of permissions you can give to several users at once."

    def eh_stats(self, request):
        return [{"label": "Total groups", "icon": "shield", "value": Group.objects.count()}]


@admin.register(TokenProxy)
class TokenAdmin(ListHeadMixin, DrfTokenAdmin):
    eh_title = "API tokens"
    eh_sub = "Keys that let a user call the REST API with the Authorization header."

    def eh_stats(self, request):
        return [{"label": "Tokens issued", "icon": "key", "value": TokenProxy.objects.count()}]
