from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from events.models import Category, Event, Registration
from users.models import User

PASSWORD = "Passw0rd!123"


class Command(BaseCommand):
    help = "Load demo users, categories, events and registrations"

    def handle(self, *args, **options):
        for admin_email in ("admin@eventhub.test", "superadmin@gmail.com"):
            admin, _ = User.objects.get_or_create(
                email=admin_email, defaults={"is_staff": True, "is_superuser": True})
            admin.is_staff = admin.is_superuser = True
            admin.set_password(PASSWORD)
            admin.save()

        organizers = []
        for i, name in enumerate(["Olivia", "Oscar"], start=1):
            u, _ = User.objects.get_or_create(email=f"organizer{i}@eventhub.test",
                                              defaults={"first_name": name, "is_organizer": True})
            u.set_password(PASSWORD)
            u.save()
            organizers.append(u)

        attendees = []
        for i in range(1, 6):
            u, _ = User.objects.get_or_create(email=f"attendee{i}@eventhub.test",
                                              defaults={"first_name": f"Attendee{i}"})
            u.set_password(PASSWORD)
            u.save()
            attendees.append(u)

        cats = {slug: Category.objects.get_or_create(slug=slug, defaults={"name": name})[0]
                for slug, name in [("webdev", "Web Development"), ("datascience", "Data Science"),
                                   ("mobile", "Mobile"), ("cybersecurity", "Cybersecurity"),
                                   ("cloud-devops", "Cloud and DevOps"), ("ai-ml", "AI and ML"),
                                   ("ux-design", "UX Design"), ("game-dev", "Game Development"),
                                   ("startup", "Startups"), ("networking", "Networking")]}

        now = timezone.now()
        # title, category, organizer index, price, capacity, days from now, active, registrations
        rows = [
            ("Django Masterclass", "webdev", 0, "99.00", 3, 10, True, 2),
            ("React Workshop", "webdev", 0, "40.00", 2, 15, True, 3),      # over capacity
            ("Intro to Data Science", "datascience", 1, "49.99", 100, 20, True, 4),
            ("Machine Learning Summit", "datascience", 1, "120.00", 50, 30, True, 1),
            ("Flutter Mobile Bootcamp", "mobile", 0, "75.00", 2, 25, True, 3),  # over capacity
            ("Old Retro Conference", "mobile", 1, "30.00", 80, -60, False, 0),
            ("Cybersecurity Essentials", "cybersecurity", 1, "45.00", 60, 12, True, 2),
            ("Cloud and DevOps Day", "cloud-devops", 0, "85.00", 40, 18, True, 3),
            ("AI Builders Meetup", "ai-ml", 1, "0.00", 120, 8, True, 2),
            ("UX Design Sprint", "ux-design", 0, "60.00", 25, 22, True, 1),
            ("Game Dev Jam", "game-dev", 1, "25.00", 50, 28, True, 0),
            ("Startup Pitch Night", "startup", 0, "15.00", 80, 35, True, 4),
            ("Career Networking Mixer", "networking", 1, "0.00", 150, 40, True, 0),
        ]
        for title, slug, org, price, cap, days, active, regs in rows:
            ev, _ = Event.objects.get_or_create(title=title, defaults=dict(
                description=f"{title} - sample event.", category=cats[slug], organizer=organizers[org],
                location="Bangkok", price=Decimal(price), max_capacity=cap,
                start_date=now + timedelta(days=days), is_active=active))
            for a in attendees[:regs]:
                Registration.objects.get_or_create(event=ev, attendee=a)
        self.stdout.write(self.style.SUCCESS("Demo data loaded."))
