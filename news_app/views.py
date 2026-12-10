from functools import wraps

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from rest_framework import viewsets

from .forms import (
    ArticleForm, CommentForm, ProfileForm, ReaderRegistrationForm, RejectForm, UserNameForm,
)
from .models import Article, Category, Comment
from .permissions import (
    JOURNALISTS, can_delete, can_edit, can_view, is_editor, is_journalist, is_trusted,
)
from .rules import publication_problems
from .serializers import ArticleSerializer

ARTICLES_PER_PAGE = 9


# --- Yordamchi dekoratorlar -------------------------------------------------

def journalist_required(view):
    """Faqat jurnalist (yoki muharrir) kira oladi, boshqalarga 403."""
    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not is_journalist(request.user):
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper


def editor_required(view):
    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not is_editor(request.user):
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper


def _published_articles():
    return Article.published.select_related('author', 'category')


def _paginate(request, queryset):
    return Paginator(queryset, ARTICLES_PER_PAGE).get_page(request.GET.get('page'))


# --- O'quvchi sahifalari (hamma uchun ochiq) --------------------------------

def home(request):
    articles = _published_articles()
    query = request.GET.get('q', '').strip()
    tag = request.GET.get('tag', '').strip()
    if query:
        articles = articles.filter(
            Q(title__icontains=query) | Q(lead__icontains=query) | Q(content__icontains=query)
        )
    if tag:
        articles = articles.filter(tags__name=tag)

    page = _paginate(request, articles)
    show_featured = page.number == 1 and not query and not tag
    context = {
        'page_obj': page,
        'featured': page.object_list[0] if show_featured and page.object_list else None,
        'query': query,
        'tag': tag,
    }
    return render(request, 'news_app/home.html', context)


def category_detail(request, pk):
    category = get_object_or_404(Category, pk=pk)
    page = _paginate(request, _published_articles().filter(category=category))
    return render(request, 'news_app/category_detail.html', {'category': category, 'page_obj': page})


def article_detail(request, pk):
    article = get_object_or_404(
        Article.objects.select_related('author__profile', 'category').prefetch_related('tags'), pk=pk,
    )
    if not can_view(request.user, article):
        raise Http404

    context = {
        'article': article,
        'comments': article.comments.select_related('author'),
        'comment_form': CommentForm(),
        'can_edit': can_edit(request.user, article),
        'can_delete': can_delete(request.user, article),
        'is_editor': is_editor(request.user),
        'problems': [] if article.is_published else publication_problems(article),
        'reject_form': RejectForm(),
        'related': _published_articles().filter(category=article.category).exclude(pk=article.pk)[:3]
        if article.category else [],
    }
    return render(request, 'news_app/article_detail.html', context)


def author_detail(request, username):
    author = get_object_or_404(User.objects.select_related('profile'), username=username)
    if not author.groups.filter(name=JOURNALISTS).exists() and not is_editor(author):
        raise Http404
    page = _paginate(request, _published_articles().filter(author=author))
    return render(request, 'news_app/author_detail.html', {'author': author, 'page_obj': page})


