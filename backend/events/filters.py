import django_filters

from .models import Event


class EventFilter(django_filters.FilterSet):
    category = django_filters.CharFilter(field_name="category__slug")
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
    starts_after = django_filters.IsoDateTimeFilter(field_name="start_date", lookup_expr="gte")

    class Meta:
        model = Event
        fields = ["category", "min_price", "max_price", "starts_after", "is_active", "location"]
