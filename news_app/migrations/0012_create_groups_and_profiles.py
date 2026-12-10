"""Rollar uchun guruhlar va har bir foydalanuvchiga profil.

- "Journalists" va "Editors" guruhlari yaratiladi.
- Avval maqola yozgan foydalanuvchilar jurnalist bo'ladi.
- Profili yo'q foydalanuvchilarga profil yaratiladi.
"""
from django.db import migrations


def forwards(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    User = apps.get_model('auth', 'User')
    Profile = apps.get_model('news_app', 'Profile')
    Article = apps.get_model('news_app', 'Article')

    journalists, _ = Group.objects.get_or_create(name='Journalists')
    Group.objects.get_or_create(name='Editors')

    for user in User.objects.all():
        Profile.objects.get_or_create(user=user)

    author_ids = Article.objects.exclude(author=None).values_list('author_id', flat=True).distinct()
    for user in User.objects.filter(id__in=author_ids):
        user.groups.add(journalists)


class Migration(migrations.Migration):

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
        ('news_app', '0011_roles_comments_profile'),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
