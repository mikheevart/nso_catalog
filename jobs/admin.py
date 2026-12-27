from django.contrib import admin
from .models import Vacancy

@admin.register(Vacancy)
class VacancyAdmin(admin.ModelAdmin):
    list_display = ("title", "display_employer", "settlement", "employment_type", "display_salary","is_vip", "vip_until", "source", "is_published")
    list_filter = ("is_published", "employment_type", "source", "settlement")
    search_fields = ("title", "employer_name", "organization__name", "description", "phone")
    prepopulated_fields = {"slug": ("title",)}
    autocomplete_fields = ("organization",)
    actions = ["publish_vacancies", "unpublish_vacancies","make_vip_30_days"]

    @admin.action(description="Опубликовать выбранные вакансии")
    def publish_vacancies(self, request, queryset):
        queryset.update(is_published=True)

    @admin.action(description="Снять с публикации")
    def unpublish_vacancies(self, request, queryset):
        queryset.update(is_published=False)
        
    @admin.action(description="Включить VIP на 30 дней")
    def make_vip_30_days(self, request, queryset):
        from datetime import timedelta
        from django.utils import timezone
        queryset.update(is_vip=True, is_published=True, vip_until=timezone.localdate() + timedelta(days=30))

