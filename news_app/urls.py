from django.contrib.auth import views as auth_views
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register('news', views.ArticleViewSet, basename='news')

urlpatterns = [
    # O'quvchilar uchun
    path('', views.home, name='home'),
    path('articles/<int:pk>/', views.article_detail, name='article_detail'),
    path('category/<int:pk>/', views.category_detail, name='category_detail'),
    path('authors/<str:username>/', views.author_detail, name='author_detail'),
    path('articles/<int:pk>/comment/', views.comment_add, name='comment_add'),
    path('comments/<int:pk>/delete/', views.comment_delete, name='comment_delete'),

    # Hisob
    path('login/', auth_views.LoginView.as_view(redirect_authenticated_user=True), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile_edit, name='profile_edit'),

    # Jurnalist
    path('dashboard/', views.dashboard, name='dashboard'),
    path('articles/new/', views.article_create, name='article_create'),
    path('articles/<int:pk>/edit/', views.article_edit, name='article_edit'),
    path('articles/<int:pk>/submit/', views.article_submit, name='article_submit'),
    path('articles/<int:pk>/delete/', views.article_delete, name='article_delete'),

    # Muharrir
    path('review/', views.review_queue, name='review_queue'),
    path('articles/<int:pk>/approve/', views.article_approve, name='article_approve'),
    path('articles/<int:pk>/reject/', views.article_reject, name='article_reject'),
    path('articles/<int:pk>/unpublish/', views.article_unpublish, name='article_unpublish'),

    # API
    path('api/', include(router.urls)),
]
