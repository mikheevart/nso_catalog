import requests
from django.utils.text import slugify
from directory.models import Category, Organization, Settlement

OVERPASS_URL = "https://overpass-api.de" + "/api/interpreter"

TAG_MAPPING = {
    "man_made=works": ("Заводы и фабрики", "factories"),
    "industrial": ("Промышленные предприятия и базы", "industrial"),
    "craft": ("Производственные мастерские и цеха", "craft"),
    "office=company": ("Компании и офисы предприятий", "companies"),
    "shop": ("Магазины и торговля", "shop"),
    "amenity=cafe": ("Кафе и общепит", "cafe"),
    "amenity=restaurant": ("Рестораны", "restaurant"),
    "amenity=pharmacy": ("Аптеки", "pharmacy"),
    "amenity=bank": ("Банки", "bank"),
    "amenity=hospital": ("Больницы и поликлиники", "hospital"),
    "amenity=school": ("Школы", "school"),
    "amenity=kindergarten": ("Детские сады", "kindergarten"),
    "amenity=fuel": ("АЗС", "fuel"),
    "shop=car_repair": ("Автосервисы и СТО", "car-repair"),
}


def translit_slug(text: str, suffix: str = "") -> str:
    translit_map = {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo",
        "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
        "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
        "ф": "f", "х": "h", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sch",
        "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
    }
    lowered = text.lower()
    converted = "".join(translit_map.get(ch, ch) for ch in lowered)
    base = slugify(converted)[:220] or "org"
    return f"{base}-{suffix}" if suffix else base

def fetch_osm_organizations(
    city_name: str = "",
    district_name: str = "",
    tag_filter: str = "shop",
    auto_publish: bool = False,
) -> dict:
    """
    Загружает организации из OSM либо по конкретному городу (city_name),
    либо по целому району НСО (district_name, например 'Черепановский район').
    """
    if "=" in tag_filter:
        key, val = tag_filter.split("=", 1)
        osm_filter = f'["{key}"="{val}"]["name"]'
    else:
        osm_filter = f'["{tag_filter}"]["name"]'

    if district_name:
        area_block = f"""
        area["name"="Новосибирская область"]["admin_level"="4"]->.nso;
        area["name"="{district_name}"]["admin_level"="6"](area.nso)->.target_area;
        """
    else:
        area_block = f"""
        area["name"="Новосибирская область"]["admin_level"="4"]->.nso;
        area["name"="{city_name}"](area.nso)->.target_area;
        """

    query = f"""
    [out:json][timeout:45];
    {area_block}
    (
      node{osm_filter}(area.target_area);
      way{osm_filter}(area.target_area);
      relation{osm_filter}(area.target_area);
    );
    out center tags;
    """

    headers = {
        "User-Agent": "NsoCatalogParser/1.0 (contact: admin@nso-catalog.local)"
    }
    response = requests.post(OVERPASS_URL, data={"data": query}, headers=headers, timeout=50)
    response.raise_for_status()
    data = response.json()

    elements = data.get("elements", [])
    if not elements:
        return {"found": 0, "created": 0, "updated": 0}

    cat_name, cat_slug = TAG_MAPPING.get(tag_filter, (f"Раздел ({tag_filter})", translit_slug(tag_filter)))
    category, _ = Category.objects.get_or_create(
        slug=cat_slug,
        defaults={"name": cat_name},
    )

    created_count = 0
    updated_count = 0

    # Запасное название населенного пункта, если в точке района не указан addr:city
    fallback_settlement_name = city_name or f"{district_name} (прочие н.п.)"

    for el in elements:
        tags = el.get("tags", {})
        name = tags.get("name", "").strip()
        if not name:
            continue

        # Определяем населенный пункт: берем addr:city из тегов точки или запасной вариант
        raw_city = (tags.get("addr:city") or tags.get("addr:place") or "").strip()
        settlement_name = raw_city if raw_city else fallback_settlement_name

        settlement, s_created = Settlement.objects.get_or_create(
            name=settlement_name,
            defaults={
                "slug": translit_slug(settlement_name),
                "district": district_name,
            },
        )
        # Если населенный пункт уже был в базе без района, а мы парсим район — дозаполним
        if not s_created and district_name and not settlement.district:
            settlement.district = district_name
            settlement.save(update_fields=["district"])

        osm_id = f"osm_{el['type']}_{el['id']}"

        lat = el.get("lat") or el.get("center", {}).get("lat")
        lon = el.get("lon") or el.get("center", {}).get("lon")

        street = tags.get("addr:street", "")
        house = tags.get("addr:housenumber", "")
        address = ", ".join(part for part in [street, house] if part)

        phone = tags.get("phone") or tags.get("contact:phone") or ""
        website = tags.get("website") or tags.get("contact:website") or ""
        work_hours = tags.get("opening_hours", "")

        defaults = {
            "name": name,
            "settlement": settlement,
            "address": address[:300],
            "phone": phone[:100],
            "website": website[:200],
            "work_hours": work_hours[:255],
            "lat": round(lat, 6) if lat else None,
            "lon": round(lon, 6) if lon else None,
            "source": "osm",
        }

        obj, created = Organization.objects.get_or_create(
            external_id=osm_id,
            defaults={
                **defaults,
                "slug": translit_slug(name, str(el["id"])),
                "is_published": auto_publish,
            },
        )

        if not created:
            for field, value in defaults.items():
                setattr(obj, field, value)
            obj.save()
            updated_count += 1
        else:
            created_count += 1

        obj.categories.add(category)

    return {
        "found": len(elements),
        "created": created_count,
        "updated": updated_count,
    }
