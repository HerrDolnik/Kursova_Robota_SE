from django.test import TestCase
from django.contrib.auth.models import User
from .models import Article, Category, Tag, Bookmark, History

class EncyclopediaTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='test_admin', password='password123')
        self.user2 = User.objects.create_user(username='other_user', password='password123')
        self.category = Category.objects.create(name='Технології')
        self.article = Article.objects.create(
            title='Тестова стаття',
            content='Це текст для перевірки роботи системи.',
            author=self.user
        )
        self.article.categories.add(self.category)

# Модульні тести (моделі)

    def test_article_creation(self):
        """Модульний: стаття створюється з правильними даними"""
        article = Article.objects.get(title='Тестова стаття')
        self.assertEqual(article.author.username, 'test_admin')
        self.assertEqual(article.categories.count(), 1)
        self.assertEqual(article.categories.first().name, 'Технології')

    def test_bookmark_unique_constraint(self):
        """Модульний: не можна додати одну статтю в закладки двічі"""
        Bookmark.objects.create(user=self.user, article=self.article)
        with self.assertRaises(Exception):
            Bookmark.objects.create(user=self.user, article=self.article)

    def test_history_no_duplicates(self):
        """Модульний: повторний перегляд оновлює запис, а не створює дублікат"""
        self.client.login(username='test_admin', password='password123')
        self.client.get(f'/article/{self.article.id}/')
        self.client.get(f'/article/{self.article.id}/')
        count = History.objects.filter(user=self.user, article=self.article).count()
        self.assertEqual(count, 1)

    def test_tag_assigned_to_article(self):
        """Модульний: тег успішно прив'язується до статті"""
        tag = Tag.objects.create(name='django')
        self.article.tags.add(tag)
        self.assertIn(tag, self.article.tags.all())

   # Інтеграційні тести (views + DB)

    def test_home_page_loads(self):
        """Інтеграційний: головна сторінка завантажується і містить статтю"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')
        self.assertContains(response, 'Тестова стаття')

    def test_article_detail_page(self):
        """Інтеграційний: сторінка статті відображає вміст"""
        response = self.client.get(f'/article/{self.article.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Це текст для перевірки роботи системи.')

    def test_search_by_keyword(self):
        """Інтеграційний: пошук за ключовим словом повертає релевантну статтю"""
        response = self.client.get('/search/?q=перевірки')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Тестова стаття')

    def test_search_by_category(self):
        """Інтеграційний: фільтрація пошуку за категорією працює коректно"""
        response = self.client.get(f'/search/?category={self.category.id}')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Тестова стаття')

    def test_categories_page_loads(self):
        """Інтеграційний: сторінка категорій відображає існуючі категорії"""
        response = self.client.get('/categories/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Технології')

    # Функціональні тести (авторизація і доступ)

    def test_ajax_bookmark_add(self):
        """Функціональний: додавання статті в закладки через AJAX"""
        self.client.login(username='test_admin', password='password123')
        response = self.client.post(f'/bookmarks/add/{self.article.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {'status': 'ok'})

    def test_create_article_requires_login(self):
        """Функціональний: незавторизований користувач перенаправляється при створенні статті"""
        response = self.client.get('/article/create/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response['Location'])

    def test_edit_article_by_author(self):
        """Функціональний: автор може редагувати власну статтю"""
        self.client.login(username='test_admin', password='password123')
        response = self.client.post(
            f'/article/{self.article.id}/edit/',
            {'title': 'Оновлена стаття', 'content': 'Новий вміст', 'tags': ''}
        )
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, 'Оновлена стаття')

    def test_edit_article_forbidden_for_other_user(self):
        """Функціональний: інший користувач не може редагувати чужу статтю"""
        self.client.login(username='other_user', password='password123')
        self.client.post(
            f'/article/{self.article.id}/edit/',
            {'title': 'Зламана стаття', 'content': 'Чужий вміст', 'tags': ''}
        )
        self.article.refresh_from_db()
        self.assertNotEqual(self.article.title, 'Зламана стаття')

    def test_ajax_bookmark_remove(self):
        """Функціональний: видалення закладки через AJAX працює коректно"""
        Bookmark.objects.create(user=self.user, article=self.article)
        self.client.login(username='test_admin', password='password123')
        response = self.client.post(f'/bookmarks/remove/{self.article.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {'status': 'ok'})
        self.assertFalse(Bookmark.objects.filter(user=self.user, article=self.article).exists())

    def test_profile_requires_login(self):
        """Функціональний: незавторизований користувач не бачить профіль"""
        response = self.client.get('/profile/')
        self.assertEqual(response.status_code, 302)

    def test_register_new_user(self):
        """Функціональний: реєстрація нового користувача працює коректно"""
        response = self.client.post('/register/', {
            'username': 'newuser',
            'email': 'new@test.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())