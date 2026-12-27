from django.contrib import admin
from django.db import models
from uikit_admin.widgets import UIkitRichTextWidget
from .models import Page

@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "show_in_header", "show_in_footer", "order", "is_published")
    list_editable = ("show_in_header", "show_in_footer", "order", "is_published")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "content")
    formfield_overrides = {
        models.TextField: {"widget": UIkitRichTextWidget},
    }
