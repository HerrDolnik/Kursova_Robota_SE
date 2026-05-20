from django.urls import path
from django.contrib.auth import views as auth_views
from django.conf import settings             # ДОДАТИ ЦЕЙ РЯДОК
from django.conf.urls.static import static   # ДОДАТИ ЦЕЙ РЯДОК
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('articles/', views.article_list, name='articles'),
    path('categories/', views.categories_view, name='categories'),
    path('search/', views.search_view, name='search'),

    path('article/<int:pk>/', views.article_detail, name='article_detail'),
    path('article/create/', views.article_create, name='article_create'),
    path('article/<int:pk>/edit/', views.article_edit, name='article_edit'),

    path('profile/', views.profile_view, name='profile'),
    path('bookmarks/', views.bookmarks_page, name='bookmarks'),
    path('bookmarks/add/<int:article_id>/', views.ajax_add_bookmark, name='add_bookmark'),
    path('bookmarks/remove/<int:article_id>/', views.ajax_remove_bookmark, name='remove_bookmark'),

    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('register/', views.register_view, name='register'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)