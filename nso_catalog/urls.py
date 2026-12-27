from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.http import HttpResponse
from django.urls import include, path
from pages.views import page_detail
from parser.views import osm_parser_view
from .sitemaps import (
    CategorySitemap,
    OrganizationSitemap,
    PageSitemap,
    SettlementSitemap,
    StaticViewSitemap,
    VacancySitemap,
)

sitemaps = {
    "static": StaticViewSitemap,
    "settlements": SettlementSitemap,
    "categories": CategorySitemap,
    "organizations": OrganizationSitemap,
    "vacancies": VacancySitemap,
    "pages": PageSitemap,
}

def robots_txt(request):
    sitemap_url = request.build_absolute_uri("/sitemap.xml")
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        "Disallow: /add/",
        "Disallow: /rabota/add/",
        "Disallow: /*?q=",
        "Disallow: /*?page=",
        f"Sitemap: {sitemap_url}",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")

urlpatterns = [
    path("admin/osm-parser/", osm_parser_view, name="admin_osm_parser"),
    path("admin/", admin.site.urls),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="django.contrib.sitemaps.views.sitemap"),
    path("robots.txt", robots_txt, name="robots_txt"),
    path("rabota/", include("jobs.urls")),
    path("p/<slug:slug>/", page_detail, name="page_detail"),
    path("", include("directory.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
