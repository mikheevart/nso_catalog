from django.urls import path
from . import views

app_name = "directory"

urlpatterns = [
    path("", views.catalog_index, name="index"),
    path("org/<slug:slug>/", views.organization_detail, name="detail"),
    path("rubrika/<slug:cat_slug>/", views.catalog_index, name="by_category"),
    path("<slug:city_slug>/", views.catalog_index, name="by_city"),
    path("<slug:city_slug>/<slug:cat_slug>/", views.catalog_index, name="by_city_category"),
]
