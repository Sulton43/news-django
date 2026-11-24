from django.urls import path
from .views import article_detail, article_list
from .views import List
from .views import salom


urlpatterns=[
    path('salom/', salom, name='salom'),
    path('articles/', article_list, name='article_list'),
    path('articles_class/', List.as_view(), name='article_list_class'),
    path('articles/<int:pk>/', article_detail, name='article_detail'),
]
