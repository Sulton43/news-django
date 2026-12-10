"""Maqola uchun tahririyat jarayoni maydonlari.

Eski maqolalar yo'qolmasligi uchun: ular "nashr etilgan" holatiga o'tkaziladi,
bo'sh sarlavha/matnlar to'ldiriladi.
"""
from django.db import migrations, models
from django.utils import timezone


def fill_existing_articles(apps, schema_editor):
    Article = apps.get_model('news_app', 'Article')
    for article in Article.objects.all():
        if not article.title:
            article.title = 'Nomsiz maqola'
        if article.content is None:
            article.content = ''
        if article.image is None:
            article.image = ''
        if article.created_at is None:
            article.created_at = timezone.now()
        article.status = 'published'
        article.published_at = article.created_at or timezone.now()
        article.save()

    Profile = apps.get_model('news_app', 'Profile')
    Profile.objects.filter(bio__isnull=True).update(bio='')
    Profile.objects.filter(location__isnull=True).update(location='')


class Migration(migrations.Migration):

    dependencies = [
        ('news_app', '0009_category_article_category'),
    ]

    operations = [
        migrations.RenameField('article', 'published_date', 'created_at'),
        migrations.AddField('article', 'lead', models.TextField(blank=True, default='', verbose_name='Lid (qisqa mazmun)'), preserve_default=False),
        migrations.AddField('article', 'source', models.CharField(blank=True, default='', max_length=255, verbose_name='Manba'), preserve_default=False),
        migrations.AddField('article', 'editor_note', models.TextField(blank=True, default='', verbose_name='Muharrir izohi'), preserve_default=False),
        migrations.AddField('article', 'status', models.CharField(default='published', max_length=20)),
        migrations.AddField('article', 'published_at', models.DateTimeField(blank=True, null=True, verbose_name='Nashr etilgan')),
        migrations.AddField('article', 'updated_at', models.DateTimeField(auto_now=True, default=timezone.now, verbose_name='Yangilangan'), preserve_default=False),
        migrations.RunPython(fill_existing_articles, migrations.RunPython.noop),
        migrations.AlterField('article', 'title', models.CharField(max_length=200, verbose_name='Sarlavha')),
        migrations.AlterField('article', 'content', models.TextField(blank=True, verbose_name='Matn')),
        migrations.AlterField('article', 'created_at', models.DateTimeField(auto_now_add=True, verbose_name='Yaratilgan')),
        migrations.AlterField('article', 'image', models.ImageField(blank=True, upload_to='articles/%Y/%m/', verbose_name='Muqova rasmi')),
        migrations.AlterField('profile', 'bio', models.TextField(blank=True, verbose_name='Qisqacha')),
        migrations.AlterField('profile', 'location', models.CharField(blank=True, max_length=100, verbose_name='Manzil')),
    ]
