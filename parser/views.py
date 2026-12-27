from django.contrib import admin, messages
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import redirect, render
from parser.services.osm_parser import TAG_MAPPING, fetch_osm_organizations

POPULAR_NSO_CITIES = [
    "Новосибирск", "Бердск", "Искитим", "Куйбышев", "Черепаново",
    "Барабинск", "Карасук", "Обь", "Татарск", "Тогучин",
    "Болотное", "Купино", "Маслянино", "Сузун", "Ордынское", "Колывань",
]

NSO_DISTRICTS = [
    "Черепановский район", "Искитимский район", "Новосибирский район",
    "Тогучинский район", "Сузунский район", "Маслянинский район",
    "Ордынский район", "Коченевский район", "Колыванский район",
    "Мошковский район", "Болотнинский район", "Куйбышевский район",
    "Барабинский район", "Карасукский район", "Татарский район",
]

@staff_member_required
def osm_parser_view(request):
    if request.method == "POST":
        mode = request.POST.get("mode", "city")
        city = request.POST.get("city", "").strip() if mode == "city" else ""
        district = request.POST.get("district", "").strip() if mode == "district" else ""
        tag = request.POST.get("tag", "shop").strip()
        custom_tag = request.POST.get("custom_tag", "").strip()
        auto_publish = bool(request.POST.get("auto_publish"))

        active_tag = custom_tag if custom_tag else tag

        if not city and not district:
            messages.error(request, "Укажите город или выберите район Новосибирской области.")
            return redirect("admin_osm_parser")

        try:
            stats = fetch_osm_organizations(
                city_name=city,
                district_name=district,
                tag_filter=active_tag,
                auto_publish=auto_publish,
            )
            target = district or city
            messages.success(
                request,
                f"Парсинг завершен ({target}, {active_tag}): найдено {stats['found']}, "
                f"создано {stats['created']}, обновлено {stats['updated']}.",
            )
            return redirect("/admin/directory/organization/")
        except Exception as e:
            messages.error(request, f"Ошибка при запросе к OpenStreetMap: {e}")

    context = {
        **admin.site.each_context(request),
        "title": "Парсинг организаций НСО (OpenStreetMap)",
        "tag_choices": TAG_MAPPING,
        "popular_cities": POPULAR_NSO_CITIES,
        "nso_districts": NSO_DISTRICTS,
    }
    return render(request, "admin/parser_form.html", context)
