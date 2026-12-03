from django.urls import path
from .views import add_article, article_detail, article_list, edit_article, login_page, sign_in, profile, logout_user, register_page
from .views import List
from .views import salom


urlpatterns=[
    path('salom/', salom, name='salom'),
    path('articles/', article_list, name='article_list'),
    path('login_page/', login_page, name='login_page'),
    path('sign_in/', sign_in, name='sign_in'),
    path('register_page/', register_page, name='register_page'),
    path('profile/', profile, name='profile'),
    path('loge_out/', logout_user, name='loge_out'),
    path('add_article/', add_article, name='add_article'), 
    path('edit_article/<int:pk>/', edit_article, name='edit_article'),
    path('articles_class/', List.as_view(), name='article_list_class'),
    path('articles/<int:pk>/', article_detail, name='article_detail'),
]
