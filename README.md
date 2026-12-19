# EventHub

Django 5.2 + Django REST Framework event platform for the DTI412 midterm practical.
Organisers publish events, attendees register, and everything is available through a REST API,
a public website and a custom admin.

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
python backend/manage.py migrate
python backend/manage.py seed_data      # 10 categories, 13 events, demo users
python backend/manage.py runserver
```

| URL | What |
| --- | --- |
| `/` | public website (browse, filter, log in, register for events) |
| `/api/` | REST API root |
| `/admin/` | admin site |

Demo accounts and their shared test password are defined in
`backend/events/management/commands/seed_data.py` (local test data only).
Create your own admin with `python backend/manage.py createsuperuser`.

## What is where

| Task | Code |
| --- | --- |
| Custom email user | `backend/users/models.py` |
| Models | `backend/events/models.py` |
| N+1 fix, Q and F queries | `backend/events/managers.py`, `python backend/manage.py demo_queries` |
| API | `backend/events/serializers.py`, `views.py`, `urls.py`, `filters.py` |
| Postman collection | `postman/EventHub_API_Tests.postman_collection.json` |
| Report | `docs/240702402649_midterm_practical.pdf` |

## Tests

```bash
python backend/manage.py test events          # 46 Django tests
npx newman run postman/EventHub_API_Tests.postman_collection.json   # server must be running
```

Newman result: 27 requests, 41 assertions, 0 failures.
