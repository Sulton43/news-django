from django.http import HttpResponse
from django.shortcuts import render
from .models import Article
from django.views.generic import ListView
from django.shortcuts import get_object_or_404
from .forms import ArticleForm
from django.shortcuts import redirect
# Create your views here.

# def salom_dunyo(request):
#     context = {'title': 'Teslanign yangi "uchar" laqabli mashinasi chiqdi',}
#     return render(request, 'salom.html', context)


def salom(request):
    return render(request, 'salom.html', {'title': 'Bosh sahifa'})


def article_list(request):
    barcha = barcha = Article.objects.select_related('author')
    context = {'title': 'Barcha maqolalar', 'barcha': barcha}
    return render(request, 'article_list.html', context)

def add_article(request):
    print(request.method)
    if request.method == 'POST':
        form = ArticleForm(request.POST or None)
        if form.is_valid():
            title = form.cleaned_data['title']
            content = form.cleaned_data['content']
            published_date = form.cleaned_data['published_date']
            article = Article(title=title, content=content, published_date=published_date)
            article.save()
            article.tags.set(form.cleaned_data['tags'])
            return redirect('article_list')
    else:
        form = ArticleForm()
    context = {'form': form}
    return render(request, 'add_article.html', context)


def edit_article(request, pk):
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        published_date = request.POST.get('published_date')
        article = get_object_or_404(Article, pk=pk)
        article.title = title
        article.content = content
        article.published_date = published_date 
        article.save()
        return redirect('article_list')
    else:
        form = ArticleForm(instance=article)
        return redirect('article_detail', pk=pk)

    
def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    
    context = {'title': article.title, 'article': article}
    return render(request, 'article_detail.html', context)

class List(ListView):
    model = Article
    template_name = 'article_list.html'
    context_object_name = 'barcha'