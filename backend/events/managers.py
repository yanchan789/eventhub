from django.db import models
from django.db.models import Count, F, Q


class EventQuerySet(models.QuerySet):
    """Custom QuerySet with reusable, optimised event queries."""

    def active(self):
        return self.filter(is_active=True)

    def with_details(self):
        """Fix the N+1 problem.

        select_related  -> single-valued relations (ForeignKey): one SQL JOIN
        prefetch_related -> multi-valued relations (M2M): one extra query,
                            joined in Python memory
        """
        return self.select_related("category", "organizer").prefetch_related("attendees")

    def active_with_details(self):
        return self.active().with_details()

    def cheap_or_webdev(self):
        """Price < $50.00 OR category slug is 'webdev' (Q objects)."""
        return self.filter(Q(price__lt=50) | Q(category__slug="webdev"))

    def over_capacity(self):
        """Registered attendees > max_capacity (F expression)."""
        return self.annotate(registered_total=Count("registrations")).filter(
            registered_total__gt=F("max_capacity")
        )


# Manager built from the QuerySet so every method is chainable from Event.objects
EventManager = EventQuerySet.as_manager()
