from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from users.models import User
from events.models import Category, Event, Registration


class BaseData(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.org = User.objects.create_user("org@x.test", "Passw0rd!123", is_organizer=True)
        cls.users = [User.objects.create_user(f"u{i}@x.test", "Passw0rd!123") for i in range(5)]
        cls.web = Category.objects.create(name="Web", slug="webdev")
        cls.ai = Category.objects.create(name="AI", slug="ai")
        now = timezone.now()

        def mk(title, cat, price, cap, active=True):
            return Event.objects.create(
                title=title, category=cat, organizer=cls.org, price=Decimal(price),
                max_capacity=cap, start_date=now + timedelta(days=5), is_active=active)

        cls.cheap_ai = mk("Cheap AI", cls.ai, "10.00", 10)
        cls.pricey_web = mk("Pricey Web", cls.web, "99.00", 10)
        cls.pricey_ai = mk("Pricey AI", cls.ai, "99.00", 10)
        cls.small = mk("Small", cls.ai, "60.00", 2)
        cls.old = mk("Inactive", cls.ai, "5.00", 10, active=False)
        for u in cls.users[:3]:
            Registration.objects.create(event=cls.small, attendee=u)   # 3 > 2 -> over capacity
        for u in cls.users[:2]:
            Registration.objects.create(event=cls.pricey_ai, attendee=u)  # 2 <= 10


class UserTests(TestCase):
    def test_email_login_no_username(self):
        u = User.objects.create_user("a@b.test", "Passw0rd!123")
        self.assertEqual(User.USERNAME_FIELD, "email")
        self.assertFalse(hasattr(u, "username") and u.username)
        self.assertTrue(self.client.login(email="a@b.test", password="Passw0rd!123"))

    def test_email_required_and_unique(self):
        with self.assertRaises(ValueError):
            User.objects.create_user("", "x")
        User.objects.create_user("a@b.test", "x")
        with self.assertRaises(Exception):
            User.objects.create_user("a@b.test", "y")


class ORMTests(BaseData):
    def test_active_with_details_is_not_n_plus_one(self):
        with self.assertNumQueries(2):  # events+joins, attendees prefetch
            for e in Event.objects.active_with_details():
                _ = (e.category.name, e.organizer.email, [a.email for a in e.attendees.all()])

    def test_naive_version_would_be_n_plus_one(self):
        with self.assertNumQueries(1 + 4 * 3):  # 4 active events x (category, organizer, attendees)
            for e in Event.objects.active():
                _ = (e.category.name, e.organizer.email, list(e.attendees.all()))

    def test_q_price_or_webdev(self):
        titles = set(Event.objects.cheap_or_webdev().values_list("title", flat=True))
        self.assertEqual(titles, {"Cheap AI", "Pricey Web", "Inactive"})

    def test_f_over_capacity(self):
        self.assertEqual([e.title for e in Event.objects.over_capacity()], ["Small"])


class APITests(BaseData):
    def setUp(self):
        self.client = APIClient()

    def auth(self):
        res = self.client.post("/api/auth/login/", {"email": "org@x.test", "password": "Passw0rd!123"})
        self.assertEqual(res.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + res.data["token"])

    def payload(self, **kw):
        d = {"title": "New", "description": "d", "category": self.web.id, "price": "20.00",
             "max_capacity": 5, "start_date": "2027-01-01T10:00:00Z"}
        d.update(kw)
        return d

    def test_register_400_and_201(self):
        r = self.client.post("/api/auth/register/", {"email": "n@x.test", "password": "Passw0rd!123"})
        self.assertEqual(r.status_code, 201)
        self.assertNotIn("password", r.data)
        r = self.client.post("/api/auth/register/", {"email": "bad", "password": "x"})
        self.assertEqual(r.status_code, 400)

    def test_login_bad_password_400(self):
        r = self.client.post("/api/auth/login/", {"email": "org@x.test", "password": "nope"})
        self.assertEqual(r.status_code, 400)

    def test_list_200_and_query_count(self):
        with self.assertNumQueries(3):  # count + events + attendees prefetch
            r = self.client.get("/api/events/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["count"], 5)

    def test_create_requires_auth(self):
        self.assertEqual(self.client.post("/api/events/", self.payload(), format="json").status_code, 401)

    def test_crud_status_codes(self):
        self.auth()
        r = self.client.post("/api/events/", self.payload(), format="json")
        self.assertEqual(r.status_code, 201)
        eid = r.data["id"]
        self.assertEqual(r.data["organizer_email"], "org@x.test")
        self.assertEqual(self.client.get(f"/api/events/{eid}/").status_code, 200)
        self.assertEqual(self.client.put(f"/api/events/{eid}/", self.payload(title="Edited"), format="json").status_code, 200)
        r = self.client.patch(f"/api/events/{eid}/", {"price": "15.00"}, format="json")
        self.assertEqual((r.status_code, r.data["price"]), (200, "15.00"))
        self.assertEqual(self.client.delete(f"/api/events/{eid}/").status_code, 204)
        self.assertEqual(self.client.get(f"/api/events/{eid}/").status_code, 404)

    def test_validation_400(self):
        self.auth()
        self.assertEqual(self.client.post("/api/events/", self.payload(price="-1"), format="json").status_code, 400)
        self.assertEqual(self.client.post("/api/events/", self.payload(max_capacity=0), format="json").status_code, 400)
        self.assertEqual(self.client.post("/api/events/", {"title": "x"}, format="json").status_code, 400)

    def test_filters(self):
        r = self.client.get("/api/events/?category=webdev")
        self.assertEqual([e["title"] for e in r.data["results"]], ["Pricey Web"])
        r = self.client.get("/api/events/?min_price=50&max_price=70")
        self.assertEqual([e["title"] for e in r.data["results"]], ["Small"])
        r = self.client.get("/api/events/?search=cheap")
        self.assertEqual(r.data["count"], 1)

    def test_custom_endpoints(self):
        r = self.client.get("/api/events/cheap-or-webdev/")
        self.assertEqual(len(r.data), 3)
        r = self.client.get("/api/events/over-capacity/")
        self.assertEqual([e["title"] for e in r.data], ["Small"])

    def test_register_for_event(self):
        self.auth()
        eid = self.cheap_ai.id
        self.assertEqual(self.client.post(f"/api/events/{eid}/register/").status_code, 201)
        self.assertEqual(self.client.post(f"/api/events/{eid}/register/").status_code, 400)  # duplicate
        self.assertEqual(self.client.post(f"/api/events/{self.small.id}/register/").status_code, 400)  # full


class WebsiteTests(BaseData):
    def test_dashboard_public_and_filters(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Cheap AI")
        self.assertNotContains(r, "Inactive")          # inactive events are hidden
        r = self.client.get("/?category=webdev")
        self.assertContains(r, "Pricey Web")
        self.assertNotContains(r, "Cheap AI")
        r = self.client.get("/?deal=1")                # Q object: price < 50 OR webdev
        self.assertContains(r, "Cheap AI")
        self.assertContains(r, "Pricey Web")
        self.assertNotContains(r, "Pricey AI")

    def test_dashboard_shows_over_capacity_flag(self):
        self.assertContains(self.client.get("/"), "Over capacity")

    def test_register_page_creates_user_and_logs_in(self):
        r = self.client.post("/auth/register/", {"email": "new@x.test", "password": "Passw0rd!123",
                                                  "first_name": "New", "last_name": "User"})
        self.assertRedirects(r, "/")
        self.assertTrue(User.objects.filter(email="new@x.test").exists())
        self.assertContains(self.client.get("/"), "new@x.test")

    def test_register_page_shows_errors(self):
        r = self.client.post("/auth/register/", {"email": "bad", "password": "x"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Enter a valid email address")

    def test_login_logout(self):
        r = self.client.post("/auth/login/", {"email": "org@x.test", "password": "wrong"})
        self.assertContains(r, "Invalid email or password")
        r = self.client.post("/auth/login/", {"email": "org@x.test", "password": "Passw0rd!123"})
        self.assertRedirects(r, "/")
        self.assertEqual(self.client.post("/auth/logout/").status_code, 302)
        self.assertContains(self.client.get("/"), "Log in")

    def test_register_for_event_from_website(self):
        self.client.login(email="org@x.test", password="Passw0rd!123")
        r = self.client.post(f"/events/{self.cheap_ai.id}/register/", follow=True)
        self.assertContains(r, "You are registered")
        self.assertTrue(Registration.objects.filter(event=self.cheap_ai, attendee=self.org).exists())
        r = self.client.post(f"/events/{self.small.id}/register/", follow=True)
        self.assertContains(r, "This event is full")

    def test_register_for_event_requires_login(self):
        r = self.client.post(f"/events/{self.cheap_ai.id}/register/")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/auth/login/", r["Location"])


class CategoryFilterNoteTests(BaseData):
    def test_note_and_active_mark_for_a_category(self):
        r = self.client.get("/?category=webdev")
        self.assertContains(r, "Showing 1 event in Web")
        self.assertContains(r, 'mark-1 on') if False else None
        self.assertContains(r, ' on" href="?category=webdev#catalogue"')
        self.assertNotContains(self.client.get("/"), "Showing ")

    def test_note_for_deals_and_search(self):
        self.assertContains(self.client.get("/?deal=1"), "under $50 or in Web Development")
        self.assertContains(self.client.get("/?q=Cheap"), "matching")


class LoginToRegisterFlowTests(BaseData):
    def test_card_login_link_remembers_the_event(self):
        r = self.client.get("/")
        self.assertContains(r, f'id="event-{self.cheap_ai.id}"')
        self.assertContains(r, f"/auth/login/?next=/%23event-{self.cheap_ai.id}")

    def test_login_returns_to_the_event_card(self):
        nxt = f"/#event-{self.cheap_ai.id}"
        r = self.client.post("/auth/login/?next=/%23event-" + str(self.cheap_ai.id),
                             {"email": "org@x.test", "password": "Passw0rd!123"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(r["Location"], nxt)

    def test_login_never_redirects_to_another_site(self):
        for bad in ["https://evil.example/", "//evil.example/x", "javascript:alert(1)"]:
            r = self.client.post("/auth/login/?next=" + bad, {"email": "org@x.test", "password": "Passw0rd!123"})
            self.assertEqual(r["Location"], "/", bad)
            self.client.logout()

    def test_register_button_returns_to_the_same_card(self):
        self.client.login(email="org@x.test", password="Passw0rd!123")
        r = self.client.post(f"/events/{self.cheap_ai.id}/register/")
        self.assertEqual(r["Location"], f"/#event-{self.cheap_ai.id}")


class ApiRootTests(TestCase):
    def test_api_root_lists_every_endpoint(self):
        r = self.client.get("/api/", HTTP_ACCEPT="application/json")
        self.assertEqual(r.status_code, 200)
        for key in ["events", "categories", "users", "events_detail", "events_register", "users_detail",
                    "events_cheap_or_webdev", "events_over_capacity", "auth_register", "auth_login",
                    "browsable_api_login", "admin_site", "website"]:
            self.assertIn(key, r.json())


class UserListApiTests(BaseData):
    def test_user_list_is_admin_only(self):
        c = APIClient()
        self.assertEqual(c.get("/api/users/").status_code, 401)          # no token
        c.force_authenticate(self.org)
        self.assertEqual(c.get("/api/users/").status_code, 403)          # normal user
        admin = User.objects.create_superuser("root@x.test", "Passw0rd!123")
        c.force_authenticate(admin)
        r = c.get("/api/users/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["count"], 7)
        self.assertNotIn("password", r.data["results"][0])


class AdminPagesTests(BaseData):
    def setUp(self):
        self.root = User.objects.create_superuser("root@x.test", "Passw0rd!123")
        self.client.force_login(self.root)

    def test_dashboard_shows_stats(self):
        r = self.client.get("/admin/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Over capacity")
        self.assertContains(r, "Add New Event")
        self.assertEqual({s["label"]: s["value"] for s in r.context["stats"]}["Over capacity"], 1)

    def test_changelists_and_filters_load(self):
        for url in ["/admin/events/event/", "/admin/events/event/?capacity=over", "/admin/events/event/?capacity=space",
                    "/admin/events/registration/", "/admin/events/category/", "/admin/users/user/",
                    "/admin/events/event/add/", "/admin/users/user/add/"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_over_capacity_filter_and_status_pill(self):
        r = self.client.get("/admin/events/event/?capacity=over")
        self.assertContains(r, "Small")
        self.assertNotContains(r, "Pricey Web")
        self.assertContains(self.client.get("/admin/events/event/"), "Over capacity")

    def test_event_page_lists_attendees_inline(self):
        self.assertContains(self.client.get(f"/admin/events/event/{self.small.id}/change/"), "u0@x.test")

    def test_deactivate_action_never_deactivates_yourself(self):
        self.client.post("/admin/users/user/", {"action": "deactivate_users", "_selected_action": [self.root.pk, self.users[0].pk]})
        self.root.refresh_from_db(); self.users[0].refresh_from_db()
        self.assertTrue(self.root.is_active)
        self.assertFalse(self.users[0].is_active)


class AdminDashboardTableTests(BaseData):
    def test_dashboard_table_has_counts_and_buttons(self):
        root = User.objects.create_superuser("root2@x.test", "Passw0rd!123")
        self.client.force_login(root)
        r = self.client.get("/admin/")
        self.assertContains(r, "View / Edit")
        self.assertContains(r, "+ Add")
        self.assertContains(r, "Quick find")
        self.assertContains(r, 'class="eh-table"')


class AdminLayoutTests(BaseData):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser("root3@x.test", "Passw0rd!123"))

    def test_sidebar_on_every_admin_page(self):
        for url in ["/admin/", "/admin/events/event/", "/admin/users/user/", "/admin/events/event/add/"]:
            r = self.client.get(url)
            self.assertContains(r, 'class="eh-side"', msg_prefix=url)
            self.assertContains(r, "Registrations", msg_prefix=url)

    def test_dashboard_panels_have_real_data(self):
        r = self.client.get("/admin/")
        self.assertTrue(r.context["event_rows"])
        self.assertContains(r, "Places taken per event")
        self.assertContains(r, "Recent registrations")
        self.assertContains(r, "eh-two")
        over = [x for x in r.context["event_rows"] if x["over"]]
        self.assertEqual([x["event"].title for x in over], ["Small"])


class AdminListHeadTests(BaseData):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser("root4@x.test", "Passw0rd!123"))

    def test_user_list_has_heading_stats_avatar_and_status(self):
        r = self.client.get("/admin/users/user/")
        self.assertContains(r, "User management")
        self.assertContains(r, "Manage website users, roles and permissions.")
        self.assertContains(r, "Administrators")
        self.assertContains(r, 'class="eh-avatar"')
        self.assertContains(r, "pill-ok")
        stats = {s["label"]: s["value"] for s in r.context["eh_stats"]}
        self.assertEqual(stats["Total users"], User.objects.count())

    def test_event_list_stats(self):
        stats = {s["label"]: s["value"] for s in self.client.get("/admin/events/event/").context["eh_stats"]}
        self.assertEqual(stats["Over capacity"], 1)
        self.assertEqual(stats["Total events"], Event.objects.count())

    def test_logout_button_in_sidebar_is_post_form(self):
        self.assertContains(self.client.get("/admin/"), 'action="/admin/logout/"')


class AdminFormLayoutTests(BaseData):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser("root5@x.test", "Passw0rd!123"))

    def test_form_pages_have_header_card(self):
        r = self.client.get("/admin/events/event/add/")
        self.assertContains(r, "eh-formhead")
        self.assertContains(r, "Add event")
        r = self.client.get(f"/admin/events/event/{self.small.id}/change/")
        self.assertContains(r, "Edit event")

    def test_filters_render_as_dropdowns(self):
        r = self.client.get("/admin/events/event/")
        self.assertContains(r, "eh-filters")
        self.assertContains(r, "Capacity: Over capacity")
        self.assertNotContains(r, 'id="changelist-filter"')


class AdminPasswordColumnTests(BaseData):
    def test_password_column_is_masked_never_the_real_hash(self):
        root = User.objects.create_superuser("root6@x.test", "Passw0rd!123")
        self.client.force_login(root)
        r = self.client.get("/admin/users/user/")
        self.assertContains(r, "Password")
        self.assertContains(r, "pbkdf2 sha256")
        self.assertContains(r, f"/admin/users/user/{root.pk}/password/")
        self.assertNotContains(r, root.password)           # the hash itself is never printed
        self.assertNotContains(r, "Passw0rd!123")
        User.objects.create_user("nopw@x.test", None)
        self.assertContains(self.client.get("/admin/users/user/"), "Not set")


class AdminLoginAndBlurbTests(TestCase):
    def test_login_page_has_intro_and_no_server_error(self):
        r = self.client.get("/admin/login/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Sign in with your admin email")
        self.assertContains(r, 'id="id_username"')

    def test_dashboard_rows_have_descriptions_not_repeated_section_names(self):
        self.client.force_login(User.objects.create_superuser("root7@x.test", "Passw0rd!123"))
        r = self.client.get("/admin/")
        self.assertContains(r, "Who joined which event")
        self.assertContains(r, "Topics that events belong to")
