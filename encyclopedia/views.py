from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from django.http import JsonResponse
from .models import Article, Category, Tag, Bookmark, History
from .forms import ArticleForm, RegistrationForm

def home(request):
    articles = Article.objects.all().order_by('-created_at')
    context = {
        'articles': articles[:6],
        'total_articles': Article.objects.count(),
        'total_categories': Category.objects.count(),
    }
    return render(request, 'home.html', context)

def article_list(request):
    articles = Article.objects.all().order_by('-created_at')
    return render(request, 'articles.html', {'articles': articles})

def categories_view(request):
    categories = Category.objects.filter(parent=None)
    return render(request, 'categories.html', {'categories': categories})

def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    is_bookmarked = False
    
    if request.user.is_authenticated:
        History.objects.update_or_create(user=request.user, article=article)
        is_bookmarked = Bookmark.objects.filter(user=request.user, article=article).exists()
        
    return render(request, 'article_detail.html', {
        'article': article,
        'is_bookmarked': is_bookmarked
    })

def search_view(request):
    query = request.GET.get('q', '')
    category_id = request.GET.get('category')
    tag_name = request.GET.get('tag') 

    articles = Article.objects.all().order_by('-created_at')
    categories = Category.objects.all()

    if query:
        articles = articles.filter(Q(title__icontains=query) | Q(content__icontains=query) | Q(tags__name__icontains=query)).distinct()
    
    if category_id:
        articles = articles.filter(categories__id=category_id)
        
    if tag_name:
        articles = articles.filter(tags__name=tag_name)

    context = {
        'articles': articles.distinct(), 
        'categories': categories,
        'query': query,
        'current_tag': tag_name,
    }
    return render(request, 'search.html', context)

@login_required
def article_create(request):
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            form.save_m2m()

            tags_string = request.POST.get('tags', '')
            if tags_string:
                tag_names = [t.strip() for t in tags_string.split(',') if t.strip()]
                for name in tag_names:
                    tag, created = Tag.objects.get_or_create(name=name)
                    article.tags.add(tag)
                    
            messages.success(request, 'Статтю успішно створено!')
            return redirect('article_detail', pk=article.pk)
    else:
        form = ArticleForm()
    return render(request, 'article_form.html', {'form': form})

@login_required
def article_edit(request, pk):
    article = get_object_or_404(Article, pk=pk)
    article_tags_string = ", ".join([tag.name for tag in article.tags.all()])
    if article.author != request.user and not request.user.is_superuser:
        messages.error(request, 'У вас немає доступу до редагування цієї статті.')
        return redirect('article_detail', pk=pk)
        
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            article = form.save()
            
            article.tags.clear()
            tags_string = request.POST.get('tags', '')
            if tags_string:
                tag_names = [t.strip() for t in tags_string.split(',') if t.strip()]
                for name in tag_names:
                    tag, created = Tag.objects.get_or_create(name=name)
                    article.tags.add(tag)
                    
            messages.success(request, 'Статтю оновлено.')
            return redirect('article_detail', pk=pk)
    else:
        form = ArticleForm(instance=article)
        
    return render(request, 'article_form.html', {
        'form': form, 
        'article_tags_string': article_tags_string
    })

@login_required
def profile_view(request):
    history = History.objects.filter(user=request.user).order_by('-viewed_at')[:20]
    bookmarks = Bookmark.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'profile.html', {
        'history': history,
        'bookmarks': bookmarks
    })

@login_required
def bookmarks_page(request):
    bookmarks = Bookmark.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'bookmarks.html', {'bookmarks': bookmarks})

@login_required
def ajax_add_bookmark(request, article_id):
    if request.method == 'POST':
        article = get_object_or_404(Article, id=article_id)
        Bookmark.objects.get_or_create(user=request.user, article=article)
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error'}, status=400)

@login_required
def ajax_remove_bookmark(request, article_id):
    if request.method == 'POST':
        article = get_object_or_404(Article, id=article_id)
        Bookmark.objects.filter(user=request.user, article=article).delete()
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error'}, status=400)

def register_view(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Реєстрація успішна! Тепер ви можете увійти.')
            return redirect('login')
    else:
        form = RegistrationForm()
    return render(request, 'register.html', {'form': form})