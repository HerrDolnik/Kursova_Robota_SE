from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Назва категорії")
    description = models.TextField(blank=True, verbose_name="Опис")
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='subcategories', verbose_name="Батьківська категорія")

    class Meta:
        verbose_name = "Категорія"
        verbose_name_plural = "Категорії"

    def __str__(self):
        return self.name

class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Тег")

    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"

    def __str__(self):
        return self.name

class Article(models.Model):
    title = models.CharField(max_length=255, verbose_name="Заголовок")
    content = models.TextField(verbose_name="Вміст статті")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата створення")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='articles', verbose_name="Автор")
    categories = models.ManyToManyField(Category, related_name='articles', blank=True, verbose_name="Категорії")
    tags = models.ManyToManyField(Tag, blank=True, related_name='articles', verbose_name="Теги")
    image = models.ImageField(upload_to='articles_images/', blank=True, null=True, verbose_name="Зображення")
    audio = models.FileField(upload_to='audio/', blank=True, null=True, verbose_name="Аудіофайл")
    audio_title = models.CharField(max_length=255, blank=True, null=True, verbose_name="Назва аудіозапису")

    class Meta:
        verbose_name = "Стаття"
        verbose_name_plural = "Статті"

    def __str__(self):
        return self.title

class Bookmark(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookmarks')
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='bookmarked_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'article')
        verbose_name = "Закладка"
        verbose_name_plural = "Закладки"

class History(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='view_history')
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='viewed_history')
    viewed_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'article')
        verbose_name = "Історія перегляду"
        verbose_name_plural = "Історія переглядів"