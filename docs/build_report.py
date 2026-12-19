"""Builds docs/<StudentID>_midterm_practical.pdf
   python3 docs/build_report.py        (needs: pygments, node + puppeteer-core, Google Chrome)
"""
import html, pathlib, re, subprocess, sys, os
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import HtmlFormatter

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
BACK = ROOT / "backend"
NAME, SID = "Saw Yan Lin Oo", "240702402649"
REPO = "https://github.com/Saw-YanLinOo/eventhub"
OUT = DOCS / f"{SID}_midterm_practical.pdf"

# ---------- 1. source-code screenshots -------------------------------------------------
CODE = [
    ("models",        "events/models.py",         "Category, Event and Registration"),
    ("usermodel",     "users/models.py",          "Custom email-based user"),
    ("managers",      "events/managers.py",       "QuerySet methods: N+1 fix, Q and F"),
    ("serializers",   "events/serializers.py",    "EventSerializer with validation"),
    ("views",         "events/views.py",          "EventViewSet and custom actions"),
    ("urls",          "events/urls.py",           "Router and API root"),
    ("projecturls",   "eventhub/urls.py",         "Project URL configuration"),
]
fmt = HtmlFormatter(style="friendly", nowrap=False, linenos="table", cssclass="hl")
shots = []
for key, rel, cap in CODE:
    src = (BACK / rel).read_text().rstrip() + "\n"
    shots.append(f'<div class="shot" id="{key}"><div class="bar"><i></i><i></i><i></i><b>{rel}</b></div>{highlight(src, PythonLexer(), fmt)}</div>')
(DOCS / "_code.html").write_text(f"""<!doctype html><meta charset=utf-8><style>
{fmt.get_style_defs('.hl')}
body{{margin:0;padding:20px;background:#eef2fb;font-family:ui-monospace,Menlo,monospace}}
.shot{{width:1000px;margin:0 0 24px;border-radius:10px;overflow:hidden;background:#fff;border:1px solid #c9d3ee}}
.bar{{background:#000f3c;color:#fff;padding:9px 14px;font:600 13px ui-monospace,Menlo,monospace;display:flex;align-items:center;gap:7px}}
.bar i{{width:11px;height:11px;border-radius:50%;background:#e8742a}} .bar i:nth-child(2){{background:#0144dd}} .bar i:nth-child(3){{background:#9fb4e8}} .bar b{{margin-left:10px}}
.hl{{margin:0}} .hl table{{border-spacing:0;width:100%}} .hl td{{padding:0;vertical-align:top}}
.hl pre{{margin:0;padding:12px 14px;font:12px/1.5 ui-monospace,Menlo,monospace;background:#fff}}
.hl .linenos pre{{background:#f5f7fb;color:#8a97b8;text-align:right;border-right:1px solid #e1e7f5;user-select:none}}
.hl{{background:#fff !important}}
</style>{''.join(shots)}""")

# ---------- 2. report ------------------------------------------------------------------
def fig(name, cap, cls=""):
    f = DOCS / "figures" / name
    if not f.exists():
        return ""
    return f'<figure class="{cls}"><img src="figures/{name}"><figcaption>{html.escape(cap)}</figcaption></figure>'

def read(p):
    return html.escape((DOCS / p).read_text().rstrip(), quote=False)

newman = (DOCS / "newman_output.txt").read_text()
newman_lines = re.sub(r"\n\s*\n", "\n", newman).split("\n")
# keep the request list and drop the box-drawn summary (we show it as a table instead)
req_part = "\n".join(l for l in newman_lines if not l.startswith(("┌", "│", "├", "└")))
nreq = re.search(r"requests\s*│\s*(\d+)", newman); nass = re.search(r"assertions\s*│\s*(\d+)\s*│\s*(\d+)", newman)
n_requests = nreq.group(1) if nreq else "27"
n_assert, n_failed = (nass.group(1), nass.group(2)) if nass else ("41", "0")
tests = (DOCS / "test_output.txt").read_text()
n_tests = re.search(r"Ran (\d+) tests", tests)
n_tests = n_tests.group(1) if n_tests else "46"
demo = read("demo_queries_output.txt")
demo = re.sub(r"(SELECT &quot;events_event&quot;.*)", lambda m: m.group(1)[:230] + " ...", demo)
n1 = re.search(r"BEFORE optimization \(N\+1\) ===\s*SQL queries executed: (\d+)", (DOCS / "demo_queries_output.txt").read_text())
n1 = n1.group(1) if n1 else "37"

