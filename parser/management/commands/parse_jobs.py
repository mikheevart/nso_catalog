from django.core.management.base import BaseCommand, CommandError
from parser.services.trudvsem_parser import fetch_trudvsem_vacancies

class Command(BaseCommand):
    help = "Загрузка вакансий Новосибирской области из CSV-дампа Работа России"

    def add_arguments(self, parser):
        parser.add_argument("--city", type=str, default="", help="Фильтр по городу или району (например: Черепанов)")
        parser.add_argument("--file", type=str, default="", help="Путь к скачанному локально файлу vacancy_7.csv")
        parser.add_argument("--publish", action="store_true", help="Сразу опубликовать загруженные вакансии")

    def handle(self, *args, **options):
        city = options["city"]
        file_path = options["file"]
        publish = options["publish"]

        label = city if city else "вся Новосибирская область"
        self.stdout.write(f"Обрабатываю вакансии ({label})...")

        try:
            stats = fetch_trudvsem_vacancies(city_filter=city, file_path=file_path, auto_publish=publish)
        except Exception as e:
            raise CommandError(f"Ошибка загрузки вакансий: {e}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Готово! Просмотрено строк: {stats['scanned']} | Создано: {stats['created']} | Обновлено: {stats['updated']}"
            )
        )
