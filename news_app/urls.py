from django.urls import path
from .views import add_article, article_detail, article_list, create_article, edit_article
from .views import List
from .views import salom


urlpatterns=[
    path('salom/', salom, name='salom'),
    path('articles/', article_list, name='article_list'),
    path('add_article/', add_article, name='add_article'), 
    path('edit_article/<int:pk>/', edit_article, name='edit_article'),
    path('create/', create_article, name='create'),
    path('articles_class/', List.as_view(), name='article_list_class'),
    path('articles/<int:pk>/', article_detail, name='article_detail'),
]
