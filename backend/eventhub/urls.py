"""URL routes for EventHub: website pages, admin, REST API and DRF login."""
from django.contrib import admin
from django.urls import include, path

from events import web as events_web
from users import web as users_web

urlpatterns = [
    path('', events_web.dashboard, name='dashboard'),
    path('events/<int:pk>/register/', events_web.register_for_event, name='web-register-event'),
    path('auth/login/', users_web.login_page, name='login'),
    path('auth/register/', users_web.register_page, name='register'),
    path('auth/logout/', users_web.logout_page, name='logout'),
    path('admin/', admin.site.urls),
    path('api/auth/', include('users.urls')),
    path('api/', include('events.urls')),
    path('api-auth/', include('rest_framework.urls')),
]

