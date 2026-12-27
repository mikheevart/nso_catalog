from django import template
from django.apps import apps
from django.conf import settings
from django.forms import (
    CheckboxInput,
    ClearableFileInput,
    FileInput,
    RadioSelect,
    Select,
    SelectMultiple,
    Textarea,
)
from django.urls import NoReverseMatch, reverse

register = template.Library()

@register.filter(name="uikit_field")
def uikit_field(field):
    widget = field.field.widget
    existing_classes = widget.attrs.get("class", "")

    if isinstance(widget, CheckboxInput):
        css_class = "uk-checkbox"
    elif isinstance(widget, RadioSelect):
        css_class = "uk-radio"
    elif isinstance(widget, (Select, SelectMultiple)):
        css_class = "uk-select"
    elif isinstance(widget, Textarea):
        css_class = "uk-textarea"
    elif isinstance(widget, (FileInput, ClearableFileInput)):
        css_class = ""
    else:
        css_class = "uk-input"

    if field.errors:
        css_class += " uk-form-danger"

    new_classes = f"{existing_classes} {css_class}".strip()
    return field.as_widget(attrs={"class": new_classes})

@register.simple_tag
def get_uikit_admin_config():
    user_config = getattr(settings, "UIKIT_ADMIN_SETTINGS", {})
    menu_items = []

    for item in user_config.get("CUSTOM_MENU", []):
        url = item.get("url", "")
        if not url and item.get("url_name"):
            try:
                url = reverse(item["url_name"])
            except NoReverseMatch:
                continue
        if url:
            menu_items.append({
                "title": item.get("title", "Раздел"),
                "url": url,
                "icon": item.get("icon", "link"),
                "active_pattern": item.get("active_pattern", url),
            })

    moderation_items = []
    total_moderation = 0

    for badge_cfg in user_config.get("MODERATION_BADGES", []):
        model_label = badge_cfg.get("model", "")
        try:
            model_cls = apps.get_model(model_label)
            count = model_cls.objects.filter(**badge_cfg.get("filter", {})).count()
        except Exception:
            count = 0

        total_moderation += count
        moderation_items.append({
            "title": badge_cfg.get("title", "На модерации"),
            "url": badge_cfg.get("url", "/admin/"),
            "icon": badge_cfg.get("icon", "bell"),
            "count": count,
        })

    return {
        "site_title": user_config.get("SITE_TITLE", "Админ-панель"),
        "custom_menu": menu_items,
        "moderation_items": moderation_items,
        "total_moderation": total_moderation,
    }