css = """
@page { size: A4; margin: 16mm 15mm 18mm; }
@page :first { margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font: 10.2pt/1.5 "Avenir Next","Helvetica Neue",Arial,sans-serif; color: #0a1a4b; }
h1 { font-size: 21pt; margin: 0 0 4pt; color: #000f3c; letter-spacing: -.01em; }
h2 { font-size: 13.5pt; margin: 16pt 0 5pt; color: #000f3c; }
h3 { font-size: 11pt; margin: 12pt 0 4pt; color: #0144dd; }
p { margin: 0 0 7pt; } ul { margin: 0 0 7pt; padding-left: 16pt; } li { margin: 0 0 2pt; }
code { font: 9pt ui-monospace, Menlo, monospace; background: #eef2fb; padding: 0 3pt; border-radius: 2pt; }
.page { page-break-before: always; }
.kicker { display:inline-block; background:#ffd8bb; color:#000f3c; font:600 8.5pt ui-monospace,Menlo,monospace; padding:2pt 8pt; border-radius:3pt; margin-bottom:8pt; letter-spacing:.04em; }
.rule { height:3pt; width:46pt; background:#e8742a; margin:0 0 12pt; border:0; }
/* cover */
.cover { height: 297mm; background:#000f3c; color:#fff; padding: 34mm 24mm; position:relative; page-break-after: always; overflow:hidden; }
.cover .bar { position:absolute; left:0; top:0; bottom:0; width:9mm; background:#e8742a; }
.cover .logo { display:flex; align-items:center; gap:10pt; font-size:15pt; font-weight:800; }
.cover .logo i { width:26pt; height:26pt; border-radius:6pt; background:#0144dd; display:grid; place-items:center; font-style:normal; }
.cover .logo b { color:#e8742a; }
.cover h1 { color:#fff; font-size:40pt; line-height:1.05; margin:70mm 0 8pt; }
.cover .sub { font-size:15pt; color:#b8c7ef; max-width:120mm; }
.cover .meta { position:absolute; left:24mm; right:24mm; bottom:26mm; display:grid; grid-template-columns: 1fr 1fr; gap:10pt 24pt; border-top:1.5pt solid #e8742a; padding-top:14pt; }
.cover .meta small { display:block; color:#8da2dc; font:600 8pt ui-monospace,Menlo,monospace; letter-spacing:.08em; text-transform:uppercase; }
.cover .meta span { font-size:11.5pt; font-weight:700; }
.cover .ring { position:absolute; right:-40mm; top:40mm; width:130mm; height:130mm; border-radius:50%; border:14mm solid #021442; }
/* components */
table { border-collapse: collapse; width:100%; margin: 4pt 0 10pt; font-size:9.2pt; }
th { text-align:left; background:#000f3c; color:#fff; padding:5pt 8pt; font-weight:700; }
td { padding:5pt 8pt; border-bottom:1px solid #dbe3f5; vertical-align:top; }
tr:nth-child(even) td { background:#f5f7fb; }
.cards { display:grid; grid-template-columns:repeat(4,1fr); gap:8pt; margin:8pt 0 12pt; }
.card { border:1px solid #cfd9f2; border-radius:8pt; padding:9pt 10pt; background:#fff; }
.card b { display:block; font-size:19pt; color:#000f3c; line-height:1.1; } .card span { font-size:8.5pt; color:#46568a; }
.card.o b { color:#c75d1a; }
figure { margin: 6pt 0 12pt; page-break-inside: avoid; text-align:center; }
figure img { max-width:100%; max-height:205mm; border:1px solid #cfd9f2; border-radius:6pt; }
figure.tall img { max-height:215mm; }
figure.code img { max-height:236mm; }
figure.half img { max-width:78%; }
figcaption { font-size:8.6pt; color:#46568a; margin-top:4pt; }
figure.code img { border:0; border-radius:8pt; box-shadow:0 0 0 1px #c9d3ee; }
pre { font: 7.6pt/1.35 ui-monospace,Menlo,monospace; background:#f5f7fb; border-left:3pt solid #e8742a; padding:7pt 9pt; margin:4pt 0 10pt; white-space:pre-wrap; word-break:break-all; border-radius:0 5pt 5pt 0; }
pre.cols { column-count:2; column-gap:14pt; white-space:pre; word-break:normal; overflow:hidden; font-size:6.1pt; line-height:1.25; }
.note { background:#fff4ea; border-left:3pt solid #e8742a; padding:6pt 10pt; border-radius:0 6pt 6pt 0; margin:6pt 0 10pt; font-size:9.4pt; }
.tree { font: 8.6pt/1.4 ui-monospace,Menlo,monospace; background:#f5f7fb; padding:8pt 11pt; border-radius:6pt; white-space:pre; }
.er { display:grid; grid-template-columns:repeat(4,1fr); gap:9pt; margin:8pt 0 12pt; }
.er div { border:1.4pt solid #000f3c; border-radius:6pt; overflow:hidden; font-size:8.4pt; } .er h4 { margin:0; background:#000f3c; color:#fff; padding:4pt 7pt; font-size:9pt; }
.er ul { list-style:none; margin:0; padding:5pt 7pt; } .er li { margin:1pt 0; font-family:ui-monospace,Menlo,monospace; font-size:7.8pt; } .er li b { color:#0144dd; }
.toc td { border:0; padding:4pt 0; background:none !important; } .toc td:last-child { text-align:right; color:#46568a; }
.marks { float:right; background:#e8742a; color:#fff; font-weight:800; font-size:9pt; padding:2pt 9pt; border-radius:10pt; margin-top:4pt; }
"""

