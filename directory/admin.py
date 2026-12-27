from datetime import timedelta
from django.contrib import admin
from django.db import models
from django.utils import timezone
from jobs.models import Vacancy
from uikit_admin.widgets import UIkitRichTextWidget
from .models import Category, Organization, OrganizationImage, Settlement

class OrganizationImageInline(admin.TabularInline):
    model = OrganizationImage
    extra = 1
    fields = ("image", "caption", "order")

class OrganizationVacancyInline(admin.TabularInline):
    model = Vacancy
    extra = 0
    fields = ("title", "employment_type", "salary_from", "salary_to", "is_published")
    show_change_link = True

@admin.register(Settlement)
class SettlementAdmin(admin.ModelAdmin):
    list_display = ("name", "district", "slug")
    search_fields = ("name", "district")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent", "slug")
    list_filter = ("parent",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "settlement", "phone", "is_vip", "vip_until", "is_published", "updated_at")
    list_filter = ("is_vip", "is_published", "source", "settlement", "categories")
    search_fields = ("name", "address", "phone", "external_id")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")
    actions = ["make_published", "make_unpublished", "make_vip_30_days"]
    inlines = [OrganizationImageInline, OrganizationVacancyInline]
    formfield_overrides = {
        models.TextField: {"widget": UIkitRichTextWidget},
    }

    fieldsets = (
        ("Основная информация", {
            "fields": ("name", "slug", "settlement", "categories", "description")
        }),
        ("Контакты и адрес", {
            "fields": ("address", "phone", "website", "work_hours", ("lat", "lon"))
        }),
        ("Модерация и VIP-размещение", {
            "fields": ("is_published", "is_vip", "vip_until", "source", "external_id", "created_at", "updated_at")
        }),
    )

    @admin.action(description="Опубликовать выбранные организации")
    def make_published(self, request, queryset):
        queryset.update(is_published=True)

    @admin.action(description="Снять с публикации")
    def make_unpublished(self, request, queryset):
        queryset.update(is_published=False)

    @admin.action(description="Включить VIP на 30 дней")
    def make_vip_30_days(self, request, queryset):
        queryset.update(
            is_vip=True,
            is_published=True,
            vip_until=timezone.localdate() + timedelta(days=30),
        )
