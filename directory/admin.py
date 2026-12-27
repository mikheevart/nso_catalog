from django.contrib import admin
from .models import Category, Organization, Settlement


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
    list_display = ("name", "settlement", "address", "phone", "source", "is_published", "updated_at")
    list_filter = ("is_published", "source", "settlement", "categories")
    search_fields = ("name", "address", "phone", "external_id")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")
    actions = ["make_published", "make_unpublished"]

    fieldsets = (
        ("Основная информация", {
            "fields": ("name", "slug", "settlement", "categories", "description")
        }),
        ("Контакты и адрес", {
            "fields": ("address", "phone", "website", "work_hours", ("lat", "lon"))
        }),
        ("Модерация и парсинг", {
            "fields": ("is_published", "source", "external_id", "created_at", "updated_at")
        }),
    )

    @admin.action(description="Опубликовать выбранные организации")
    def make_published(self, request, queryset):
        queryset.update(is_published=True)

    @admin.action(description="Снять с публикации")
    def make_unpublished(self, request, queryset):
        queryset.update(is_published=False)
