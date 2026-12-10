from io import BytesIO

import pytest
from django.contrib.auth.models import Group, User
from django.core.files.base import ContentFile
from PIL import Image

from news_app.models import Article, Category, Tag
from news_app.permissions import EDITORS, JOURNALISTS

GOOD_CONTENT = ' '.join(['so\'z'] * 160)
GOOD_LEAD = 'L' * 200


def image_file(width=1200, height=630, name='cover.jpg'):
    buffer = BytesIO()
    Image.new('RGB', (width, height), 'gray').save(buffer, format='JPEG')
    return ContentFile(buffer.getvalue(), name=name)


@pytest.fixture(autouse=True)
def media_tmp(settings, tmp_path):
    """Testlar rasmlarni vaqtinchalik papkaga saqlaydi."""
    settings.MEDIA_ROOT = tmp_path


def _user(username, group=None, trusted=False):
    user = User.objects.create_user(username=username, password='pass12345')
    if group:
        user.groups.add(Group.objects.get_or_create(name=group)[0])
    if trusted:
        user.profile.is_trusted = True
        user.profile.save()
    return user


@pytest.fixture
def reader(db):
    return _user('reader')


@pytest.fixture
def journalist(db):
    return _user('journalist', JOURNALISTS)


@pytest.fixture
def trusted_journalist(db):
    return _user('trusted', JOURNALISTS, trusted=True)


@pytest.fixture
def editor(db):
    return _user('editor', EDITORS)


@pytest.fixture
def category(db):
    return Category.objects.create(name='Jamiyat')


@pytest.fixture
def make_article(db, category):
    """Qolipga to'liq mos maqola yaratadi; kerakli maydonni o'zgartirish mumkin."""
    def factory(author, status=Article.Status.DRAFT, **fields):
        data = {
            'title': 'Yangi avtobus yo\'nalishlari ishga tushirildi',
            'lead': GOOD_LEAD,
            'content': GOOD_CONTENT,
            'category': category,
            'source': 'Matbuot xizmati',
            'image': image_file(),
            'author': author,
            'status': status,
        }
        data.update(fields)
        article = Article.objects.create(**data)
        article.tags.add(Tag.objects.get_or_create(name='transport')[0])
        return article
    return factory
