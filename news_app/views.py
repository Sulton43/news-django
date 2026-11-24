from django.http import HttpResponse
from django.shortcuts import render
from .models import Article
from django.views.generic import ListView
from django.shortcuts import get_object_or_404
# Create your views here.

# def salom_dunyo(request):
#     context = {'title': 'Teslanign yangi "uchar" laqabli mashinasi chiqdi',}
#     return render(request, 'salom.html', context)


def salom(request):
    return render(request, 'salom.html', {'title': 'Bosh sahifa'})
def article_list(request):
    barcha = Article.objects.all()
    context = {'title': 'Barcha maqolalar', 'barcha': barcha}
    return render(request, 'article_list.html', context)

def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    context = {'title': article.title, 'article': article}
    return render(request, 'article_detail.html', context)

class List(ListView):
    model = Article
    template_name = 'article_list.html'
    context_object_name = 'barcha'