from .models import Registration


def register_user(event, user):
    """Register a user for an event. Returns (ok, message) - shared by the API and the website."""
    if not event.is_active:
        return False, "This event is not active."
    if Registration.objects.filter(event=event, attendee=user).exists():
        return False, "You are already registered for this event."
    if event.registrations.count() >= event.max_capacity:
        return False, "This event is full."
    Registration.objects.create(event=event, attendee=user)
    return True, f"You are registered for {event.title}."
