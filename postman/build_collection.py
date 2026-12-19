"""Builds EventHub_API_Tests.postman_collection.json (run: python postman/build_collection.py)."""
import json

BASE = "{{base_url}}"


def req(name, method, path, body=None, auth=False, tests=(), pre=()):
    headers = [{"key": "Content-Type", "value": "application/json"}] if body is not None else []
    if auth:
        headers.append({"key": "Authorization", "value": "Token {{token}}"})
    r = {"method": method, "header": headers,
         "url": {"raw": BASE + path, "host": ["{{base_url}}"], "path": path.split("?")[0].strip("/").split("/") + [""]}}
    if "?" in path:
        r["url"]["query"] = [dict(zip(("key", "value"), kv.split("="))) for kv in path.split("?")[1].split("&")]
    if body is not None:
        r["body"] = {"mode": "raw", "raw": json.dumps(body, indent=2), "options": {"raw": {"language": "json"}}}
    events = [{"listen": "test", "script": {"type": "text/javascript", "exec": list(tests)}}]
    if pre:
        events.append({"listen": "prerequest", "script": {"type": "text/javascript", "exec": list(pre)}})
    return {"name": name, "event": events, "request": r}


def status(code, label):
    return f'pm.test("{label}: status is {code}", () => pm.response.to.have.status({code}));'


EVENT = {"title": "Postman Conference", "description": "Created from Postman", "category": "{{category_id}}", "location": "Bangkok",
         "price": "45.00", "max_capacity": 100, "start_date": "2027-03-01T09:00:00Z"}

auth_items = [
    req("Register user (201)", "POST", "/api/auth/register/",
        {"email": "{{new_email}}", "password": "Passw0rd!123", "first_name": "Post", "last_name": "Man"},
        tests=[status(201, "register"), 'pm.test("password not leaked", () => pm.expect(pm.response.json()).to.not.have.property("password"));'],
        pre=['pm.collectionVariables.set("new_email", "pm" + Date.now() + "@eventhub.test");']),
    req("Register invalid (400)", "POST", "/api/auth/register/", {"email": "not-an-email", "password": "x"},
        tests=[status(400, "invalid register")]),
    req("Login bad password (400)", "POST", "/api/auth/login/",
        {"email": "organizer1@eventhub.test", "password": "wrong"}, tests=[status(400, "bad login")]),
    req("Login (200) - saves token", "POST", "/api/auth/login/",
        {"email": "organizer1@eventhub.test", "password": "Passw0rd!123"},
        tests=[status(200, "login"), 'pm.collectionVariables.set("token", pm.response.json().token);',
               'pm.test("token returned", () => pm.expect(pm.collectionVariables.get("token")).to.be.a("string"));']),
]

cat_items = [
    req("List categories (200) - saves category_id", "GET", "/api/categories/",
        tests=[status(200, "categories"),
               'const webdev = pm.response.json().results.find(c => c.slug === "webdev");',
               'pm.collectionVariables.set("category_id", webdev.id);']),
]

event_items = [
    req("Create event without token (401)", "POST", "/api/events/", EVENT, tests=[status(401, "no auth")]),
    req("Create event (201) - saves event_id", "POST", "/api/events/", EVENT, auth=True,
        tests=[status(201, "create"), 'const e = pm.response.json();', 'pm.collectionVariables.set("event_id", e.id);',
               'pm.test("organizer set from token", () => pm.expect(e.organizer_email).to.eql("organizer1@eventhub.test"));',
               'pm.test("nested category_detail", () => pm.expect(e.category_detail.slug).to.eql("webdev"));']),
    req("Create event invalid price (400)", "POST", "/api/events/", {**EVENT, "price": "-5.00"}, auth=True,
        tests=[status(400, "negative price"), 'pm.test("price error", () => pm.expect(pm.response.json()).to.have.property("price"));']),
    req("Create event missing fields (400)", "POST", "/api/events/", {"title": "Only title"}, auth=True,
        tests=[status(400, "missing fields")]),
    req("List events (200)", "GET", "/api/events/",
        tests=[status(200, "list"), 'pm.test("paginated", () => pm.expect(pm.response.json()).to.have.property("results"));']),
    req("Get event (200)", "GET", "/api/events/{{event_id}}/",
        tests=[status(200, "detail"), 'pm.test("same id", () => pm.expect(pm.response.json().id).to.eql(Number(pm.collectionVariables.get("event_id"))));']),
    req("Get missing event (404)", "GET", "/api/events/999999/", tests=[status(404, "not found")]),
    req("Update event PUT (200)", "PUT", "/api/events/{{event_id}}/", {**EVENT, "title": "Postman Conference (edited)"}, auth=True,
        tests=[status(200, "put"), 'pm.test("title changed", () => pm.expect(pm.response.json().title).to.include("edited"));']),
    req("Partial update PATCH (200)", "PATCH", "/api/events/{{event_id}}/", {"price": "30.00"}, auth=True,
        tests=[status(200, "patch"), 'pm.test("price changed", () => pm.expect(pm.response.json().price).to.eql("30.00"));']),
    req("Register for event (201)", "POST", "/api/events/{{event_id}}/register/", auth=True,
        tests=[status(201, "register attendee")]),
    req("Register twice (400)", "POST", "/api/events/{{event_id}}/register/", auth=True,
        tests=[status(400, "duplicate registration")]),
    req("Delete event (204)", "DELETE", "/api/events/{{event_id}}/", auth=True, tests=[status(204, "delete")]),
    req("Get deleted event (404)", "GET", "/api/events/{{event_id}}/", tests=[status(404, "gone after delete")]),
]

