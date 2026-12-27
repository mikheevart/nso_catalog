from django.db import models


class Settlement(models.Model):
    """Населенные пункты НСО (Новосибирск, Бердск, Черепаново, р.п. Линево и т.д.)"""
    name = models.CharField("Название", max_length=120)
    slug = models.SlugField("URL-идентификатор", max_length=140, unique=True)
    district = models.CharField(
        "Район области",
        max_length=120,
        blank=True,
        help_text="Например: Черепановский район, Искитимский район (оставьте пустым для областного центра)",
    )

    class Meta:
        verbose_name = "Населенный пункт"
        verbose_name_plural = "Населенные пункты"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.district})" if self.district else self.name


class Category(models.Model):
    """Рубрики организаций (Автосервисы, Кафе, Стройматериалы и т.д.)"""
    name = models.CharField("Название рубрики", max_length=150)
    slug = models.SlugField("URL-идентификатор", max_length=160, unique=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
        verbose_name="Родительская рубрика",
    )

    class Meta:
        verbose_name = "Рубрика"
        verbose_name_plural = "Рубрики"
        ordering = ["name"]

    def __str__(self):
        return f"{self.parent.name} → {self.name}" if self.parent else self.name


class Organization(models.Model):
    """Карточка организации"""
    name = models.CharField("Название организации", max_length=255, db_index=True)
    slug = models.SlugField("URL-идентификатор", max_length=255, unique=True)
    settlement = models.ForeignKey(
        Settlement,
        on_delete=models.PROTECT,
        related_name="organizations",
        verbose_name="Населенный пункт",
    )
    categories = models.ManyToManyField(
        Category,
        related_name="organizations",
        blank=True,
        verbose_name="Рубрики",
    )

    address = models.CharField("Адрес", max_length=300, blank=True)
    phone = models.CharField("Телефон", max_length=100, blank=True)
    website = models.URLField("Сайт", blank=True)
    work_hours = models.CharField("Режим работы", max_length=255, blank=True)
    description = models.TextField("Описание", blank=True)

    # Координаты для карты
    lat = models.DecimalField("Широта", max_digits=9, decimal_places=6, null=True, blank=True)
    lon = models.DecimalField("Долгота", max_digits=9, decimal_places=6, null=True, blank=True)

    # Поля для парсера и модерации
    external_id = models.CharField("ID в источнике", max_length=100, unique=True, null=True, blank=True)
    source = models.CharField("Источник данных", max_length=50, default="manual")
    is_published = models.BooleanField("Опубликовано", default=False)
    is_vip = models.BooleanField("VIP-размещение (в топе)", default=False)
    vip_until = models.DateField("VIP активен до", null=True, blank=True, help_text="Если пусто, VIP действует бессрочно")

    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        verbose_name = "Организация"
        verbose_name_plural = "Организации"
        ordering = ["-is_vip", "-updated_at"]

    def __str__(self):
        return f"{self.name} — {self.settlement.name}"
        
        
class OrganizationImage(models.Model):
    """Фотографии для галереи в карточке организации"""
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="images",
        verbose_name="Организация",
    )
    image = models.ImageField("Фотография", upload_to="organizations/%Y/%m/")
    caption = models.CharField("Подпись к фото", max_length=200, blank=True)
    order = models.PositiveIntegerField("Порядок", default=0)
    uploaded_at = models.DateTimeField("Загружено", auto_now_add=True)

    class Meta:
        verbose_name = "Фотография"
        verbose_name_plural = "Фотогалерея организации"
        ordering = ["order", "id"]

    def __str__(self):
        return self.caption or f"Фото #{self.id} ({self.organization.name})"
