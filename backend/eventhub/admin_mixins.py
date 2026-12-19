class ListHeadMixin:
    """Gives a changelist a title, a one-line subtitle and a row of stat cards."""

    eh_title = None
    eh_sub = ""

    def eh_stats(self, request):
        return []

    def changelist_view(self, request, extra_context=None):
        extra = {}
        if self.eh_title:
            extra = {"title": self.eh_title, "eh_sub": self.eh_sub, "eh_stats": self.eh_stats(request)}
        return super().changelist_view(request, {**extra, **(extra_context or {})})
