from django.db import models

# Create your models here.

class Article(models.Model):
    title = models.CharField(max_length=100, null=True)
    content = models.CharField(max_length=100, null=True)
    published_date = models.IntegerField(null=True)