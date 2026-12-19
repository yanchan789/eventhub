from django import template

register = template.Library()


@register.simple_tag
def eh_filters(cl):
    """Turn the changelist filters into plain dropdowns: [{title, options:[{url, label, selected}]}]."""
    out = []
    for spec in cl.filter_specs:
        options = [{"url": c["query_string"], "label": str(c["display"]), "selected": bool(c.get("selected"))}
                   for c in spec.choices(cl)]
        out.append({"title": str(spec.title).capitalize(), "options": options})
    return out