@login_required
@require_POST
def comment_add(request, pk):
    article = get_object_or_404(Article.published, pk=pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.article = article
        comment.author = request.user
        comment.save()
        messages.success(request, "Izohingiz qo'shildi.")
    else:
        messages.error(request, "Izoh bo'sh bo'lmasin (ko'pi bilan 1000 belgi).")
    return redirect(f'{article.get_absolute_url()}#comments')


@login_required
@require_POST
def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if comment.author != request.user and not is_editor(request.user):
        raise PermissionDenied
    comment.delete()
    messages.success(request, "Izoh o'chirildi.")
    return redirect(f'{comment.article.get_absolute_url()}#comments')


# --- Foydalanuvchi hisobi ----------------------------------------------------

def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = ReaderRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Ro'yxatdan o'tdingiz. Xush kelibsiz!")
        return redirect('home')
    return render(request, 'registration/register.html', {'form': form})


@login_required
def profile_edit(request):
    profile = request.user.profile
    user_form = UserNameForm(request.POST or None, instance=request.user)
    profile_form = ProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == 'POST' and user_form.is_valid() and profile_form.is_valid():
        user_form.save()
        profile_form.save()
        messages.success(request, 'Profil saqlandi.')
        return redirect('profile_edit')
    context = {'user_form': user_form, 'profile_form': profile_form}
    return render(request, 'news_app/profile_edit.html', context)


# --- Jurnalist paneli --------------------------------------------------------

@journalist_required
def dashboard(request):
    articles = Article.objects.filter(author=request.user).select_related('category')
    status = request.GET.get('status')
    if status in Article.Status.values:
        articles = articles.filter(status=status)
    counts = dict(
        Article.objects.filter(author=request.user).values_list('status').annotate(n=Count('id'))
    )
    status_tabs = [(value, label, counts.get(value, 0)) for value, label in Article.Status.choices]
    context = {
        'articles': articles.order_by('-updated_at'),
        'status_tabs': status_tabs,
        'current_status': status,
        'total': sum(counts.values()),
        'is_trusted': is_trusted(request.user),
    }
    return render(request, 'news_app/dashboard.html', context)


def _submit(request, article):
    """Maqolani qolip bo'yicha tekshirib, nashrga yoki tekshiruvga yuboradi."""
    problems = publication_problems(article)
    if problems:
        messages.error(request, "Maqola hali qolipga mos emas. Quyidagilarni to'g'rilang.")
        return redirect('article_edit', pk=article.pk)

    if is_trusted(request.user):
        article.publish()
        messages.success(request, 'Maqola nashr etildi.')
    else:
        article.status = Article.Status.REVIEW
        article.editor_note = ''
        messages.success(request, "Maqola muharrirga yuborildi. Tasdiqlangach nashr etiladi.")
    article.save()
    return redirect(article)


@journalist_required
def article_create(request):
    form = ArticleForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        article = form.save(commit=False)
        article.author = request.user          # muallif avtomatik — formada so'ralmaydi
        article.status = Article.Status.DRAFT
        article.save()
        form.save_m2m()                         # teglar (ManyToMany) maqola saqlangandan keyin
        if request.POST.get('action') == 'submit':
            return _submit(request, article)
        messages.success(request, 'Qoralama saqlandi.')
        return redirect('article_edit', pk=article.pk)
    return render(request, 'news_app/article_form.html', {'form': form})


@journalist_required
def article_edit(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if not can_edit(request.user, article):
        raise PermissionDenied

    form = ArticleForm(request.POST or None, request.FILES or None, instance=article)
    if request.method == 'POST' and form.is_valid():
        article = form.save()
        if request.POST.get('action') == 'submit':
            return _submit(request, article)
        # Ishonchli bo'lmagan jurnalist nashr etilgan maqolani o'zgartirsa,
        # maqola qayta tekshiruvga tushadi.
        if article.is_published and not is_trusted(request.user):
            article.status = Article.Status.REVIEW
            article.save()
            messages.info(request, "O'zgarishlar saqlandi, maqola qayta tekshiruvga yuborildi.")
        else:
            messages.success(request, "O'zgarishlar saqlandi.")
        return redirect('article_edit', pk=article.pk)

    context = {
        'form': form,
        'article': article,
        'problems': publication_problems(article),
    }
    return render(request, 'news_app/article_form.html', context)


@journalist_required
@require_POST
def article_submit(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if not can_edit(request.user, article):
        raise PermissionDenied
    return _submit(request, article)


@login_required
def article_delete(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if not can_delete(request.user, article):
        raise PermissionDenied
    if request.method == 'POST':
        article.delete()
        messages.success(request, "Maqola o'chirildi.")
        return redirect('dashboard')
    return render(request, 'news_app/article_confirm_delete.html', {'article': article})


# --- Muharrir ----------------------------------------------------------------

@editor_required
def review_queue(request):
    articles = (
        Article.objects.filter(status=Article.Status.REVIEW)
        .select_related('author', 'category').order_by('updated_at')
    )
    return render(request, 'news_app/review_queue.html', {'articles': articles})


@editor_required
@require_POST
def article_approve(request, pk):
    article = get_object_or_404(Article, pk=pk)
    problems = publication_problems(article)
    if problems:
        messages.error(request, "Maqola qolipga mos emas, avval jurnalist to'g'rilashi kerak.")
        return redirect(article)
    article.publish()
    article.save()
    messages.success(request, 'Maqola nashr etildi.')
    return redirect('review_queue')


@editor_required
@require_POST
def article_reject(request, pk):
    article = get_object_or_404(Article, pk=pk)
    form = RejectForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Rad etish sababini yozing.')
        return redirect(article)
    article.status = Article.Status.REJECTED
    article.editor_note = form.cleaned_data['note']
    article.save()
    messages.success(request, 'Maqola jurnalistga qaytarildi.')
    return redirect('review_queue')


@editor_required
@require_POST
def article_unpublish(request, pk):
    article = get_object_or_404(Article, pk=pk)
    article.status = Article.Status.DRAFT
    article.editor_note = "Muharrir maqolani nashrdan olib qo'ydi."
    article.save()
    messages.success(request, "Maqola nashrdan olindi.")
    return redirect(article)


# --- API (faqat o'qish uchun) -------------------------------------------------

class ArticleViewSet(viewsets.ReadOnlyModelViewSet):
    """/api/news/ — nashr etilgan maqolalar. Yozish/o'chirish API orqali yopiq."""

    serializer_class = ArticleSerializer
    queryset = (
        Article.published.select_related('author', 'category').prefetch_related('tags')
    )
