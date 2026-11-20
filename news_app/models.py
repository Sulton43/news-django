from django.db import models

# Create your models here.

class Article(models.Model):
    title = models.CharField(max_length=100, null=True)
    content = models.TextField(max_length=1000, null=True)
    published_date = models.DateTimeField(auto_now_add=True, null=True)

def __str__(self):
        return self.title
