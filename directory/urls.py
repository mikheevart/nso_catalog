from django.urls import path
from jobs.views import vacancy_list
from . import views

app_name = "directory"

urlpatterns = [
    path("", views.catalog_index, name="index"),
    path("add/", views.add_organization, name="add"),
    path("org/<slug:slug>/", views.organization_detail, name="detail"),
    path("rubrika/<slug:cat_slug>/", views.catalog_index, name="by_category"),
    path("<slug:city_slug>/rabota/", vacancy_list, name="city_jobs"),
    path("<slug:city_slug>/", views.catalog_index, name="by_city"),
    path("<slug:city_slug>/<slug:cat_slug>/", views.catalog_index, name="by_city_category"),
]
