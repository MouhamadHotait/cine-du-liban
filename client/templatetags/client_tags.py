from django import template

from core.models import Poll, Vote
from core.otp import get_verified_client

register = template.Library()


@register.inclusion_tag("client/_polls.html", takes_context=True)
def open_polls(context):
    """Shows every open poll (FRC16). Use it on any client page: {% load client_tags %}{% open_polls %}"""
    request = context["request"]
    client = get_verified_client(request)
    voted = set()
    if client:
        voted = set(Vote.objects.filter(client=client).values_list("option__poll_id", flat=True))
    polls = Poll.objects.filter(status="OPEN").prefetch_related("options__film").order_by("-id")
    return {
        "request": request,
        "lang": context.get("lang", "en"),
        "csrf_token": context.get("csrf_token"),
        "polls": [{"poll": p, "voted": p.id in voted} for p in polls],
    }