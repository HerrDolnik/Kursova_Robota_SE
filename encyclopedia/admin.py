from django.contrib import admin
from .models import Category, Tag, Article, Bookmark, History

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'get_categories', 'created_at')
    search_fields = ('title', 'content')
    list_filter = ('categories', 'created_at') 

    def get_categories(self, obj):
        return ", ".join([cat.name for cat in obj.categories.all()])
    get_categories.short_description = 'Категорії'

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent')
    search_fields = ('name',)

admin.site.register(Tag)
admin.site.register(Bookmark)
admin.site.register(History)