users_items = [
    req("List users without token (401)", "GET", "/api/users/", tests=[status(401, "users no token")]),
    req("List users as normal user (403)", "GET", "/api/users/", auth=True, tests=[status(403, "users non-admin")]),
    req("Admin login (200) - saves admin_token", "POST", "/api/auth/login/",
        {"email": "admin@eventhub.test", "password": "Passw0rd!123"},
        tests=[status(200, "admin login"), 'pm.collectionVariables.set("admin_token", pm.response.json().token);']),
    {**req("List users as admin (200)", "GET", "/api/users/", tests=[status(200, "users admin"),
        'pm.test("emails listed, no passwords", () => { const r = pm.response.json().results; pm.expect(r.length).to.be.above(0); pm.expect(r[0]).to.not.have.property("password"); });']),
     "request": {**req("x", "GET", "/api/users/")["request"], "header": [{"key": "Authorization", "value": "Token {{admin_token}}"}]}},
]

filter_items = [
    req("Filter by category slug", "GET", "/api/events/?category=webdev",
        tests=[status(200, "filter category"), 'pm.test("all webdev", () => pm.response.json().results.forEach(e => pm.expect(e.category_detail.slug).to.eql("webdev")));']),
    req("Filter by price range", "GET", "/api/events/?min_price=20&max_price=100",
        tests=[status(200, "filter price"), 'pm.test("in range", () => pm.response.json().results.forEach(e => pm.expect(Number(e.price)).to.be.within(20, 100)));']),
    req("Search by title", "GET", "/api/events/?search=django", tests=[status(200, "search")]),
    req("Q objects: price < 50 OR webdev", "GET", "/api/events/cheap-or-webdev/",
        tests=[status(200, "Q query"), 'pm.test("price<50 or webdev", () => pm.response.json().forEach(e => pm.expect(Number(e.price) < 50 || e.category_detail.slug === "webdev").to.be.true));']),
    req("F expressions: over capacity", "GET", "/api/events/over-capacity/",
        tests=[status(200, "F query"), 'pm.test("attendees > capacity", () => pm.response.json().forEach(e => pm.expect(e.registered_count).to.be.above(e.max_capacity)));']),
]

collection = {
    "info": {"name": "EventHub API Tests", "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
             "description": "Run `python manage.py seed_data` then `python manage.py runserver` before running."},
    "item": [{"name": "1. Auth", "item": auth_items}, {"name": "2. Categories", "item": cat_items},
             {"name": "3. Events CRUD", "item": event_items}, {"name": "4. Filters and ORM endpoints", "item": filter_items}, {"name": "5. Users (admin only)", "item": users_items}],
    "variable": [{"key": "base_url", "value": "http://127.0.0.1:8000"}, {"key": "token", "value": ""},
                 {"key": "admin_token", "value": ""}, {"key": "event_id", "value": ""}, {"key": "category_id", "value": ""}, {"key": "new_email", "value": ""}],
}
with open("postman/EventHub_API_Tests.postman_collection.json", "w") as f:
    json.dump(collection, f, indent=2)
print("written")
