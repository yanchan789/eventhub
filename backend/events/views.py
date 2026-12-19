from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .filters import EventFilter
from .models import Category, Event
from .services import register_user
from .serializers import CategorySerializer, EventSerializer


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class EventViewSet(viewsets.ModelViewSet):
    """Full CRUD for events.

    GET    /api/events/          list (filter, search, order)
    POST   /api/events/          create       -> 201
    GET    /api/events/{id}/     retrieve     -> 200 / 404
    PUT    /api/events/{id}/     update       -> 200 / 400
    PATCH  /api/events/{id}/     partial update -> 200
    DELETE /api/events/{id}/     delete       -> 204
    """

    serializer_class = EventSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = EventFilter
    search_fields = ["title", "description", "location"]
    ordering_fields = ["price", "start_date", "title"]

    def get_queryset(self):
        # Optimised: JSON for category/organizer needs no extra query per event
        return Event.objects.with_details()

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)

    @action(detail=False, methods=["get"], url_path="cheap-or-webdev")
    def cheap_or_webdev(self, request):
        """Price < 50 OR category slug is 'webdev' (Q objects)."""
        qs = self.get_queryset().cheap_or_webdev()
        return Response(self.get_serializer(qs, many=True).data)

    @action(detail=False, methods=["get"], url_path="over-capacity")
    def over_capacity(self, request):
        """Registered attendees exceed max_capacity (F expression)."""
        qs = self.get_queryset().over_capacity()
        return Response(self.get_serializer(qs, many=True).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def register(self, request, pk=None):
        """Register the logged-in user as an attendee."""
        event = self.get_object()
        ok, message = register_user(event, request.user)
        code = status.HTTP_201_CREATED if ok else status.HTTP_400_BAD_REQUEST
        return Response({"detail": message}, status=code)
