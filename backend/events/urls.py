from rest_framework.reverse import reverse
from rest_framework.routers import APIRootView, DefaultRouter

from users.views import UserViewSet

from .views import CategoryViewSet, EventViewSet


class EventHubRoot(APIRootView):
    """EventHub REST API: every endpoint in one place.

    Public (no token):
      GET    /api/events/                    list events (filter, search, order)
      GET    /api/events/{id}/               one event
      GET    /api/events/cheap-or-webdev/    Q query: price < 50 OR webdev
      GET    /api/events/over-capacity/      F query: registered > max_capacity
      GET    /api/categories/                list categories
      POST   /api/auth/register/             create an account
      POST   /api/auth/login/                email + password, returns a token

    Needs the header  Authorization: Token <token>
      POST   /api/events/                    create event (organizer = you)
      PUT    /api/events/{id}/               replace event
      PATCH  /api/events/{id}/               partial update
      DELETE /api/events/{id}/               delete event (204)
      POST   /api/events/{id}/register/      register yourself as attendee

    Admin only:
      GET    /api/users/                     list users
      GET    /api/users/{id}/                one user
    """

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        detail = lambda name: reverse(name, kwargs={"pk": 0}, request=request).replace("/0/", "/{id}/")
        response.data.update({
            "events_detail": detail("event-detail"),
            "events_register": detail("event-register"),
            "events_cheap_or_webdev": reverse("event-cheap-or-webdev", request=request),
            "events_over_capacity": reverse("event-over-capacity", request=request),
            "users_detail": detail("user-detail"),
            "auth_register": reverse("api-register", request=request),
            "auth_login": reverse("api-login", request=request),
            "browsable_api_login": request.build_absolute_uri("/api-auth/login/"),
            "admin_site": request.build_absolute_uri("/admin/"),
            "website": request.build_absolute_uri("/"),
        })
        return response


router = DefaultRouter()
router.APIRootView = EventHubRoot
router.register("events", EventViewSet, basename="event")
router.register("categories", CategoryViewSet, basename="category")
router.register("users", UserViewSet, basename="user")

urlpatterns = router.urls
