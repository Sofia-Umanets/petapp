from django.shortcuts import render, get_object_or_404, redirect
from .models import Article, SavedArticle
from django.contrib.auth.decorators import login_required

def article_list(request):
    articles = Article.objects.order_by('-created_at')
    return render(request, 'articles/list.html', {'articles': articles})

@login_required
def article_detail(request, article_id):
    article = get_object_or_404(Article, id=article_id)
    is_saved = SavedArticle.objects.filter(user=request.user, article=article).exists()
    return render(request, 'articles/detail.html', {
        'article': article,
        'is_saved': is_saved
    })


@login_required
def save_article(request, article_id):
    article = get_object_or_404(Article, id=article_id)
    SavedArticle.objects.get_or_create(user=request.user, article=article)
    return redirect('articles:detail', article_id=article.id)


@login_required
def unsave_article(request, article_id):
    article = get_object_or_404(Article, id=article_id)
    SavedArticle.objects.filter(user=request.user, article=article).delete()
    return redirect('articles:detail', article_id=article.id)
