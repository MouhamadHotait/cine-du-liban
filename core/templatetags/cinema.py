from django import template

from core.i18n import TEXT, translate

register = template.Library()


@register.simple_tag(takes_context=True)
def t(context, key):
    """Interface text: {% t "nav_films" %}"""
    return translate(key, context.get("lang", "en"))


@register.simple_tag(takes_context=True)
def local(context, obj, field):
    """Translated database field: {% local film "title" %} -> title_arabic / title_french"""
    lang = context.get("lang", "en")
    suffix = {"ar": "_arabic", "fr": "_french"}.get(lang)
    if suffix:
        value = getattr(obj, field + suffix, "")
        if value:
            return value
    return getattr(obj, field)


@register.simple_tag(takes_context=True)
def genre(context, value):
    """Translated film genre: {% genre film.genre %}"""
    key = "genre_" + (value or "").strip().lower()
    if key in TEXT:
        return translate(key, context.get("lang", "en"))
    return value
