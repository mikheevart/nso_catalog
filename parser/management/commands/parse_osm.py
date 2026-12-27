from django.core.management.base import BaseCommand, CommandError
from parser.services.osm_parser import fetch_osm_organizations

class Command(BaseCommand):
    help = "Парсинг организаций Новосибирской области из OpenStreetMap по городу или району"

    def add_arguments(self, parser):
        parser.add_argument("--city", type=str, default="", help="Город или поселок НСО (например: Черепаново)")
        parser.add_argument("--district", type=str, default="", help="Район НСО целиком (например: Черепановский район)")
        parser.add_argument("--tag", type=str, default="shop", help="OSM-тег (shop, amenity=cafe, amenity=pharmacy и др.)")
        parser.add_argument("--publish", action="store_true", help="Сразу опубликовать карточки")

    def handle(self, *args, **options):
        city = options["city"].strip()
        district = options["district"].strip()
        tag = options["tag"].strip()
        publish = options["publish"]

        if not city and not district:
            raise CommandError("Укажите хотя бы один параметр: --city или --district")

        target_label = district if district else f"г. {city}"
        self.stdout.write(f"Запрашиваю данные из OSM для [{target_label}] по тегу [{tag}]...")

        try:
            stats = fetch_osm_organizations(
                city_name=city,
                district_name=district,
                tag_filter=tag,
                auto_publish=publish,
            )
        except Exception as e:
            raise CommandError(f"Ошибка Overpass API: {e}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Готово! Найдено в OSM: {stats['found']} | Создано: {stats['created']} | Обновлено: {stats['updated']}"
            )
        )
