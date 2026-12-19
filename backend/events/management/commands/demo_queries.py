from django.core.management.base import BaseCommand
from django.db import connection
from django.db.models import Q
from django.test.utils import CaptureQueriesContext

from events.models import Event


def touch(events):
    """What the API does for every event: read category, organizer and attendees."""
    for e in events:
        _ = e.category.name, e.organizer.email, [a.email for a in e.attendees.all()]


class Command(BaseCommand):
    help = "Show the N+1 fix, the Q-object query and the F-expression query"

    def handle(self, *args, **options):
        self.stdout.write("\n=== 1A. BEFORE optimization (N+1) ===")
        with CaptureQueriesContext(connection) as before:
            touch(Event.objects.filter(is_active=True))
        self.stdout.write(f"SQL queries executed: {len(before)}")

        self.stdout.write("\n=== 1B. AFTER optimization (select_related + prefetch_related) ===")
        with CaptureQueriesContext(connection) as after:
            touch(Event.objects.active_with_details())
        self.stdout.write(f"SQL queries executed: {len(after)}")
        self.stdout.write(f"Queries saved: {len(before) - len(after)}")

        self.stdout.write("\n=== 2. Q object: price < 50 OR category slug = 'webdev' ===")
        qs = Event.objects.cheap_or_webdev().select_related("category")
        for e in qs:
            self.stdout.write(f"- {e.title} | ${e.price} | {e.category.slug}")

        self.stdout.write("\n=== 3. F expression: registered attendees > max_capacity ===")
        for e in Event.objects.over_capacity():
            self.stdout.write(f"- {e.title} | registered={e.registered_total} | max_capacity={e.max_capacity}")

        self.stdout.write("\n=== SQL generated for the Q query ===")
        self.stdout.write(str(Event.objects.filter(Q(price__lt=50) | Q(category__slug="webdev")).query))
