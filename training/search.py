"""Owner-scoped incident search using the Django ORM (no raw SQL)."""
from incidents.models import Incident


def search_incidents(user_id, query):
    queryset = (
        Incident.objects
        .filter(created_by_id=user_id, title__icontains=query)
        .order_by("-created_at")[:20]
    )
    return list(queryset.values("id", "title", "description"))