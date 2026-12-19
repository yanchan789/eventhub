from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Category, Event, Registration
from .services import register_user


def dashboard(request):
    """Public event catalogue. Uses the optimised manager: 2 queries for all events."""
    events = Event.objects.active_with_details()
    slug = request.GET.get("category", "")
    deal = request.GET.get("deal") == "1"
    q = request.GET.get("q", "").strip()
    if deal:
        events = events.cheap_or_webdev()          # Q object: price < 50 OR webdev
    elif slug:
        events = events.filter(category__slug=slug)
    if q:
        events = events.filter(title__icontains=q)

    mine = set()
    if request.user.is_authenticated:
        mine = set(Registration.objects.filter(attendee=request.user).values_list("event_id", flat=True))
    return render(request, "site/dashboard.html", {
        "events": events,
        "categories": Category.objects.all(),
        "active_slug": slug, "deal": deal, "q": q,
        "active_name": Category.objects.filter(slug=slug).values_list("name", flat=True).first() if slug else "",
        "my_event_ids": mine,
        "total_active": Event.objects.active().count(),
    })


@login_required
@require_POST
def register_for_event(request, pk):
    event = get_object_or_404(Event, pk=pk)
    ok, message = register_user(event, request.user)
    (messages.success if ok else messages.error)(request, message)
    return redirect(f"{reverse('dashboard')}#event-{event.pk}")
