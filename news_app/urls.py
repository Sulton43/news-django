from django.urls import path
from .views import article_list
from .views import List


urlpatterns=[
    path('articles/', article_list, name='article_list'),
    path('articles_class/', List.as_view(), name='article_list_class'),
]