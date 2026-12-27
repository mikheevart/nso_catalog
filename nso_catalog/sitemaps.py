from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from directory.models import Category, Organization, Settlement
from jobs.models import Vacancy
from pages.models import Page

class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = "daily"

    def items(self):
        return ["directory:index", "jobs:list"]

    def location(self, item):
        return reverse(item)

class SettlementSitemap(Sitemap):
    priority = 0.8
    changefreq = "weekly"

    def items(self):
        return Settlement.objects.filter(organizations__is_published=True).distinct()

    def location(self, obj):
        return reverse("directory:by_city", args=[obj.slug])

class CategorySitemap(Sitemap):
    priority = 0.7
    changefreq = "weekly"

    def items(self):
        return Category.objects.filter(organizations__is_published=True).distinct()

    def location(self, obj):
        return reverse("directory:by_category", args=[obj.slug])

class OrganizationSitemap(Sitemap):
    priority = 0.9
    changefreq = "weekly"

    def items(self):
        return Organization.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse("directory:detail", args=[obj.slug])

class VacancySitemap(Sitemap):
    priority = 0.8
    changefreq = "daily"

    def items(self):
        return Vacancy.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse("jobs:detail", args=[obj.slug])

class PageSitemap(Sitemap):
    priority = 0.5
    changefreq = "monthly"

    def items(self):
        return Page.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse("page_detail", args=[obj.slug])
