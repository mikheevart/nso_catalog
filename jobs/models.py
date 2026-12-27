from django.db import models
from directory.models import Organization, Settlement

class Vacancy(models.Model):
    EMPLOYMENT_CHOICES = [
        ("full", "Постоянная работа"),
        ("part", "Подработка / частичная занятость"),
        ("shift", "Сменный график"),
        ("watch", "Вахта"),
        ("one_time", "Разовая задача / на день"),
    ]

    title = models.CharField("Должность / заголовок", max_length=255, db_index=True)
    slug = models.SlugField("URL-идентификатор", max_length=255, unique=True)

    # Привязка к городу/району и организации из каталога
    settlement = models.ForeignKey(
        Settlement,
        on_delete=models.PROTECT,
        related_name="vacancies",
        verbose_name="Населенный пункт",
    )
    organization = models.ForeignKey(
        Organization,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="vacancies",
        verbose_name="Организация из каталога",
        help_text="Если выбрать предприятие, вакансия появится в его карточке, а на странице вакансии отобразится карта.",
    )
    employer_name = models.CharField(
        "Название работодателя (если нет в каталоге)",
        max_length=255,
        blank=True,
    )

    employment_type = models.CharField(
        "Формат занятости",
        max_length=20,
        choices=EMPLOYMENT_CHOICES,
        default="full",
    )
    salary_from = models.PositiveIntegerField("Зарплата от (руб.)", null=True, blank=True)
    salary_to = models.PositiveIntegerField("Зарплата до (руб.)", null=True, blank=True)
    salary_comment = models.CharField("Комментарий к оплате", max_length=120, blank=True, help_text="Например: за смену, на руки, после вычета налогов")

    description = models.TextField("Обязанности и требования")
    schedule = models.CharField("График работы", max_length=150, blank=True)
    address = models.CharField("Адрес места работы", max_length=300, blank=True)
    phone = models.CharField("Контактный телефон", max_length=100, blank=True)
    contact_person = models.CharField("Контактное лицо", max_length=150, blank=True)

    # Технические поля для парсера «Работа России»
    external_id = models.CharField("ID в источнике", max_length=120, unique=True, null=True, blank=True)
    source_url = models.URLField("Ссылка на оригинал", blank=True)
    source = models.CharField("Источник", max_length=50, default="manual")
    is_published = models.BooleanField("Опубликовано", default=False)
    is_vip = models.BooleanField("VIP-вакансия / Срочно", default=False)
    vip_until = models.DateField("VIP активен до", null=True, blank=True)
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        verbose_name = "Вакансия"
        verbose_name_plural = "Вакансии и подработка"
        ordering = ["-is_vip", "-created_at"]

    def __str__(self):
        company = self.organization.name if self.organization else (self.employer_name or "Частное лицо")
        return f"{self.title} ({company} — {self.settlement.name})"

    @property
    def display_employer(self):
        return self.organization.name if self.organization else (self.employer_name or "Работодатель не указан")

    @property
    def display_salary(self):
        if self.salary_from and self.salary_to and self.salary_from != self.salary_to:
            return f"от {self.salary_from:,} до {self.salary_to:,} ₽".replace(",", " ")
        if self.salary_from:
            return f"от {self.salary_from:,} ₽".replace(",", " ")
        if self.salary_to:
            return f"до {self.salary_to:,} ₽".replace(",", " ")
        return "По договоренности"
