from django.http import HttpResponse
from django.shortcuts import render
from .models import Article
from django.views.generic import ListView
from django.shortcuts import get_object_or_404
from .forms import ArticleForm
from django.shortcuts import redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from rest_framework import viewsets
from .serializers import ArticleSerializer




def salom(request):
    return render(request, 'salom.html', {'title': 'Bosh sahifa'})

@login_required(login_url="/login_page/")

def article_list(request):
    barcha = Article.objects.select_related('author')
    context = {'title': 'Barcha maqolalar', 'barcha': barcha}
    return render(request, 'article_list.html', context)



def register_page(request):
    print(request.method)
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('salom')
    else:
        form = UserCreationForm()
    context = {'form': form}    
    return render(request, 'register.html', context)


def login_page(request):
    return render(request, 'user/login.html', {'title': 'Login sahifasi'}) 

def sign_in(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'Siz muvaffaqiyatli tizimga kirdingiz.')
            return redirect('profile')
        messages.error(request, 'Login yoki parol noto‘g‘ri. Iltimos, qayta urinib ko‘ring.')
        return redirect('sign_in')
    return render(request, 'user/login.html', {'title': 'Login sahifasi'}) 

@login_required(login_url="/login_page/")
        
def profile(request):
    return render(request, 'profile.html', {'title': 'Profil sahifasi'})



def add_article(request):
    print(request.method)
    print(request.user)
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES or None)
        if form.is_valid():
            title = form.cleaned_data['title']
            content = form.cleaned_data['content']
            published_date = form.cleaned_data['published_date']
            image = form.cleaned_data['image']
            article = Article(title=title, content=content, published_date=published_date, image=image)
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


def logout_user(request):
    logout(request)
    return redirect('sign_in')

class ArticleViewSet(viewsets.ModelViewSet):
    queryset = Article.objects.all()
    serializer_class = ArticleSerializer
    