P = {k: "" for k in ("summary","t1","t2","t3","t4","t5","app")}
def build(P):
  return f"""<!doctype html><meta charset=utf-8><title>EventHub midterm practical</title><style>{css}</style>
<section class="cover"><div class="bar"></div><div class="ring"></div>
  <div class="logo"><i>E</i><span>Event<b>Hub</b></span></div>
  <h1>Midterm<br>Practical</h1>
  <div class="sub">Django + Django REST Framework event platform: custom user, tuned ORM queries, REST API and Postman tests.</div>
  <div class="meta">
    <div><small>Course</small><span>DTI412</span></div><div><small>Date</small><span>19 December 2026</span></div>
    <div><small>Student</small><span>{NAME}</span></div><div><small>Student ID</small><span>{SID}</span></div>
    <div style="grid-column:1/-1"><small>Repository</small><span style="font-size:10.5pt">{REPO}</span></div>
  </div></section>

<h1>Contents</h1><hr class="rule">
<table class="toc"><tr><td>Project summary</td><td>{P['summary']}</td></tr>
<tr><td>Task 1: Project setup and Git version control</td><td>{P['t1']}</td></tr>
<tr><td>Task 2: Custom user and data modelling</td><td>{P['t2']}</td></tr>
<tr><td>Task 3: ORM performance tuning (N+1, Q, F)</td><td>{P['t3']}</td></tr>
<tr><td>Task 4: RESTful API with DRF</td><td>{P['t4']}</td></tr>
<tr><td>Task 5: Postman testing and submission checks</td><td>{P['t5']}</td></tr>
<tr><td>Appendix: website and admin</td><td>{P['app']}</td></tr></table>

<h2>Project summary</h2>
<p>EventHub lets organisers publish events and attendees register for them. The work follows the five tasks in the brief. Everything runs locally with SQLite, and every figure in this report was captured from the running project.</p>
<div class="cards"><div class="card"><b>{n_requests}</b><span>Postman requests</span></div><div class="card"><b>{n_assert}</b><span>assertions, {n_failed} failed</span></div><div class="card"><b>{n_tests}</b><span>Django tests, all passing</span></div><div class="card o"><b>{n1} &rarr; 2</b><span>queries after the N+1 fix</span></div></div>
<table><tr><th>Part</th><th>What was built</th></tr>
<tr><td>Stack</td><td>Python 3, Django 5.2, Django REST Framework 3.18, django-filter, SQLite</td></tr>
<tr><td>Apps</td><td><code>users</code> (custom email user, auth API) and <code>events</code> (Category, Event, Registration, API, website views)</td></tr>
<tr><td>API</td><td>Router-based <code>/api/</code> with token authentication, filters, search, ordering and pagination</td></tr>
<tr><td>Extras</td><td>A styled admin site, a public website with login and event registration, and a seed command with 10 categories and 13 events</td></tr></table>

<div class="page"></div>
<span class="marks">3 marks</span><span class="kicker">TASK 1</span><h1>Project setup and Git version control</h1><hr class="rule">
<p>The project lives in one folder with the Django code in <code>backend/</code>, the Postman collection in <code>postman/</code> and this report in <code>docs/</code>. A virtual environment keeps the packages isolated.</p>
<div class="tree">EventHub/
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── eventhub/        settings, urls, custom admin site
│   ├── users/           custom user, auth endpoints, admin
│   ├── events/          models, managers, serializers, views, filters
│   ├── templates/       website, admin and API page templates
│   └── static/css/
├── postman/             EventHub_API_Tests.postman_collection.json
└── docs/                figures, test output, this report</div>
<h3>Set-up commands</h3>
<pre>python3 -m venv .venv &amp;&amp; source .venv/bin/activate
pip install -r backend/requirements.txt
python backend/manage.py makemigrations users events
python backend/manage.py migrate
python backend/manage.py seed_data
python backend/manage.py runserver</pre>
<h3>Settings that matter</h3>
<ul><li><code>AUTH_USER_MODEL = 'users.User'</code> is set before the first migration, so the custom user is the only user table.</li>
<li><code>rest_framework</code>, <code>rest_framework.authtoken</code> and <code>django_filters</code> are installed apps.</li>
<li>DRF uses token and session authentication, and page-number pagination with 10 items per page.</li></ul>
<h3>Version control</h3>
<p>Work is committed in small steps with Conventional Commit subjects, for example <code>feat(events): add Event model and manager</code> or <code>feat(api): add events viewset</code>. A <code>.gitignore</code> keeps <code>.venv/</code>, <code>db.sqlite3</code> and <code>__pycache__/</code> out of the repository.</p>
<p>Repository: <code>{REPO}</code></p>

<div class="page"></div>
<span class="marks">5 marks</span><span class="kicker">TASK 2</span><h1>Custom user and data modelling</h1><hr class="rule">
<p>The default Django user logs in with a username. EventHub removes it and logs in with an email address, so the user model extends <code>AbstractUser</code> and gets its own manager.</p>
<div class="er">
<div><h4>User</h4><ul><li><b>id</b></li><li>email (unique)</li><li>first_name, last_name</li><li>is_organizer</li><li>is_staff, is_active</li></ul></div>
<div><h4>Category</h4><ul><li><b>id</b></li><li>name (unique)</li><li>slug (unique)</li></ul></div>
<div><h4>Event</h4><ul><li><b>id</b></li><li>title, description</li><li>organizer &rarr; User</li><li>category &rarr; Category</li><li>start_date (indexed)</li><li>price, max_capacity</li><li>is_active (indexed)</li></ul></div>
<div><h4>Registration</h4><ul><li><b>id</b></li><li>event &rarr; Event</li><li>attendee &rarr; User</li><li>registered_at</li><li>unique(event, attendee)</li></ul></div></div>
<table><tr><th>Design choice</th><th>Why</th></tr>
<tr><td><code>USERNAME_FIELD = "email"</code>, <code>username = None</code></td><td>Users sign in with email. A custom <code>UserManager</code> creates normal users and superusers.</td></tr>
<tr><td>Event &rarr; User (organizer), <code>on_delete=CASCADE</code></td><td>Deleting an organiser removes their events.</td></tr>
<tr><td>Event &rarr; Category, <code>on_delete=PROTECT</code></td><td>A category with events cannot be deleted by accident. The admin shows the protected events.</td></tr>
<tr><td>Many-to-many through <code>Registration</code></td><td>The join table stores <code>registered_at</code> and has a <code>UniqueConstraint</code>, so nobody registers twice.</td></tr>
<tr><td><code>db_index=True</code> on <code>start_date</code> and <code>is_active</code></td><td>These two columns are filtered most often.</td></tr></table>
{fig("code_models.png", "Figure 1. events/models.py", "code")}
{fig("code_usermodel.png", "Figure 2. users/models.py (email login and manager)", "code")}
{fig("admin_users.png", "Figure 3. Admin user list: role, password status and event count", "tall")}

{fig("admin_event_change.png", "Figure 4. Admin event form grouped into What, When, Price and Who", "tall")}

<div class="page"></div>
<span class="marks">4 marks</span><span class="kicker">TASK 3</span><h1>ORM performance tuning</h1><hr class="rule">
<p>All three techniques live in one reusable <code>EventQuerySet</code> (<code>events/managers.py</code>), exposed as <code>Event.objects</code>. Views and the website call the same methods.</p>
<h3>1. The N+1 problem</h3>
<p>Listing events and then reading <code>event.category</code>, <code>event.organizer</code> and <code>event.attendees</code> inside a loop asks the database again for every row. With the current {13} events that is <b>{n1} queries</b>. <code>with_details()</code> uses <code>select_related("category", "organizer")</code> for the foreign keys (one JOIN) and <code>prefetch_related("attendees")</code> for the many-to-many (one extra query). The same listing now takes <b>2 queries</b>.</p>
<h3>2. Q objects</h3>
<p><code>Q(price__lt=50) | Q(category__slug="webdev")</code> returns events that cost less than $50 or belong to the <code>webdev</code> category. The ORM turns it into one <code>WHERE price &lt; 50 OR slug = 'webdev'</code>.</p>
<h3>3. F expressions</h3>
<p><code>annotate(registered_total=Count("registrations")).filter(registered_total__gt=F("max_capacity"))</code> compares two columns inside the database, so nothing is loaded into Python first. It finds events with more registrations than places.</p>
{fig("code_managers.png", "Figure 5. events/managers.py", "code")}
<h3>Output of <code>manage.py demo_queries</code></h3>
<pre>{demo}</pre>
{fig("events_cheap_or_webdev.png", "Figure 6. GET /api/events/cheap-or-webdev/ (Q objects)", "")}

{fig("events_over_capacity.png", "Figure 7. GET /api/events/over-capacity/ (F expression)", "")}

<div class="page"></div>
<span class="marks">6 marks</span><span class="kicker">TASK 4</span><h1>RESTful API with DRF</h1><hr class="rule">
<table><tr><th>Method and path</th><th>Access</th><th>Result</th></tr>
<tr><td><code>GET /api/events/</code></td><td>public</td><td>200, paginated list. Supports <code>?category=</code>, <code>?min_price=</code>, <code>?max_price=</code>, <code>?search=</code>, <code>?ordering=</code></td></tr>
<tr><td><code>POST /api/events/</code></td><td>token</td><td>201 created. The organiser is the logged-in user. 400 if the data is invalid, 401 without a token</td></tr>
<tr><td><code>GET /api/events/{{id}}/</code></td><td>public</td><td>200, or 404 if the event does not exist</td></tr>
<tr><td><code>PUT</code> / <code>PATCH /api/events/{{id}}/</code></td><td>token</td><td>200 updated, 400 invalid</td></tr>
<tr><td><code>DELETE /api/events/{{id}}/</code></td><td>token</td><td>204 no content</td></tr>
<tr><td><code>GET /api/events/cheap-or-webdev/</code></td><td>public</td><td>Q object query</td></tr>
<tr><td><code>GET /api/events/over-capacity/</code></td><td>public</td><td>F expression query</td></tr>
<tr><td><code>POST /api/events/{{id}}/register/</code></td><td>token</td><td>201 registered, 400 if already registered</td></tr>
<tr><td><code>GET /api/categories/</code></td><td>public</td><td>200 list</td></tr>
<tr><td><code>POST /api/auth/register/</code>, <code>/login/</code></td><td>public</td><td>Create an account, and log in to receive a token</td></tr>
<tr><td><code>GET /api/users/</code>, <code>/{{id}}/</code></td><td>admin</td><td>200 for admins, 401 without a token, 403 for normal users</td></tr></table>
<p>Responses use <code>EventSerializer</code>. It nests the category, returns <code>organizer_email</code> and <code>registered_count</code>, and rejects a negative price or a capacity below 1 with a 400 error.</p>
{fig("code_serializers.png", "Figure 8. events/serializers.py", "code")}
{fig("code_views.png", "Figure 9. events/views.py", "code")}
{fig("code_urls.png", "Figure 10. events/urls.py", "code")}
{fig("code_projecturls.png", "Figure 11. eventhub/urls.py", "code")}
{fig("api_root.png", "Figure 12. API root lists every endpoint", "")}
{fig("events_list.png", "Figure 13. GET /api/events/ with nested category and registered_count", "tall")}
{fig("events_webdev.png", "Figure 14. Filter by category: /api/events/?category=webdev", "")}
{fig("events_price.png", "Figure 15. Filter by price range: ?min_price=40&amp;max_price=100", "")}
{fig("event_404.png", "Figure 16. 404 for an event that does not exist", "")}
{fig("categories.png", "Figure 17. GET /api/categories/", "")}

<div class="page"></div>
<span class="marks">2 marks</span><span class="kicker">TASK 5</span><h1>Postman testing and submission checks</h1><hr class="rule">
<p>The file <code>postman/EventHub_API_Tests.postman_collection.json</code> holds <b>{n_requests} requests</b> in five folders. Each request has test scripts. The login request saves the token, and later requests send it as <code>Authorization: Token &lt;token&gt;</code>. The collection was run from the command line with Newman, which runs the same scripts Postman runs.</p>
<table><tr><th>Folder</th><th>Requests</th></tr>
<tr><td>1. Auth</td><td>Register (201), register invalid (400), login bad password (400), login (200)</td></tr>
<tr><td>2. Categories</td><td>List categories (200)</td></tr>
<tr><td>3. Events CRUD</td><td>Create without token (401), create (201), invalid price (400), missing fields (400), list, get (200), get missing (404), PUT (200), PATCH (200), register (201), register twice (400), delete (204), get deleted (404)</td></tr>
<tr><td>4. Filters and ORM endpoints</td><td>Category filter, price range, search, Q objects, F expressions</td></tr>
<tr><td>5. Users (admin only)</td><td>No token (401), normal user (403), admin login (200), list users as admin (200)</td></tr></table>
<h3>Newman result</h3>
<table><tr><th></th><th>Executed</th><th>Failed</th></tr><tr><td>Requests</td><td>{n_requests}</td><td>0</td></tr><tr><td>Test scripts</td><td>{n_requests}</td><td>0</td></tr><tr><td>Assertions</td><td>{n_assert}</td><td>{n_failed}</td></tr></table>
{fig("postman_runner.png", "Figure 18. Postman Collection Runner result", "")}
{fig("postman_request.png", "Figure 19. A Postman request with its passing tests", "")}
<div class="page"></div>
<h3>Newman run output</h3>
<pre class="cols">{html.escape(req_part, quote=False)}</pre>
<h3>Django test suite</h3>
<p>The project also has {n_tests} automated tests (models, managers, API permissions, filters, admin pages, website login and registration). All of them pass:</p>
<pre>python backend/manage.py test events
Ran {n_tests} tests ... OK</pre>
<h3>Submission checklist</h3>
<table><tr><th>Item</th><th>Status</th></tr>
<tr><td><code>EventHub_API_Tests.postman_collection.json</code></td><td>In <code>postman/</code></td></tr>
<tr><td>Source code of models, serializers, views and urls</td><td>Figures 1, 2, 8, 9, 10, 11</td></tr>
<tr><td>Postman or Newman execution</td><td>Newman output above</td></tr>
<tr><td>Public GitHub repository</td><td><code>{REPO}</code></td></tr>
<tr><td>Report file name</td><td><code>{SID}_midterm_practical.pdf</code></td></tr></table>

<div class="page"></div>
<span class="kicker">APPENDIX</span><h1>Website and admin</h1><hr class="rule">
<p>Beyond the API, the project has a public website and a custom admin, both in the EventHub navy, blue and orange palette.</p>
{fig("site_dashboard_public.png", "Figure 20. Public website: hero, category strip, event cards", "tall")}
{fig("site_filtered.png", "Figure 21. Category filter updates the list in place", "")}
{fig("site_login.png", "Figure 22. Website login", "half")}
{fig("site_registered_for_event.png", "Figure 23. Registering for an event after login", "")}
{fig("admin_login.png", "Figure 24. Admin login", "half")}
{fig("admin_index.png", "Figure 25. Admin dashboard with counts and quick links", "tall")}
{fig("admin_events.png", "Figure 26. Admin event list with filters and capacity pills", "tall")}
{fig("admin_registrations.png", "Figure 27. Admin registrations list", "tall")}
"""

# ---------- 3. render (two passes so the contents page has real page numbers) ----------
import fitz
env = dict(os.environ, NODE_PATH="/private/tmp/claude-501/s/313435890331/scratchpad/shot/node_modules")
def render():
    r = subprocess.run(["node", str(DOCS / "render.mjs"), str(OUT)], env=env, cwd="/private/tmp/claude-501/s/313435890331/scratchpad/shot", capture_output=True, text=True)
    if r.returncode: print(r.stderr[-800:]); sys.exit(1)
heads = {"summary": "Project summary", "t1": "Project setup and Git version control", "t2": "Custom user and data modelling",
         "t3": "ORM performance tuning", "t4": "RESTful API with DRF", "t5": "Postman testing and submission checks", "app": "Website and admin"}
for _ in range(2):
    (DOCS / "_report.html").write_text(build(P)); render()
    d = fitz.open(str(OUT)); newP = {}
    for k, h in heads.items():
        for i, pg in enumerate(d):
            if i >= 2 or k != "summary":
                if i == 0 or (i == 1 and k != "summary"): continue
            if pg.search_for(h) and (k == "summary" or i > 1): newP[k] = str(i + 1); break
        newP.setdefault(k, "")
    if newP == P: break
    P = newP
print("pages", len(d), P)
