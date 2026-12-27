from django.urls import path
from . import views

app_name = "jobs"

urlpatterns = [
    path("", views.vacancy_list, name="list"),
    path("add/", views.add_vacancy, name="add"),
    path("city/<slug:city_slug>/", views.vacancy_list, name="by_city"),
    path("<slug:slug>/", views.vacancy_detail, name="detail"),
]
