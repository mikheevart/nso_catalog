from django.db import models

class Page(models.Model):
    """Информационные страницы портала (О проекте, Размещение рекламы, Правила и т.д.)"""
    title = models.CharField("Заголовок", max_length=200)
    slug = models.SlugField("URL-адрес (slug)", max_length=200, unique=True)
    content = models.TextField("Текст страницы (поддерживается HTML)")
    show_in_header = models.BooleanField("Показывать в верхнем меню", default=False)
    show_in_footer = models.BooleanField("Показывать в подвале (футере)", default=True)
    order = models.PositiveIntegerField("Порядок сортировки", default=0)
    is_published = models.BooleanField("Опубликовано", default=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        verbose_name = "Страница"
        verbose_name_plural = "Информационные страницы"
        ordering = ["order", "title"]

    def __str__(self):
        return self.title
